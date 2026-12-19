"""E6.0-M. Read-only clean IDS training population audit (Python 3.10+ and NumPy)."""
import argparse
import csv
import hashlib
import io
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np

HI = "E60HI-20261218-160613-747.zip"
K = "E60K-20261219-144049-279.zip"
PINS = {
    HI: "c369178e9f8770c0b74a037b38a30c6e415b838ca46042be190844e4cb51536e",
    K: "5249e56fded2b3da7d6749ef30346dfa5b04fb5914af0cdc72b6e49c62c81bb6",
    "E60J-20261219-142130-172.zip": "ee3f9c144695c58ff9e80dac228cb639b07cfc614c768a396836a41052abe24d",
    "E60L-20261219-155311-015206.zip": "17a8b6a7cfc498211e66f9d9bec3bc571bbad9a8236928bed548554f5e1899af",
}
WIDTH = {"5g-nidd": 32, "ton-iot": 128}
CAPS = ("Small", "Medium", "Large")
METHODS = ("HeteroFL", "FedRolex", "ClusterFedAvg", "FedDF", "DCFL-S4")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(2**22), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(root):
    for name, expected in PINS.items():
        require(sha(root / name) == expected, "Archive mismatch: " + name)
        print("Verified", name, flush=True)


def table(z, name):
    return list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"))))


def matrix():
    for d in WIDTH:
        for seed in ("42", "211"):
            for c in ("HOMO", "HS"):
                for cap in CAPS:
                    yield d, seed, c, "FedAvg", cap
            for c in ("HM", "HSM"):
                for m in METHODS:
                    yield d, seed, c, m, "Mixed"


