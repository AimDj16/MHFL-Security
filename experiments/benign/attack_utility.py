"""Check paired attack outputs and report development macro-F1 loss per model."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from attacks import KINDS, LEVELS
from e12 import read


def utility(source):
    meta = json.loads((source/"verified.json").read_text())
    if not meta.get("propagated"):
        raise ValueError("Expected a completed --attacks run")
    rounds = 2 if meta["source"] == "synthetic" else 32
    cases = {f"{kind}-{pct}" for kind in KINDS for pct in LEVELS}
    for seed in (42, 211):
        for distribution in ("iid", "skew"):
            for mode in meta.get("controls", ("C0", "C1", "C2")):
                key = f"{seed}-{distribution}-{mode}"
                rows = read(source/f"{key}.jsonl")
                if [r["round"] for r in rows] != list(range(1, rounds+1)):
                    raise ValueError(f"Incomplete trajectory {key}")
                for row in rows:
                    scores = row["dev_f1_after"]
                    if set(scores) != cases | {"clean-0"}:
                        raise ValueError(f"Incomplete conditions in {key}")
                    for name, values in scores.items():
                        if set(values) != ({"8", "16", "32"} if mode == "C2" else {"32"}):
                            raise ValueError(f"Unexpected model widths in {key}")
                        if not all(0 <= score <= 1 for score in values.values()):
                            raise ValueError(f"Invalid macro F1 in {key}")
                    for case in sorted(cases):
                        kind, pct = case.split("-")
                        if row["round"] == 1:
                            honest = np.array(row["ranks"]) > int(pct)//10
                            norms = row["magnitudes"]
                            if not np.array_equal(np.array(norms[case])[honest],
                                                  np.array(norms["clean-0"])[honest]):
                                raise ValueError(f"Honest first-round updates changed in {key}")
                        for width, score in scores[case].items():
                            clean = scores["clean-0"][width]
                            yield (seed, distribution, mode, row["round"], kind, pct, width,
                                   clean, score, clean-score)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = list(utility(args.source))
    with args.output.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("seed distribution control round attack percent width clean_f1 attacked_f1 f1_drop".split())
        writer.writerows(rows)
