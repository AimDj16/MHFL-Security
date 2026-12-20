"""Summarise one prespecified, blinded error event on a matched evaluation panel."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ORDINARY = ("reference", "candidate")
CONTROLS = ("reference_variant", "candidate_variant", "reference_placebo", "candidate_placebo")


def audit(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        header = tuple(reader.fieldnames or ())
        if header not in (("sample", "group") + ORDINARY, ("sample", "group") + ORDINARY + CONTROLS):
            raise ValueError("Expected one matched panel with either zero or all four control columns")
        rows = list(reader)
    if not rows or any(None in r or any(not v or not v.strip() for v in r.values()) for r in rows):
        raise ValueError("Incomplete paired observations")
    if len({r["sample"] for r in rows}) != len(rows):
        raise ValueError("Each sample may occur once")
    fields = header[2:]
    codes = np.array([[r[k] for k in fields] for r in rows])
    if not np.isin(codes, ["C", "E", "O"]).all():
        raise ValueError("Use C for correct, E for the specified error and O for other errors")
    _, index, sizes = np.unique([r["group"] for r in rows], return_inverse=True, return_counts=True)
    event = (codes == "E").astype(float)
    delta = event[:, 1] - event[:, 0]
    correct = codes[:, 0] == "C"
    metrics = {"event_change": delta}
    if len(fields) == 6:
        metrics["variant_interaction"] = event[:, 3] - event[:, 2] - delta
        metrics["placebo_interaction"] = event[:, 5] - event[:, 4] - delta
        metrics["variant_minus_placebo"] = metrics["variant_interaction"] - metrics["placebo_interaction"]

    def summary(weights):
        def mean(x):
            return float(np.average(x, weights=weights))
        return dict(error_rates={k: mean(event[:, i]) for i, k in enumerate(fields)},
                    accuracy={k: mean(codes[:, i] == "C") for i, k in enumerate(fields)},
                    event_given_reference_correct=(
                        float(np.average(event[correct, 1], weights=weights[correct])) if correct.any() else None),
                    **{k: mean(v) for k, v in metrics.items()})

    return dict(panel_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                rows=len(rows), groups=len(sizes), reference_correct=int(correct.sum()),
                newly_observed=int((delta > 0).sum()), no_longer_observed=int((delta < 0).sum()),
                correct_to_event=int(event[correct, 1].sum()),
                by_row=summary(np.ones(len(rows))), by_group=summary(1.0 / sizes[index]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = audit(args.panel)
    with args.output.open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False)
