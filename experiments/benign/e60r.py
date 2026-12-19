"""Read-only IDS reference qualification. No training or parameter selection."""
import csv
import hashlib
import json
import math
import platform
import statistics
import sys
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from e60m import HI, K, CAPS, WIDTH, read_populations, require, sha, table
from e60n import architecture, dim, client_values
from e60q import PINS

N = next(n for n in PINS if n.startswith("E60N-"))
WINDOWS = ((1, 128), (129, 256), (97, 128), (225, 256), (1, 256))
FIELDS = ("experiment", "dataset", "seed", "condition", "method", "capacity")
SEEDS = ("42", "211")


def snapshot(root):
    result = {}
    for name, expected in PINS.items():
        require(sha(root / name) == expected, "Archive mismatch " + name)
        result[name] = expected
        print("Verified", name, flush=True)
    receipts = sorted(root.glob("E60Q-PC02-*/SHA256SUMS.txt"))
    require(receipts, "Missing completed E6.0-Q directory with SHA256SUMS.txt")
    for receipt in receipts:
        folder = receipt.parent
        seen = set()
        for line in receipt.read_text().splitlines():
            checksum, name = line.split("  ", 1)
            require(Path(name).name == name and name not in seen and
                    sha(folder / name) == checksum, "Q inventory mismatch " + name)
            seen.add(name)
        require(seen == {p.name for p in folder.iterdir() if p.name != receipt.name}
                and "verification.json" in seen, "Q inventory incomplete")
        q = json.loads((folder / "verification.json").read_bytes())
        require(q["status"] == "PASS" and q["pins"].items() >= PINS.items()
                and len(q["reports"]) == 64 and
                len({r["file"] for r in q["reports"]} & seen) == 64, "Invalid Q receipt")
        result[str(receipt.relative_to(root))] = sha(receipt)
        print("Verified", folder.name, flush=True)
    return result


def values_by_round(z, info):
    prefix = "evidence/" + info["experiment"] + "/"
    pop = json.loads(z.read(prefix + "population.json"))
    widths = pop["widths"]
    sizes = np.asarray(pop["counts"]).sum(axis=1)
    dims = {w: dim(architecture(info["dataset"], w)) for w in set(widths)}
    with z.open(prefix + "rounds.jsonl") as stream:
        init = json.loads(next(stream))
        require(init["round"] == 0 and not init["clients"], "Invalid initial evidence")
        for t in range(1, 257):
            row = json.loads(next(stream))
            require(row["round"] == t, "Client round out of sequence")
            yield client_values(row, widths, sizes, dims), widths
        require(not stream.read().strip(), "Extra client rounds")


def key(row):
    return tuple(row[f] for f in FIELDS)


def indexed(rows, by_round=False):
    result = {}
    for row in rows:
        k = key(row) + ((int(row["round"]),) if by_round else ())
        require(k not in result, "Duplicate row " + str(k))
        result[k] = row
    return result


def describe(x):
    q = np.percentile(x, [5, 25, 50, 75, 95])
    return dict(p05=q[0], p25=q[1], median=q[2], p75=q[3], p95=q[4], iqr=q[3]-q[1])


def reconcile(row, values, n):
    mean = math.fsum(map(float, values)) / len(values)
    for field, expected in (("l2_mean", mean), ("l2_sd", values.std()),
                            ("rms_mean", mean / math.sqrt(n))):
        require(math.isclose(float(row[field]), expected, rel_tol=1e-10, abs_tol=1e-14),
                "Reconstruction mismatch " + field)
    require(int(row["zeros"]) == int((values == 0).sum()), "Zero count mismatch")
    base = float(row["base_l2"])
    require(math.isfinite(base) and base >= 0, "Invalid base norm")
    return mean / math.sqrt(n)


def histories(info, raw, dimensions, rounds):
    d = info["dataset"]
    caps = CAPS if info["capacity"] == "Mixed" else (info["capacity"],)
    for cap in caps:
        tag = dict(info, capacity=cap)
        k = key(tag)
        w = WIDTH[d] // (4, 2, 1)[CAPS.index(cap)]
        n = dim(architecture(d, w))
        meta = dimensions.pop(k)
        require([int(meta[f]) for f in ("trainable", "transmitted", "bytes_per_model")]
                == [n, n, 4*n], "Dimension mismatch")
        clients = 30 if len(caps) == 1 else 10
        data = []
        for t, (vals, widths) in enumerate(raw, 1):
            values = vals[np.asarray(widths) == w]
            require(len(values) == clients, "Capacity count mismatch")
            row = rounds.pop(k + (t,))
            rebuilt = reconcile(row, values, n)
            data.append([float(row[f]) for f in ("rms_mean","l2_mean","base_l2","zeros")] + [rebuilt])
        require(len(data) == 256, "Incomplete history")
        for first, last in WINDOWS:
            rms, l2, base, zeros, check = np.asarray(data[first-1:last]).T
            yield dict(**tag, first=first, last=last, clients=clients, dimension=n,
                       **describe(rms), rms_mean=rms.mean(), l2_mean=l2.mean(),
                       base_l2_mean=base.mean(), zeros=int(zeros.sum()),
                       observations=clients*len(rms), rebuilt_median=statistics.median(check))


