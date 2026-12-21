"""Read-only calibration of the fixed Gaussian sigma from clean runs.

Reads the per-client update RMS recorded in clean trajectory folders
(``round-NNN.npz`` whose JSON ``record`` holds ``clients[*].rms``, as written by the
image workers) and reports two candidate reference statistics side by side:

* ``e60r_median_of_round_means``: per history, the temporal median over the window of
  the round mean RMS (30 clients weighted equally, zeros included); then the median
  across histories, averaging the central pair. This is the frozen IDS E6.0-R rule.
* ``pooled_individual_median``: the median of all individual client RMS values over
  every history and window round, as written in qualify-image-parameters.md.

Sigma candidates are ``multiplier x reference`` for each rule. The script chooses
neither rule nor multiplier. It never trains, never reads attacked output, never
writes inside an input folder, and refuses to overwrite an output directory.
Verify the archive checksums before running it: only the ``record`` entry of each
checkpoint is read, so the per-checkpoint array checksums are not re-checked.
"""
import argparse
import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

import numpy as np

from unified_attacks import calibrate_sigma

RULES = ("e60r_median_of_round_means", "pooled_individual_median")
DEFAULT_MULTIPLIERS = (0.25, 0.5, 1.0)


class CalibrationError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise CalibrationError(message)


def read_history(folder, window, allow_missing=False):
    """Return per-client RMS arrays for rounds window[0]..window[1] (inclusive)."""
    folder, (start, stop) = Path(folder), window
    files = sorted(folder.glob("round-*.npz"))
    _require(files, f"No round-*.npz checkpoints in {folder}")
    _require(all(p.name == f"round-{r:03}.npz" for r, p in enumerate(files)),
             f"Non-contiguous checkpoints in {folder}")
    _require(stop < len(files), f"{folder} has rounds 0 to {len(files) - 1}, window ends at {stop}")
    rounds, missing, digest = [], [], hashlib.sha256()
    for r in range(start, stop + 1):
        with np.load(files[r], allow_pickle=False) as z:
            row = json.loads(str(z["record"]))
        _require(row.get("round") == r, f"Round {r} record is out of sequence in {folder}")
        clients = row.get("clients")
        values = [c.get("rms") for c in clients] if clients else []
        if not values or any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in values):
            _require(allow_missing, f"Round {r} of {folder} has no per-client RMS records")
            missing.append(r)
            continue
        values = np.asarray(values, dtype=float)
        _require(np.isfinite(values).all() and (values >= 0).all(),
                 f"Round {r} of {folder} has a non-finite or negative RMS")
        digest.update(json.dumps(clients, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        rounds.append(values)
    _require(rounds, f"No usable rounds in {folder}")
    return dict(rounds=rounds, missing=missing, records_sha256=digest.hexdigest())


def summarise(history):
    means = [float(r.mean()) for r in history["rounds"]]
    pooled = np.concatenate(history["rounds"])
    return dict(rounds_used=len(means), missing_rounds=history["missing"],
                client_round_observations=int(pooled.size), zero_rms_count=int((pooled == 0).sum()),
                temporal_median_of_round_means=float(statistics.median(means)),
                pooled_median=float(np.median(pooled)), records_sha256=history["records_sha256"])


def references(histories):
    """Both candidate references from per-history data (pure function)."""
    _require(histories, "No histories supplied")
    a = statistics.median([float(statistics.median([float(r.mean()) for r in h["rounds"]]))
                           for h in histories.values()])
    b = float(np.median(np.concatenate([np.concatenate(h["rounds"]) for h in histories.values()])))
    return {RULES[0]: float(a), RULES[1]: b}


def run(output, dataset, histories, window, multipliers=DEFAULT_MULTIPLIERS,
        allow_missing=False, expect_histories=None):
    output = Path(output)
    _require(not output.exists(), f"Output directory already exists: {output}")
    _require(isinstance(window, (tuple, list)) and len(window) == 2 and 1 <= window[0] <= window[1],
             "window must be (start, stop) with 1 <= start <= stop; round 0 is excluded")
    _require(histories, "No histories supplied")
    _require(expect_histories is None or len(histories) == expect_histories,
             f"Expected {expect_histories} histories, got {len(histories)}")
    loaded = {label: read_history(folder, tuple(window), allow_missing) for label, folder in histories.items()}
    summary = {label: summarise(h) for label, h in loaded.items()}
    refs = references(loaded)
    sigmas = {rule: {str(m): calibrate_sigma([ref], m) for m in multipliers} for rule, ref in refs.items()}
    result = dict(dataset=dataset, window=list(window), histories=summary, references=refs,
                  ratio_pooled_over_round_mean=(refs[RULES[1]] / refs[RULES[0]]
                                                 if refs[RULES[0]] else None),
                  sigma_candidates=sigmas, multipliers=list(multipliers),
                  rule_chosen=None, multiplier_chosen=None,
                  note="Neither rule nor multiplier is chosen here. Register one before any attacked run "
                       "and never retune by capacity, mechanism or attacked outcomes.")
    output.mkdir(parents=True)
    (output / "calibration.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n",
                                             encoding="utf-8")
    with open(output / "histories.csv", "w", newline="", encoding="utf-8") as stream:
        fields = ["label", "rounds_used", "missing_rounds", "client_round_observations", "zero_rms_count",
                  "temporal_median_of_round_means", "pooled_median", "records_sha256"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for label, row in summary.items():
            writer.writerow(dict(label=label, **{k: row[k] for k in fields[1:]}))
    sums = [f"{hashlib.sha256((output / n).read_bytes()).hexdigest()}  {n}\n"
            for n in ("calibration.json", "histories.csv")]
    (output / "SHA256SUMS.txt").write_text("".join(sums), encoding="utf-8")
    return result


def _pair(text):
    label, sep, folder = text.partition("=")
    if not sep or not label or not folder:
        raise argparse.ArgumentTypeError("use LABEL=FOLDER")
    return label, folder


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", help="new directory for the report; must not exist")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--window", required=True, nargs=2, type=int, metavar=("START", "STOP"),
                        help="inclusive clean rounds to use; there is no default")
    parser.add_argument("--history", required=True, action="append", type=_pair, metavar="LABEL=FOLDER")
    parser.add_argument("--multipliers", nargs="+", type=float, default=list(DEFAULT_MULTIPLIERS))
    parser.add_argument("--expect-histories", type=int)
    parser.add_argument("--allow-missing", action="store_true",
                        help="skip rounds without per-client RMS and report them")
    args = parser.parse_args(argv)
    labels = [label for label, _ in args.history]
    if len(set(labels)) != len(labels):
        parser.error("history labels must be unique")
    try:
        result = run(args.output, args.dataset, dict(args.history), tuple(args.window), args.multipliers,
                     args.allow_missing, args.expect_histories)
    except CalibrationError as error:
        print("FAILED:", error, file=sys.stderr)
        return 1
    print(json.dumps({k: result[k] for k in ("dataset", "references", "ratio_pooled_over_round_mean",
                                             "sigma_candidates")}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
