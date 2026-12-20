"""Check E1.2 against a completed baseline and summarise per-width diagnostics."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from analyse import analyse


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def verify(base, out):
    meta = json.loads((base/"allocation.json").read_text())
    if meta != json.loads((out/"allocation.json").read_text()):
        raise ValueError("Allocation mismatch")
    analyse(out)
    summary = []
    for key in meta["allocations"]:
        for method in ("FedAvg", "FedRolex"):
            name = f"{key}-{method}.jsonl"
            original = read(base/name)
            if original != read(out/name):
                raise ValueError(f"Baseline replay differs in {name}")
            side = read(out/"diagnostics"/name)
            if len(side) != len(original)-1:
                raise ValueError("Missing diagnostic rounds")
            for r, (ref, diag) in enumerate(zip(original[1:], side), 1):
                if diag["round"] != r or len(diag["clients"]) != 30:
                    raise ValueError("Incomplete diagnostic round")
                groups = {}
                for c, d in zip(ref["clients"], diag["clients"]):
                    w = c["width"]
                    info = diag["widths"][str(w)]
                    offset = r-1 if method == "FedRolex" else 0
                    if (c["client"] != d["client"] or w != d["width"] or
                            info["hidden_indices"] != [(offset+j) % 32 for j in range(w)]):
                        raise ValueError("Diagnostic mapping mismatch")
                    parts = d["delta_norms"]
                    hidden, head = [sum(parts[f"{layer}.{k}"]**2 for k in ("weight", "bias"))
                                    for layer in (0, 2)]
                    norm = c["norm"]
                    if not np.isclose(np.sqrt(hidden+head), norm, rtol=1e-5):
                        raise ValueError("Layer norms disagree with total")
                    before = d["loss_before"]
                    values = [norm, norm/d["base_norm"], before, d["loss_after"],
                              before-d["parent_loss"], before-d["loss_after"],
                              np.sqrt(hidden), np.sqrt(head), info["dev_f1_before"]]
                    if not np.isfinite(values).all():
                        raise ValueError("Nonfinite measurement")
                    groups.setdefault(w, []).append(values)
                for w, values in sorted(groups.items()):
                    summary.append([key, method, r, w, *np.median(values, axis=0)])
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = verify(args.baseline, args.output)
    with (args.output/"width-medians.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("setting method round width norm relative_norm loss_before loss_after "
                        "extraction_loss_gap local_loss_drop hidden_norm head_norm dev_f1_before".split())
        writer.writerows(rows)
    print("PASS: baseline logs matched, diagnostic rows verified:", len(rows))