def read_populations(hi, k):
    index = table(k, "primary64.csv")
    fields = ("dataset", "seed", "condition", "method", "capacity")
    require(len(index) == 64 and {tuple(v[f] for f in fields) for v in index} == set(matrix()),
            "Incomplete or duplicate primary matrix")
    require(len({v["experiment"] for v in index}) == 64, "Duplicate experiment")
    refs = {}
    for archive, n in ((hi, 48), (k, 16)):
        rows = table(archive, "summary.csv")
        require(len(rows) == n, "Summary count")
        for row in rows:
            refs[row["experiment"]] = archive, row
    groups, provenance, totals = {}, [], {}
    for v in index:
        key = v["experiment"]
        z, ref = refs[key]
        d, seed, cond, method, cap = (v[f] for f in fields)
        require(all(v[f] == ref[f] for f in (*fields[:4], "allocation", "initial")),
                key + " summary mismatch")
        require(z is (k if cap in CAPS[:2] else hi) and
                v["archive"] == ("E60K" if z is k else HI), key + " source mismatch")
        regime = "IID" if cond in ("HOMO", "HM") else "non-IID"
        base = "evidence/" + key + "/"
        pop = json.loads(z.read(base + "population.json"))
        owner = np.load(io.BytesIO(z.read(base + "owner.npy")), allow_pickle=False)
        names = tuple(pop["classes"])
        counts = np.asarray(pop["counts"])
        require(len(names) >= 2 and len(set(names)) == len(names) and
                counts.shape == (30, len(names)) and counts.dtype.kind in "iu" and
                (counts >= 0).all(), key + " invalid class counts")
        require(owner.ndim == 1 and owner.dtype.kind in "iu" and
                (owner >= 0).all() and (owner < 30).all(), key + " owner IDs")
        digest = hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
        sizes = np.bincount(owner.astype(int), minlength=30)
        require(digest == v["allocation"] and sizes.min() > 0 and
                np.array_equal(sizes, counts.sum(axis=1)), key + " owner/count mismatch")
        # Reproduce ids_matrix.widths_for. Homogeneous peers are matched by ID only.
        tiers = np.random.default_rng([int(seed), 90]).permutation(np.repeat(np.arange(3), 10))
        widths = np.array([WIDTH[d] // 4, WIDTH[d] // 2, WIDTH[d]])
        expected = widths[tiers] if cap == "Mixed" else np.repeat(widths[CAPS.index(cap)], 30)
        require(np.array_equal(pop["widths"], expected), key + " width mismatch")
        total = names, tuple(counts.sum(axis=0))
        require(totals.setdefault(d, total) == total, key + " training class totals/order drift")
        group = (d, seed, regime)
        prior = groups.setdefault(group, (digest, counts, names, tiers))
        require(prior[0] == digest and np.array_equal(prior[1], counts), key + " pairing drift")
        provenance.append(dict(experiment=key, dataset=d, seed=seed, regime=regime,
                               condition=cond, method=method, capacity=cap, allocation=digest))
    require(len(groups) == 8, "Allocation coverage")
    return groups, provenance


def describe(groups):
    result = defaultdict(list)
    paired = defaultdict(dict)
    for (d, seed, regime), (_, counts, names, tiers) in sorted(groups.items()):
        tag = dict(dataset=d, seed=seed, regime=regime)
        sizes = counts.sum(axis=1)
        total = counts.sum(axis=0)
        tv = np.abs(counts / sizes[:, None] - total / total.sum()).sum(axis=1) / 2
        for i, row in enumerate(counts):
            result["clients"].append(dict(**tag, client_index=i, mixed_capacity=CAPS[tiers[i]],
                records=int(sizes[i]), classes_present=int((row > 0).sum()),
                classes_missing=int((row == 0).sum()), tv=float(tv[i])))
            for name, count in zip(names, row):
                result["client_classes"].append(dict(**tag, client_index=i, mixed_capacity=CAPS[tiers[i]],
                    class_name=name, records=int(count), fraction=float(count / sizes[i])))
        for j, cap in enumerate((*CAPS, "All")):
            mask = tiers == j if j < 3 else np.ones(30, bool)
            x = counts[mask]
            support = (x > 0).sum(axis=0)
            missing = (x == 0).sum(axis=1)
            result["summary"].append(dict(**tag, group=cap, clients=len(x), records=int(x.sum()),
                min_size=int(min(sizes[mask])), max_size=int(max(sizes[mask])),
                clients_missing_any=int((missing > 0).sum()), missing_cells=int(missing.sum()),
                absent_classes=int((support == 0).sum()), min_support=int(min(support)),
                median_tv=float(np.median(tv[mask])), p95_tv=float(np.percentile(tv[mask], 95))))
            for col, name in enumerate(names):
                n = int(x[:, col].sum())
                frac = n / int(x.sum())
                num = int(support[col])
                result["group_classes"].append(dict(**tag, group=cap, class_name=name,
                    records=n, prevalence=frac, clients_present=num, clients_missing=len(x)-num,
                    share_of_class=n/int(total[col]) if total[col] else ""))
                paired[d, regime, cap, name][seed] = (num, frac)
    for (d, regime, cap, name), pair in paired.items():
        (a, p), (b, q) = pair["42"], pair["211"]
        result["seed_comparison"].append(dict(dataset=d, regime=regime, group=cap, class_name=name,
            support42=a, support211=b, prevalence42=p, prevalence211=q, change_pp=100*(q-p)))
    return result


def run(root):
    verify(root)
    with ZipFile(root / HI, "r") as hi, ZipFile(root / K, "r") as k:
        groups, provenance = read_populations(hi, k)
    reports = describe(groups)
    reports["provenance"] = provenance
    require(len(reports["summary"]) == 32 and len(reports["clients"]) == 240, "Report coverage")
    verify(root)
    out = root / ("E60M-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    out.mkdir()
    for name, rows in reports.items():
        with (out / (name + ".csv")).open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    meta = dict(inputs=PINS, source_sha256=sha(Path(__file__)), numpy=np.__version__,
                python=sys.version, rows={k:len(v) for k,v in reports.items()},
                training_only=True, previous_inputs_verified=True, stage6a_frozen=False)
    with (out / "verification.json").open("x") as f:
        json.dump(meta, f, indent=2)
    inventory = {p.name:sha(p) for p in out.iterdir()}
    target = out.with_suffix(".zip")
    with ZipFile(target, "x", ZIP_DEFLATED) as z:
        for name in inventory:
            z.write(out / name, name)
        z.writestr("SHA256.json", json.dumps(inventory, sort_keys=True))
    with ZipFile(target) as z:
        require(json.loads(z.read("SHA256.json")) == inventory and
                all(hashlib.sha256(z.read(n)).hexdigest() == h for n,h in inventory.items()),
                "Output verification failed")
    digest = sha(target)
    with Path(str(target)+".sha256").open("x") as f:
        print(digest, target.name, file=f)
    print("Dataset  Seed Regime   Group  MissingClients/Total AbsentClasses MinSupport MedianTV P95TV")
    for r in reports["summary"]:
        print("{dataset:8} {seed:4} {regime:8} {group:6} {clients_missing_any:3}/{clients:<3} "
              "{absent_classes:14} {min_support:10} {median_tv:9.4f} {p95_tv:6.4f}".format(**r))
    print("PASS | 64 trajectories | 8 matched populations | 240 client profiles | 4 archives preserved")
    print("Report:", target)
    print("SHA256:", digest)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path.home() / "MHFL-results")
    run(parser.parse_args().root)