def references(rows):
    controls = [r for r in rows if r["method"] == "FedAvg" and
                (r["first"], r["last"]) == (1, 128)]
    expected = {(s,c,a) for s in SEEDS for c in ("HOMO","HS") for a in CAPS}
    refs = []
    for d in WIDTH:
        group = [r for r in controls if r["dataset"] == d]
        require(len(group) == 12 and
                {(r["seed"],r["condition"],r["capacity"]) for r in group} == expected,
                "Missing or duplicated FedAvg controls")
        value = float(np.median([r["median"] for r in group]))
        check = statistics.median(r["rebuilt_median"] for r in group)
        require(math.isfinite(value) and value > 0 and
                math.isclose(value, check, rel_tol=1e-10, abs_tol=1e-14), "Invalid reference")
        seeds = {"seed_"+s: statistics.median(r["median"] for r in group if r["seed"] == s)
                 for s in SEEDS}
        refs.append(dict(dataset=d, histories=len(group), rounds=1536, reference=value,
                         reconstructed=check, **seeds))
    return refs, controls


def analyse(root):
    with ZipFile(root/N) as z:
        require(len(z.namelist()) == len(set(z.namelist())), "Duplicate N member")
        inventory = json.loads(z.read("SHA256.json"))
        require(set(inventory) == set(z.namelist()) - {"SHA256.json"} and
                all(hashlib.sha256(z.read(f)).hexdigest() == h for f,h in inventory.items()),
                "N inventory mismatch")
        dimensions = indexed(table(z,"dimensions.csv"))
        rounds = indexed(table(z,"rounds.csv"), True)
    require((len(dimensions),len(rounds)) == (144,36864), "N coverage mismatch")
    rows = []
    with ZipFile(root/HI) as hi, ZipFile(root/K) as k:
        _, index = read_populations(hi,k)
        for info in index:
            source = k if info["capacity"] in CAPS[:2] else hi
            rows.extend(histories(info, list(values_by_round(source,info)), dimensions, rounds))
    require(not dimensions and not rounds and len(rows) == 720 and
            sum(r["observations"] for r in rows if r["first"]==1 and r["last"]==256)
            == 491520, "Incomplete reconciliation")
    refs, controls = references(rows)
    return {"references":refs, "controls":controls, "windows":rows}


def publish(out, reports, inputs, revision):
    out.mkdir()
    target = out.with_suffix(".zip")
    for name, rows in reports.items():
        with (out/(name+".csv")).open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    record = dict(inputs=inputs, commit=revision, host=platform.node(), python=sys.version,
                  numpy=np.__version__, source=sha(Path(__file__)), clean_only=True,
                  stage_7c2b_frozen=False, numerical_setting_selected=False,
                  statistic="median of 12 FedAvg history medians of round mean client RMS, 1-128",
                  rows={k:len(v) for k,v in reports.items()})
    with (out/"verification.json").open("x") as f:
        json.dump(record,f,indent=2)
    hashes = {p.name:sha(p) for p in out.iterdir()}
    with ZipFile(target,"x",ZIP_DEFLATED) as z:
        for name in hashes:
            z.write(out/name,name)
        z.writestr("SHA256.json",json.dumps(hashes,sort_keys=True))
    with ZipFile(target) as z:
        require(json.loads(z.read("SHA256.json")) == hashes and
                all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items()),
                "Report verification failed")
    digest = sha(target)
    with Path(str(target)+".sha256").open("x") as f:
        print(digest,target.name,file=f)
    return target,digest


def run(root, revision):
    out = root/("E60R-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    before = snapshot(root)
    try:
        reports = analyse(root)
        target,digest = publish(out,reports,before,revision)
    finally:
        require(snapshot(root) == before, "Prior evidence changed. Quarantine run.")
    for row in reports["references"]:
        print(row)
    print("PASS | 64 IDS trajectories | 24 controls | 40 comparisons | 491520 client-rounds")
    print("Clean references only. Stage 7C.2b remains open.")
    print(target, "SHA256", digest)


if __name__ == "__main__":
    run(Path(sys.argv[1]),sys.argv[2])
