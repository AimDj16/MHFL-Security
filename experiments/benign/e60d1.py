"""E6.0D.1 Stage A. Partition qualified training rows only, without training."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

HUB = "b21a0917906e8bc97ca92642addfe00afa2fab49"
HANDOFF = "663c8c426e1f234879da1bbcda87d9a0aa591cf317fed9bcfd5d9e69e3637b90"
PINS = {
    "ton-iot": "e856e56036034a92c04acc504f1ef865a5f16b04e7df26aff6ce49e3c63c84f5",
    "5g-nidd": "45ea59c0420b8801cf3227fc715b0b1a1617f66da657414cb90365bf31b80045",
    "fashion-mnist": "598f3e125f279510fc5f89ebdcace0167865fcf8c01dd99ad1d9d1dbeb43b8ac",
    "cifar10": "bb69142dcc1eee2a2969720a9168aaebc20c3da3d248c8bbd60029973dc3f035",
}
SIZES = {
    "ton-iot": (147701, 21110, (909,), 10, 0),
    "5g-nidd": (851090, 121609, (89,), 9, 0),
    "fashion-mnist": (54000, 6000, (1, 28, 28), 10, 5),
    "cifar10": (45000, 5000, (3, 32, 32), 10, 2),
}
ROLES = ("clients", "kd", "validation")
KEY = "E6.0D.1-A-v1"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        print(json.dumps(data, sort_keys=True, indent=2, allow_nan=False), file=f)


def git(folder, *args):
    return subprocess.check_output(["git", "-C", str(folder), *args], text=True).strip()


def load(name, root):
    pin = PINS[name]
    if name in ("fashion-mnist", "cifar10"):
        from scripts.image_adapter_v1 import load_split
        folder = root / "reports/image-classification/research_qualification/idqp-05ab-v1" / HUB
        require(digest(folder / "handoff.json") == HANDOFF, "Handoff mismatch")
        manifest = folder / (name + "-adapter-v1.json")
        doc = json.loads((folder / "handoff.json").read_bytes())
        lock = doc["adapters"][name]
        require(doc["commit"] == HUB and doc["reserved_test_accessed"] is False
                and doc["training_performed"] is False and lock["file"] == manifest.name
                and lock["sha256"] == pin, "Handoff scope")
        return [(*load_split(root, manifest, pin, part), [])
                for part in ("train", "development")]

    if name == "ton-iot":
        from datahub.adapters.tabular import ton_iot_n5 as adapter
        loader = adapter.load_ton_iot_n5
    else:
        from datahub.adapters.tabular import five_g_nidd_n5 as adapter
        loader = adapter.load_5g_nidd_n5
    require(adapter.MANIFEST_SHA256 == pin, "Manifest mismatch")
    pop = loader(root, category="processed")
    result = []
    for part in ("train", "development"):
        batch = pop.get_partition(part).batch
        path = root / "processed" / name / adapter.VERSION / (part + "_original_group_ids.npy")
        original = np.load(path, mmap_mode="r", allow_pickle=False)
        result.append((batch.observations, batch.labels.reshape(-1), batch.source_ids,
                       np.zeros(len(batch), bool), [batch.group_ids, original]))
    return result


def fingerprints(x):
    """Canonical little-endian float32, treating signed zeros as equal."""
    result = np.empty(len(x), dtype="V32")
    for start in range(0, len(x), 4096):
        block = np.array(x[start:start+4096], dtype="<f4", order="C", copy=True)
        require(np.isfinite(block).all(), "Non-finite observation")
        block[block == 0] = 0
        for i, row in enumerate(block):
            result[start+i] = hashlib.sha256(row).digest()
    return result


def components(keys):
    """Transitive closure over independent group namespaces."""
    parent = np.arange(len(keys[0]))
    for key in keys:
        require(key.shape == parent.shape, "Bad group shape")
        _, first, inverse = np.unique(key, return_index=True, return_inverse=True)
        other = first[inverse.reshape(-1)]
        left, right = parent, parent[other]
        while True:
            mask = left != right
            if not mask.any():
                break
            a, b = left[mask], right[mask]
            np.minimum.at(parent, np.maximum(a, b), np.minimum(a, b))
            while (parent[parent] != parent).any():
                parent = parent[parent]
            left, right = parent[a], parent[b]
    return np.unique(parent, return_inverse=True)[1].reshape(-1)


def quotas(totals):
    """Hamilton rounding for pooled server size, alternating odd seats."""
    seats = totals // 10
    extra = (int(totals.sum()) + 5) // 10 - int(seats.sum())
    seats[np.argsort(-(totals % 10), kind="stable")[:extra]] += 1
    kd = seats // 2
    kd[np.flatnonzero(seats % 2)[::2]] += 1
    return np.stack((totals - seats, kd, seats - kd))


def assign(name, labels, groups):
    targets = quotas(np.bincount(labels))
    remaining = targets.copy()
    counts = np.bincount(groups)
    order = np.argsort(groups, kind="stable")
    ends = counts.cumsum()
    owners = np.zeros(len(counts), dtype=np.uint8)
    seed = int.from_bytes(hashlib.sha256((KEY + "/" + name).encode()).digest(), "big")
    rng = np.random.Generator(np.random.PCG64(seed))
    # Sample whole groups in random order. Singletons fill residual seats.
    for role in (1, 2):
        need = remaining[role]
        left = int(need.sum())
        for g in rng.permutation(np.flatnonzero(owners == 0)):
            if not left:
                break
            size = counts[g]
            if size > left:
                continue
            stop = ends[g]
            if size == 1:
                c = labels[order[stop - 1]]
                if not need[c]:
                    continue
                need[c] -= 1
            else:
                hist = np.bincount(labels[order[stop-size:stop]], minlength=len(need))
                if (hist > need).any():
                    continue
                need -= hist
            owners[g] = role
            left -= size
    return owners[groups], targets


def qualify(name, train, dev, out):
    n, m, shape, k, flags = SIZES[name]
    for (x, y, ids, mask, keys), size, expected in ((train, n, 0), (dev, m, flags)):
        require(x.shape == (size, *shape) and x.dtype == np.float32, "Features")
        require(y.shape == (size,) and y.dtype.kind in "iu" and
                np.array_equal(np.unique(y), np.arange(k)), "Class support")
        require(ids.shape == (size,) and ids.dtype.kind in "iu" and
                np.unique(ids).size == size, "Source identity")
        require(mask.shape == (size,) and mask.sum() == expected, "Flags")
    x, y, ids, _, keys = train
    y = y.astype(np.int64)
    require(not np.intersect1d(ids, dev[2]).size, "Source overlap")
    ft, fd = fingerprints(x), fingerprints(dev[0])
    groups = components([ft, *keys])
    blocked = np.isin(ft, fd)
    overlaps = [int(blocked.sum())]
    for key, other in zip(keys, dev[4], strict=True):
        hit = np.isin(key, other)
        overlaps.append(int(hit.sum()))
        blocked |= hit
    owners, target = assign(name, y, groups)
    require(np.array_equal(owners, assign(name, y, groups)[0]), "Replay")
    overlap_by_role = np.bincount(owners[blocked], minlength=3)
    for key in (ft, *keys):
        sorted_roles = np.argsort(key, kind="stable")
        a, b = sorted_roles[:-1], sorted_roles[1:]
        require(not ((key[a] == key[b]) & (owners[a] != owners[b])).any(), "Group split")
    folder = out / name
    folder.mkdir()
    actual, rows = [], []
    for i, role in enumerate(ROLES):
        idx = np.flatnonzero(owners == i).astype("<i8")
        path = folder / (role + ".npy")
        np.save(path, idx, allow_pickle=False)
        rows.append(np.load(path, allow_pickle=False))
        require(np.array_equal(rows[-1], idx), "Index readback")
        actual.append(np.bincount(y[idx], minlength=k))
    require(np.array_equal(np.sort(np.concatenate(rows)), np.arange(n)), "Partition coverage")
    actual = np.stack(actual)
    reasons = []
    if not np.array_equal(actual, target):
        reasons.append("Unfilled group-constrained quotas")
    if not actual.all():
        reasons.append("Missing class")
    if any(overlaps):
        reasons.append("Inherited training/development overlap, inspect before use")
    report = dict(role_index_sha256=[hashlib.sha256(a.tobytes()).hexdigest() for a in rows],
                  dataset=name, pin=PINS[name], roles=ROLES, train=n, development=m,
                  development_flags=flags, development_overlap_train_rows=overlaps,
                  groups=int(groups.max()+1), largest_group=int(np.bincount(groups).max()),
                  development_overlap_by_role=overlap_by_role.tolist(),
                  source_order_sha256=hashlib.sha256(ids.astype("<i8").tobytes()).hexdigest(),
                  class_counts=actual.tolist(), target_class_counts=target.tolist(),
                  totals=actual.sum(1).tolist(), minimum_support=actual.min(1).tolist(),
                  tv=(0.5*np.abs(actual / actual.sum(1, keepdims=True).clip(min=1)
                                 - actual.sum(0)/n).sum(1)).tolist(), review=reasons)
    write(folder / "audit.json", report)
    print(name, report["totals"], "minimum support", report["minimum_support"], reasons or "PASS")
    return report


def archive(out):
    files = {p.relative_to(out).as_posix(): digest(p) for p in sorted(out.rglob("*")) if p.is_file()}
    write(out / "sha256.json", files)
    files["sha256.json"] = digest(out / "sha256.json")
    dest = Path(str(out) + ".zip")
    with zipfile.ZipFile(dest, "x", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(out / p, p)
    with zipfile.ZipFile(dest) as z:
        require(sorted(z.namelist()) == sorted(files), "Archive inventory")
        for p, expected in files.items():
            require(hashlib.sha256(z.read(p)).hexdigest() == expected, "Archive mismatch")
    checksum = digest(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        print(checksum, dest.name, file=f)
    print(dest, checksum)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("repo", "root", "out"):
        ap.add_argument("--"+arg, required=True, type=Path)
    args = ap.parse_args()
    repo, root, out = [p.resolve() for p in (args.repo, args.root, args.out)]
    code = Path(__file__).resolve().parents[2]
    require(git(repo, "rev-parse", "HEAD") == HUB, "DataHub commit mismatch")
    for folder in (repo, code):
        require(not git(folder, "status", "--porcelain", "--untracked-files=no"), "Modified checkout")
        require(not out.is_relative_to(folder), "Output inside checkout")
    require(not out.is_relative_to(root), "Output inside dataset")
    for suffix in ("", ".zip", ".zip.sha256"):
        require(not Path(str(out)+suffix).exists(), "Choose a fresh output name")
    out.mkdir(parents=True, exist_ok=False)
    sys.path[:0] = [str(repo / "src"), str(repo)]
    reports = []
    for name in PINS:
        print("Verifying", name, flush=True)
        reports.append(qualify(name, *load(name, root), out))
    review = [r["dataset"] for r in reports if r["review"]]
    write(out / "run.json", dict(split_key=KEY, datahub=HUB, handoff=HANDOFF,
          code=git(code, "rev-parse", "HEAD"), python=platform.python_version(),
          numpy=np.__version__, host=platform.node(), review=review,
          preprocessing="inherited; client-only fit not established",
          reserved_test_accessed=False, training=False, reports=reports))
    archive(out)
    if review:
        raise SystemExit("REVIEW required: " + ", ".join(review))
    print("PASS four structural partitions. Preprocessing review remains separate.")


if __name__ == "__main__":
    main()
