"""E6.0-O. Read-only clean IDS temporal diagnostics, Python 3.10+ and NumPy."""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from e60n import PINS as PREVIOUS, HI, K, WIDTH, require, sha, table
from e60m import CAPS, METHODS

PINS = {**PREVIOUS, "E60N-20261219-161707-984061.zip":
        "3df96b29025271971394bf29b7c2e643bbcde9a879997da2ba7f180a5cf2088f"}
L = next(name for name in PINS if name.startswith("E60L-"))
FIELDS = ("dataset", "condition", "method", "capacity", "seed")
WINDOWS = (1, 8, 16, 32)


def verify(root):
    for name, expected in PINS.items():
        require(sha(root / name) == expected, "Input checksum mismatch " + name)
        print("Verified", name, flush=True)


def matrix():
    for d in WIDTH:
        for seed in ("42", "211"):
            for c in ("HOMO", "HS"):
                for a in CAPS:
                    yield d, c, "FedAvg", a, seed
            for c in ("HM", "HSM"):
                for m in METHODS:
                    yield d, c, m, "Mixed", seed


def residual(x):
    t = np.arange(len(x)) - (len(x)-1)/2
    y = x - x.mean()
    slope = float(t @ y / (t @ t))
    return y - slope*t, slope


def variability(x, w):
    """128 consecutive percentage scores. Compare all widths on endpoints 32..128."""
    require(len(x) == 128 and w in WINDOWS, "Invalid phase/window")
    y = np.convolve(x, np.ones(w)/w, mode="valid")[32-w:]
    r, slope = residual(y)
    changes = np.abs(np.diff(y))
    return dict(window=w, endpoints=len(y), mean_pct=y.mean(), raw_sd_pp=y.std(),
                slope_pp_per_round=slope, detrended_sd_pp=r.std(),
                p95_abs_residual_pp=np.quantile(abs(r), .95),
                max_abs_residual_pp=max(abs(r)),
                residual_gt_1pp_pct=100*np.mean(abs(r) > 1+1e-12),
                p95_step_pp=np.quantile(changes, .95), max_step_pp=max(changes))


