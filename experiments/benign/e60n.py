"""Read-only E6.0-N clean dimensionality and local-update audit. Python 3.10+, NumPy."""
import argparse
import csv
import io
import json
import hashlib
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from e60m import PINS as EARLIER, HI, K, CAPS, WIDTH, require, sha, table, read_populations

PINS = {**EARLIER, "E60M-20261219-160805-911025.zip":
        "2367582d7e39960f93518a2837dd7dc40ea7c8d32462340aab38a83ef20d3f58"}
SPEC = {"5g-nidd": (89, 9), "ton-iot": (881, 10)}
PARTIAL = ("HeteroFL", "FedRolex")
WINDOWS = ((1, 256), (1, 128), (129, 256), (97, 128), (225, 256))


def verify(root):
    for name, h in PINS.items():
        require(sha(root / name) == h, "Source SHA256 mismatch: " + name)
        print("Verified", name, flush=True)


def architecture(d, w):
    n, k = SPEC[d]
    return (n, w, k) if d == "5g-nidd" else (n, w, w // 2, k)


def dim(shape):
    return sum((a + 1) * b for a, b in zip(shape, shape[1:]))


def model(ck, shape, prefix=""):
    layers = []
    for j, (n, m) in enumerate(zip(shape, shape[1:])):
        name = prefix + str(2*j)
        weight, bias = ck[name+".weight"], ck[name+".bias"]
        require(weight.shape == (m, n) and bias.shape == (m,), name+" tensor shape")
        for a in (weight, bias):
            require(a.dtype == np.float32 and np.isfinite(a).all(), name+" invalid tensor")
        layers.append((weight, bias))
    return layers


def base_norm(layers, shape, axes=None, coverage=None):
    prev = np.arange(shape[0])
    squared = 0.
    for j, (w, b) in enumerate(layers):
        units = np.arange(len(b)) if axes is None else np.asarray(axes[j])
        if axes is not None:
            mask = np.ix_(units, prev)
            coverage[j][0][mask] = True
            coverage[j][1][units] = True
            w, b = w[mask], b[units]
        require(w.shape == (shape[j+1], shape[j]), "Dispatched shape mismatch")
        squared += np.square(w, dtype=float).sum() + np.square(b, dtype=float).sum()
        prev = units
    return float(np.sqrt(squared))


def dispatch_norms(ck, d, method, widths, record, coverage):
    # Evidence row t describes the outgoing model for round t+1.
    t = record["round"]
    require(record["dispatch"] == t+1, "Dispatch offset")
    partial = method in PARTIAL
    axes = record["axes"]
    out = {}
    if partial:
        shape = architecture(d, WIDTH[d])
        parent = model(ck, shape)
        require(set(axes) == set(map(str, widths)), "Missing dispatch map")
    else:
        require(not axes, "Unexpected partial map")
    for w in widths:
        sub = architecture(d, w)
        if partial:
            mapped = axes[str(w)]
            expected = [((np.arange(size) + (t if method == "FedRolex" and j < len(sub)-1 else 0))
                         % shape[j]).tolist() for j, size in enumerate(sub[1:], 1)]
            require(mapped == expected, "Coordinate map drift")
            if w not in coverage:
                coverage[w] = [(np.zeros_like(a, bool), np.zeros_like(b, bool)) for a,b in parent]
            out[w] = base_norm(parent, sub, mapped, coverage[w])
        else:
            out[w] = base_norm(model(ck, sub, "" if method == "FedAvg" else f"{w}/"), sub)
    return out


def client_values(record, widths, sizes, dims):
    require(len(record["clients"]) == len(widths) == 30, "Client count")
    vals = []
    for i, c in enumerate(record["clients"]):
        w = widths[i]
        require(c.get("id", c.get("client")) == i and c["width"] == w and
                c.get("samples", c.get("n")) == sizes[i], "Client metadata")
        val = float(c["l2"])
        require(np.isfinite(val) and val >= 0 and
                np.isclose(c["rms"], val / np.sqrt(dims[w]), rtol=1e-10, atol=1e-14),
                "Invalid L2/RMS")
        vals.append(val)
    require(record["model_bytes_each_way"] == 4 * sum(dims[w] for w in widths), "Payload mismatch")
    return np.asarray(vals)


def summarise(tag, x, bases, n):
    # x is round x client. A client mean is one observation in between-client statistics.
    average = x.mean(axis=1)
    across = x.mean(axis=0)
    return dict(**tag, clients=x.shape[1], observations=x.size, parameters=n,
                base_l2_mean=float(bases.mean()), l2_mean=float(x.mean()),
                rms_mean=float(x.mean()/np.sqrt(n)), l2_sd=float(x.std()),
                l2_p05=float(np.percentile(x, 5)), l2_median=float(np.median(x)),
                l2_p95=float(np.percentile(x, 95)), zero_count=int((x == 0).sum()),
                mean_within_round_sd=float(x.std(axis=1).mean()),
                sd_client_means=float(across.std()), sd_round_means=float(average.std()))


def trajectory(z, info, reports):
    key, d, method = (info[k] for k in ("experiment", "dataset", "method"))
    path = "evidence/"+key+"/"
    pop = json.loads(z.read(path+"population.json"))
    widths = pop["widths"]
    sizes = np.asarray(pop["counts"]).sum(axis=1)
    unique = sorted(set(widths))
    dims = {w:dim(architecture(d,w)) for w in unique}
    require(len(pop["classes"]) == SPEC[d][1], key+" output count")
    base = {w:[] for w in unique}
    coverage = {}
    updates = []
    context = None
    with z.open(path+"rounds.jsonl") as stream:
        previous = json.loads(next(stream))
        require(previous["round"] == 0 and not previous["clients"], key+" initial state")
        for t in range(1,257):
            row = json.loads(next(stream))
            require(row["round"] == t, key+" missing or repeated round")
            vals = client_values(row, widths, sizes, dims)
            with np.load(io.BytesIO(z.read(f"training/{key}/round-{t-1:03}.npz")),
                         allow_pickle=False) as ck:
                rec = json.loads(str(ck["record"]))
                if context is None:
                    context = rec["context"]
                require(rec["round"] == t-1 and rec["context"] == context, key+" checkpoint identity")
                norms = dispatch_norms(ck,d,method,unique,previous,coverage)
            for w in unique:
                base[w].append(norms[w])
            updates.append(vals)
            previous = row
        require(not stream.read().strip(), "Unexpected rounds")
    for w in unique:
        cap = CAPS[[WIDTH[d]//4, WIDTH[d]//2, WIDTH[d]].index(w)]
        tag = dict(info, capacity=cap)
        x = np.asarray(updates)[:,np.asarray(widths)==w]
        n = dims[w]
        b = np.asarray(base[w])
        parent = dim(architecture(d,WIDTH[d])) if method in PARTIAL else None
        union = sum(int(v.sum()) for pair in coverage[w] for v in pair) if parent else None
        reports["dimensions"].append(dict(**tag, layers="x".join(map(str,architecture(d,w))),
            trainable=n, transmitted=n, bytes_per_model=4*n, parent_parameters=parent,
            parent_fraction=n/parent if parent else None, distinct_parent_coordinates=union,
            union_fraction=union/parent if parent else None))
        for t, (values, norm) in enumerate(zip(x,b),1):
            reports["rounds"].append(dict(**tag, round=t, base_l2=norm, l2_mean=values.mean(),
                l2_sd=values.std(), rms_mean=values.mean()/np.sqrt(n), zeros=int((values==0).sum())))
        for first,last in WINDOWS:
            tag2 = dict(**tag, first=first, last=last)
            reports["windows"].append(summarise(tag2,x[first-1:last],b[first-1:last],n))


def compare(rows):
    pairs = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in ("dataset","condition","method","capacity","first","last"))
        pairs[key][str(r["seed"])] = r
    result = []
    for key,pair in sorted(pairs.items()):
        require(set(pair)=={"42","211"}, "Seed pairing")
        a,b = pair["42"],pair["211"]
        require(a["parameters"]==b["parameters"], "Seed dimension mismatch")
        row = dict(zip(("dataset","condition","method","capacity","first","last"),key))
        for metric in ("l2_mean","rms_mean","base_l2_mean","mean_within_round_sd"):
            row[metric+"_42"],row[metric+"_211"] = a[metric],b[metric]
            row[metric] = (a[metric]+b[metric])/2
        result.append(row)
    return result


def save(root, reports):
    out = root / ("E60N-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    out.mkdir()
    for name, rows in reports.items():
        with (out/(name+".csv")).open("x",encoding="utf-8-sig",newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    meta = dict(inputs=PINS, python=sys.version, numpy=np.__version__,
                sources={n:sha(Path(__file__).with_name(n)) for n in ("e60n.py","e60m.py")},
                rows={n:len(v) for n,v in reports.items()}, training_only=True,
                stage6b_frozen=False, raw_client_vectors=False, norms_from="archived client L2")
    with (out/"verification.json").open("x") as f:
        json.dump(meta,f,indent=2)
    inventory={p.name:sha(p) for p in out.iterdir()}
    target=out.with_suffix(".zip")
    with ZipFile(target,"x",ZIP_DEFLATED) as z:
        for name in inventory:
            z.write(out/name,name)
        z.writestr("SHA256.json",json.dumps(inventory,sort_keys=True))
    with ZipFile(target) as z:
        require(json.loads(z.read("SHA256.json"))==inventory and
                all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in inventory.items()),
                "Output archive mismatch")
    digest=sha(target)
    with Path(str(target)+".sha256").open("x") as f:
        print(digest,target.name,file=f)
    print("ZIP",target,"SHA256",digest)
    return target


def run(root):
    verify(root)
    reports=defaultdict(list)
    with ZipFile(root/HI) as hi, ZipFile(root/K) as k:
        _,index=read_populations(hi,k)
        for i,info in enumerate(index,1):
            print(i,"/ 64",info["experiment"],flush=True)
            trajectory(k if info["capacity"] in CAPS[:2] else hi,info,reports)
    reports["seed_pairs"]=compare(reports["windows"])
    require([len(reports[n]) for n in ("dimensions","rounds","windows","seed_pairs")]
            ==[144,36864,720,360],"Incomplete audit")
    require(sum(r["observations"] for r in reports["windows"] if r["first"]==1 and
                r["last"]==256)==491520,"Update coverage")
    verify(root)
    print("TRAINABLE / TRANSMITTED PARAMETERS AND BYTES PER MODEL")
    for d in WIDTH:
        for cap in CAPS:
            group = [v for v in reports["dimensions"] if v["dataset"]==d and v["capacity"]==cap]
            require(len({v["trainable"] for v in group})==1, "Capacity mismatch")
            row=group[0]
            print(d,cap,row["layers"],row["trainable"],row["transmitted"],row["bytes_per_model"])
    print("TWO-SEED CLEAN MEANS | local update RMS, not server movement")
    print("Dataset  Mode Method        Tier    RMS97-128    RMS225-256    L2_1-256    BaseL2_1-256")
    grouped=defaultdict(dict)
    for v in reports["seed_pairs"]:
        group=tuple(v[k] for k in ("dataset","condition","method","capacity"))
        grouped[group][v["first"],v["last"]]=v
    for (d,c,m,a),g in sorted(grouped.items()):
        print(f"{d:8} {c:4} {m:13} {a:6} {g[97,128]['rms_mean']:12.6g} "
              f"{g[225,256]['rms_mean']:12.6g} {g[1,256]['l2_mean']:12.6g} "
              f"{g[1,256]['base_l2_mean']:12.6g}")
    target=save(root,reports)
    print("PASS | 64 clean trajectories | 491520 client-rounds | 5 inputs unchanged")
    return target


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,nargs="?",default=Path.home()/"MHFL-results")
    run(parser.parse_args().root)
