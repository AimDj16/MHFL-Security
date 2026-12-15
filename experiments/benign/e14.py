"""Offline E1.4 upper-tail screening. Requires only NumPy and the E1.3 archive."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from analyse import flags


def standard(x, ref, robust=True):
    centre = np.median(ref) if robust else np.mean(ref)
    scale = (1.4826 * np.median(abs(ref-centre))) if robust else np.std(ref)
    if scale <= 1e-12:
        raise ValueError("Degenerate reference scale")
    return (x-centre)/scale


def scores(norm, base, dim, layers, widths, past):
    result = dict(raw=norm, rms=norm/np.sqrt(dim), relative=norm/base)
    for key in ("z", "mad", "layer", "temporal"):
        result[key] = np.empty(30)
    for w in (8, 16, 32):
        ix = widths == w
        v = norm[ix]
        result["z"][ix] = standard(v, v, False)
        result["mad"][ix] = standard(v, v)
        result["layer"][ix] = np.mean([standard(a[ix], a[ix]) for a in layers], axis=0)
        result["temporal"][ix] = standard(v, past[:, ix].ravel())
    return result


def load(rows, plan):
    widths = np.array([8, 16, 32])[plan["strata"]]
    if len(rows) != 32 or list(np.bincount(plan["strata"])) != [10]*3:
        raise ValueError("Unexpected experiment shape")
    data = []
    for r, row in enumerate(rows, 1):
        cs = [c for c in row["clients"] if c["assigned"]]
        if row["round"] != r or [c["client"] for c in cs] != list(range(30)):
            raise ValueError("Invalid client or round")
        values = []
        for w, c in zip(widths, cs):
            if c["width"] != w or c["dimension"] != 920*w+10:
                raise ValueError("Unexpected architecture")
            parts = c["delta_norms"]
            layers = [np.hypot(parts[f"{j}.weight"], parts[f"{j}.bias"]) for j in (0, 2)]
            if not np.isclose(np.hypot(*layers), c["norm"], rtol=1e-5) or c["base_norm"] <= 0:
                raise ValueError("Invalid norm")
            values.append([c["norm"], c["base_norm"], c["dimension"], *layers])
        data.append(values)
    if not np.isfinite(data).all():
        raise ValueError("Nonfinite input")
    return np.asarray(data), widths


def run(source, out):
    out.mkdir(parents=True, exist_ok=False)
    summaries, clients, timings, sensitivity = [], [], [], []
    with ZipFile(source) as z, (out/"scores.csv").open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow("setting control method round client width score flag".split())
        meta = json.loads(z.read("allocation.json"))
        from pilot import PIN
        if meta["source"] != PIN or meta["allocation_policy"] != "observation":
            raise ValueError("Unexpected dataset or allocation")
        for setting in ("42-iid", "211-iid", "42-skew", "211-skew"):
            for mode in ("C0", "C1", "C2"):
                rows = [json.loads(line) for line in z.read(f"{setting}-{mode}.jsonl").splitlines()]
                data, widths = load(rows, meta["allocations"][setting])
                weights, variation, tail = {}, {}, {}
                for t in range(5, 32):
                    norm, base, dim, hidden, head = data[t].T
                    result = scores(norm, base, dim, [hidden, head], widths, data[t-5:t,:,0])
                    for method, v in result.items():
                        b = flags(v)
                        if t >= 16:
                            for k in (1, 3, 6):
                                cut = np.sort(v)[-k]
                                high, tied = v > cut, v == cut
                                tail.setdefault((method,k), []).append(
                                    high + tied*((k-high.sum())/tied.sum()))
                        if not np.isfinite(v).all() or not np.isclose(b.sum(), 3):
                            raise ValueError("Invalid screening scores")
                        weights.setdefault(method, []).append(b)
                        variation.setdefault(method, []).append(len(np.unique(v)))
                        writer.writerows((setting, mode, method, t+1, i, widths[i], v[i], b[i])
                                         for i in range(30))
                for (method,k), late in tail.items():
                    freq = np.mean(late, axis=0)
                    rates = [freq[widths == w].mean() for w in (8,16,32)]
                    sensitivity.append([setting,mode,method,k,*rates,np.ptp(rates)])
                for method, history in weights.items():
                    for start, stop in [(6,16), (17,24), (25,32), (17,32)]:
                        window = slice(start-6, stop-5)
                        b = np.asarray(history)[window]
                        count = b.sum(0)
                        rates = np.array([b[:,widths == w].mean(1) for w in (8,16,32)]).T
                        avg = rates.mean(0)
                        summaries.append([setting, mode, method, start, stop, *avg, np.ptp(avg),
                                          np.ptp(rates, axis=1).mean(), count.max(),
                                          sum(count >= len(b)/2), sum(count>0),
                                          min(variation[method][window])])
                        if (start, stop) == (17,32):
                            clients.extend([setting,mode,method,i,widths[i],count[i]] for i in range(30))
                # Timings cover scoring only. No data loading, screening or file writes.
                from timeit import repeat
                timings.append([setting,mode,1e6*min(repeat(
                    lambda: scores(norm,base,dim,[hidden,head],widths,data[26:31,:,0]),
                    number=20,repeat=3))/20])
    for name, header, records in [
        ("summary", "setting control method start stop small medium large gap mean_round_gap max_flags half_or_more ever_flagged min_distinct_scores", summaries),
        ("clients", "setting control method client width flags_17_32", clients),
        ("budgets", "setting control method k small medium large gap", sensitivity),
        ("timing", "setting control microseconds_all_scores_round32", timings)]:
        with (out/(name+".csv")).open("x", newline="") as stream:
            w = csv.writer(stream)
            w.writerow(header.split())
            w.writerows(records)
    (out/"input.sha256").write_text(hashlib.sha256(source.read_bytes()).hexdigest()+"  "+source.name+"\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    run(args.archive, args.output)