def rotation(x, p):
    """Compare adjacent complete cycles after removing each cycle's linear trend."""
    cycles = np.array([residual(v)[0] for v in x.reshape(-1, p)])
    for i, (u, v) in enumerate(zip(cycles, cycles[1:]), 1):
        denom = np.linalg.norm(u)*np.linalg.norm(v)
        yield dict(period=p, cycle=i, next_cycle=i+1, crosses_128=int(i*p == 128),
                   matched_rmse_pp=np.mean((u-v)**2)**.5,
                   half_shift_rmse_pp=np.mean((u-np.roll(v,p//2))**2)**.5,
                   matched_corr=float(u @ v / denom) if denom > 1e-16 else None)


def delivered(rec, row):
    key = row["experiment"]
    require([r["round"] for r in rec] == list(range(257)), key+" round coverage")
    if row["method"] == "FedRolex":
        p = WIDTH[row["dataset"]]
        require(all(rec[t]["axes"] and rec[t]["axes"] == rec[t-p]["axes"]
                    for t in range(p,257)), key+" dispatch rotation")
    names = ["shared"] if row["method"] == "FedAvg" else ["small","medium","large"]
    values = {k:np.array([r["metrics"][k]["macro_f1"] for r in rec], float) for k in names}
    x = np.array([r["common_macro_f1"] for r in rec], float)
    for y in [x, *values.values()]:
        require(y.shape == (257,) and np.all((0 <= y) & (y <= 1)), key+" invalid score")
    require(np.max(abs(np.mean(list(values.values()), axis=0)-x)) < 1e-12,
            key+" delivered scores")
    return {"federation": x, **values}


def audit(hi, k, old):
    index = table(k, "primary64.csv")
    require(len(index)==64 and {tuple(r[f] for f in FIELDS) for r in index} == set(matrix())
            and len({r["experiment"] for r in index})==64, "Primary matrix mismatch")
    sources = {}
    for z, n in [(hi,48),(k,16)]:
        rows = table(z,"summary.csv")
        require(len(rows)==n, "Summary count")
        for r in rows:
            require(r["experiment"] not in sources, "Duplicate summary")
            sources[r["experiment"]] = z,r
    prior = table(old,"trajectories64.csv")
    refs = {r["experiment"]:r for r in prior}
    require(len(prior)==len(refs)==64, "E60L index")
    stats, cycles, blocks = [], [], []
    for row in index:
        key = row["experiment"]
        z, ref = sources[key]
        meta = {f:row[f] for f in ("experiment", *FIELDS)}
        require(row["archive"] == (HI if z is hi else "E60K")
                and all(row[f]==ref[f] for f in ("dataset","condition","method","seed","allocation","initial"))
                and all(refs[key][f]==v for f,v in meta.items()), key+" identity")
        with z.open("evidence/"+key+"/rounds.jsonl") as stream:
            series = delivered([json.loads(line) for line in stream],row)
        x = series["federation"]
        for src, field, end in [(row,"mean256",256),(ref,"mean256",256),
                                (refs[key],"mean97_128",128),(refs[key],"mean225_256",256)]:
            require(abs(x[end-31:end+1].mean()-float(src[field])) < 1e-12, key+" mean drift")
        for label, raw in series.items():
            info = dict(meta, delivered=label)
            y = 100*raw[1:]
            for start in (0,128):
                phase = y[start:start+128]
                for w in WINDOWS:
                    stats.append(dict(info, phase_start=start+1, phase_end=start+128,
                                      first_endpoint=start+32, **variability(phase,w)))
            for start in range(0,256,32):
                b = y[start:start+32]
                blocks.append(dict(info,start=start+1,end=start+32,mean_pct=b.mean(),
                                   sd_pp=b.std(),detrended_sd_pp=residual(b)[0].std()))
            if row["method"]=="FedRolex":
                cycles.extend(dict(info,**v) for v in rotation(y,WIDTH[row["dataset"]]))
    require((len(stats),len(blocks),len(cycles))==(1664,1664,128), "Incomplete output")
    return {"variability":stats, "blocks32":blocks, "rotation":cycles}


def summary(stats):
    for group in ("federation","shared","small","medium","large"):
        for start in (1,129):
            for w in WINDOWS:
                rows = [r for r in stats if (r["delivered"],r["phase_start"],r["window"]) ==
                        (group,start,w)]
                q = [r["p95_abs_residual_pp"] for r in rows]
                yield dict(delivered=group,start=start,window=w,n=len(q),
                           median_sd_pp=np.median([r["detrended_sd_pp"] for r in rows]),
                           median_p95_pp=np.median(q),max_p95_pp=max(q),
                           p95_over_1pp=sum(v>1+1e-12 for v in q))


def run(root):
    verify(root)
    try:
        with ZipFile(root/HI) as hi, ZipFile(root/K) as k, ZipFile(root/L) as old:
            tables = audit(hi,k,old)
        tables["summary"] = list(summary(tables["variability"]))
    finally:
        verify(root)
    out = root/("E60O-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    out.mkdir()
    for name, rows in tables.items():
        with (out/(name+".csv")).open("x",newline="",encoding="utf-8") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    manifest = dict(inputs=PINS, verified_before_and_after=True,
                    code={n:sha(Path(__file__).with_name(n)) for n in
                          ("e60o.py","e60m.py","e60n.py","run_e60o.ps1","test_e60o.py")},
                    trajectories=64, delivered=144, rotations_checked=8,
                    metric="clean development Macro-F1", round_zero_excluded=True,
                    tolerance_frozen=False, numpy=np.__version__, python=sys.version,
                    rows={k:len(v) for k,v in tables.items()})
    with (out/"verification.json").open("x") as f:
        json.dump(manifest,f,indent=2)
    dest = out.with_suffix(".zip")
    with ZipFile(dest,"x",compression=ZIP_DEFLATED) as z:
        for file in sorted(out.iterdir()):
            z.write(file,file.name)
    with ZipFile(dest) as z:
        require(z.testzip() is None and all(z.read(f.name)==f.read_bytes() for f in out.iterdir()),
                "Report verification failed")
    digest = sha(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        f.write(digest+"  "+dest.name+"\n")
    print("PASS | 64 clean trajectories | 144 delivered series | 8 rotations | 6 archives preserved")
    print("Series  PhaseStart  Window  N  MedianSD_pp  MedianP95_pp  MaxP95_pp  P95over1pp")
    for r in tables["summary"]:
        if r["delivered"]=="federation" or (r["start"]==129 and r["window"]==32):
            print("{delivered:10} {start:3} {window:7} {n:4} {median_sd_pp:10.3f} "
                  "{median_p95_pp:12.3f} {max_p95_pp:10.3f} {p95_over_1pp:5}".format(**r))
    print("Clean detrended variability only. No recovery threshold selected.")
    print("Report",dest,"SHA256",digest)
    return dest


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/"MHFL-results")
