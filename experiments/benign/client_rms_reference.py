"""Read-only calibration of the fixed Gaussian sigma from clean runs.

Reads the per-client update RMS recorded in clean trajectory checkpoints
(``round-NNN.npz`` whose JSON ``record`` holds ``clients[*].rms``) and reports two
candidate reference statistics side by side:

* ``e60r_median_of_round_means``: per history, the temporal median over the window of
  the round mean RMS (30 clients weighted equally, zeros included); then the median
  across histories, averaging the central pair. This is the frozen IDS E6.0-R rule.
* ``pooled_individual_median``: the median of all individual client RMS values over
  every history and window round, as written in qualify-image-parameters.md.

Sigma candidates are ``multiplier x reference`` for each rule. The script chooses
neither rule nor multiplier. It never trains, never reads attacked output, never
writes inside an input folder, and refuses to overwrite an output directory.

Three ways to run it:

* ``client_rms_reference.py OUTPUT --dataset .. --window A B --history LABEL=FOLDER ..``
  one machine, extracted run folders.
* ``client_rms_reference.py extract OUTPUT --source ROOT --window A B``
  on each machine that holds clean runs: finds every history under ROOT, whether in a
  folder or inside a ZIP (no unzipping), and writes a small checksummed bundle.
* ``client_rms_reference.py combine OUTPUT --extracts BUNDLE.. --dataset .. --include REGEX``
  anywhere: merges the bundles from all machines and writes the same report.

Only the ``record`` entry of each checkpoint is read, so per-checkpoint array
checksums are not re-checked. ZIP archives are hashed, and compared with a
``.sha256`` sidecar when one exists.
"""
import argparse
import csv
import hashlib
import io
import json
import platform
import re
import statistics
import sys
import zipfile
from pathlib import Path

import numpy as np

from unified_attacks import calibrate_sigma

RULES = ("e60r_median_of_round_means", "pooled_individual_median")
DEFAULT_MULTIPLIERS = (0.25, 0.5, 1.0)
EXTRACT_FORMAT = "mhfl-rms-extract-v1"
MEMBER = re.compile(r"^(?:(?P<prefix>.*)/)?round-(?P<n>\d{3,})\.npz$")
HEX64 = re.compile(r"(?i)\b([a-f0-9]{64})\b")


class CalibrationError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise CalibrationError(message)


def _check_window(window):
    _require(isinstance(window, (tuple, list)) and len(window) == 2 and 1 <= window[0] <= window[1],
             "window must be (start, stop) with 1 <= start <= stop; round 0 is excluded")
    return int(window[0]), int(window[1])


def _load_record(source):
    with np.load(source, allow_pickle=False) as z:
        return json.loads(str(z["record"]))


def _collect(get, available, window, where, allow_missing):
    """Per-client RMS arrays for rounds window[0]..window[1] (inclusive)."""
    start, stop = window
    _require(stop < available, f"{where} has rounds 0 to {available - 1}, window ends at {stop}")
    rounds, missing, digest = [], [], hashlib.sha256()
    for r in range(start, stop + 1):
        row = get(r)
        _require(row.get("round") == r, f"Round {r} record is out of sequence in {where}")
        clients = row.get("clients")
        values = [c.get("rms") for c in clients] if clients else []
        if not values or any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in values):
            _require(allow_missing, f"Round {r} of {where} has no per-client RMS records")
            missing.append(r)
            continue
        values = np.asarray(values, dtype=float)
        _require(np.isfinite(values).all() and (values >= 0).all(),
                 f"Round {r} of {where} has a non-finite or negative RMS")
        digest.update(json.dumps(clients, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        rounds.append(values)
    _require(rounds, f"No usable rounds in {where}")
    return dict(rounds=rounds, missing=missing, records_sha256=digest.hexdigest())


def read_history(folder, window, allow_missing=False, where=None):
    folder = Path(folder)
    where = where or str(folder)
    files = sorted(folder.glob("round-*.npz"))
    _require(files, f"No round-*.npz checkpoints in {where}")
    _require(all(p.name == f"round-{r:03}.npz" for r, p in enumerate(files)),
             f"Non-contiguous checkpoints in {where}")
    return _collect(lambda r: _load_record(files[r]), len(files), window, where, allow_missing)


def _zip_groups(archive):
    groups = {}
    for name in archive.namelist():
        match = MEMBER.match(name)
        if match:
            groups.setdefault(match["prefix"] or "", {})[int(match["n"])] = name
    return groups


def read_zip_history(archive, members, window, where, allow_missing=False):
    _require(sorted(members) == list(range(len(members))), f"Non-contiguous checkpoints in {where}")
    return _collect(lambda r: _load_record(io.BytesIO(archive.read(members[r]))), len(members), window,
                    where, allow_missing)


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def sidecar_digest(path):
    """SHA-256 from ``X.zip.sha256`` or ``X.sha256`` if present, else None."""
    path = Path(path)
    for candidate in (Path(str(path) + ".sha256"), path.with_suffix(".sha256")):
        if candidate.is_file():
            found = HEX64.search(candidate.read_text(encoding="utf-8", errors="replace"))
            _require(found, f"No SHA-256 in sidecar {candidate.name}")
            return found.group(1).lower()
    return None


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


def _write_report(output, dataset, loaded, window, multipliers, revision, selection=None):
    output = Path(output)
    _require(not output.exists(), f"Output directory already exists: {output}")
    summary = {label: summarise(h) for label, h in loaded.items()}
    refs = references(loaded)
    sigmas = {rule: {str(m): calibrate_sigma([ref], m) for m in multipliers} for rule, ref in refs.items()}
    result = dict(dataset=dataset, window=list(window), revision=revision, histories=summary, references=refs,
                  ratio_pooled_over_round_mean=(refs[RULES[1]] / refs[RULES[0]]
                                                 if refs[RULES[0]] else None),
                  sigma_candidates=sigmas, multipliers=list(multipliers), selection=selection,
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


def run(output, dataset, histories, window, multipliers=DEFAULT_MULTIPLIERS,
        allow_missing=False, expect_histories=None, revision=None):
    """One machine, extracted run folders."""
    _require(not Path(output).exists(), f"Output directory already exists: {output}")
    window = _check_window(window)
    _require(histories, "No histories supplied")
    _require(expect_histories is None or len(histories) == expect_histories,
             f"Expected {expect_histories} histories, got {len(histories)}")
    loaded = {label: read_history(folder, window, allow_missing) for label, folder in histories.items()}
    return _write_report(output, dataset, loaded, window, multipliers, revision)


# ---- extract: run on each machine that holds clean runs -------------------------------------

def _payload_sha256(rounds):
    return hashlib.sha256(json.dumps(rounds, separators=(",", ":")).encode("utf-8")).hexdigest()


def extract(output, root, window, allow_missing=False, revision=None, host=None):
    """Find every clean history under ``root`` (folders or ZIPs) and write a small bundle."""
    output, root = Path(output), Path(root)
    _require(not output.exists(), f"Output directory already exists: {output}")
    _require(root.is_dir(), f"Source folder not found: {root}")
    window = _check_window(window)
    found, skipped = [], []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".zip"):
        rel = path.relative_to(root).as_posix()
        try:
            archive = zipfile.ZipFile(path)
        except zipfile.BadZipFile:
            skipped.append(dict(label=rel, reason="not a readable ZIP"))
            continue
        with archive:
            groups = _zip_groups(archive)
            if not groups:
                continue
            digest, sidecar = file_sha256(path), sidecar_digest(path)
            _require(sidecar is None or sidecar == digest, f"Archive checksum mismatch: {rel}")
            for prefix, members in sorted(groups.items()):
                label = f"{rel}::{prefix or '.'}"
                try:
                    history = read_zip_history(archive, members, window, label, allow_missing)
                except CalibrationError as error:
                    skipped.append(dict(label=label, reason=str(error)))
                    continue
                found.append((label, history, dict(kind="zip", archive=rel, member_prefix=prefix,
                                                   archive_sha256=digest, sidecar_sha256=sidecar)))
    for folder in sorted(d for d in root.rglob("*") if d.is_dir() and (d / "round-000.npz").is_file()):
        label = folder.relative_to(root).as_posix() or "."
        try:
            history = read_history(folder, window, allow_missing, where=label)
        except CalibrationError as error:
            skipped.append(dict(label=label, reason=str(error)))
            continue
        found.append((label, history, dict(kind="folder", archive=None, member_prefix=None,
                                           archive_sha256=None, sidecar_sha256=None)))
    _require(found, "No usable clean histories found" +
             (f" ({len(skipped)} skipped, see the reasons)" if skipped else ""))
    labels = [label for label, _, _ in found]
    _require(len(set(labels)) == len(labels), "Duplicate history labels")
    output.mkdir(parents=True)
    entries = []
    for index, (label, history, source) in enumerate(found, 1):
        rounds = [r.tolist() for r in history["rounds"]]
        name = f"h{index:04d}.json"
        payload = _payload_sha256(rounds)
        (output / name).write_text(json.dumps(dict(
            format=EXTRACT_FORMAT, label=label, rounds=rounds, missing_rounds=history["missing"],
            records_sha256=history["records_sha256"], payload_sha256=payload), sort_keys=True) + "\n",
            encoding="utf-8")
        entries.append(dict(file=name, label=label, source=source, rounds_used=len(rounds),
                            missing_rounds=history["missing"], records_sha256=history["records_sha256"],
                            payload_sha256=payload))
    manifest = dict(format=EXTRACT_FORMAT, host=host or platform.node(), revision=revision,
                    window=list(window), source_name=root.name, histories=entries, skipped=skipped)
    (output / "extract-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                                  encoding="utf-8")
    names = ["extract-manifest.json"] + [e["file"] for e in entries]
    (output / "SHA256SUMS.txt").write_text(
        "".join(f"{hashlib.sha256((output / n).read_bytes()).hexdigest()}  {n}\n" for n in names),
        encoding="utf-8")
    return manifest


# ---- combine: merge bundles from every machine ----------------------------------------------

def load_extract(folder):
    """Verify one bundle against its checksums and return (manifest, entries)."""
    folder = Path(folder)
    sums = folder / "SHA256SUMS.txt"
    _require(sums.is_file(), f"Missing SHA256SUMS.txt in {folder.name}")
    listed = set()
    for line in sums.read_text(encoding="utf-8").splitlines():
        digest, sep, name = line.partition("  ")
        _require(sep and len(digest) == 64 and name and "/" not in name and "\\" not in name,
                 f"Invalid checksum entry in {folder.name}")
        _require((folder / name).is_file() and file_sha256(folder / name) == digest,
                 f"Checksum mismatch: {folder.name}/{name}")
        listed.add(name)
    manifest = json.loads((folder / "extract-manifest.json").read_text(encoding="utf-8"))
    _require(manifest.get("format") == EXTRACT_FORMAT, f"Unknown bundle format in {folder.name}")
    _require(listed == {"extract-manifest.json"} | {h["file"] for h in manifest["histories"]},
             f"Bundle inventory mismatch in {folder.name}")
    entries = []
    for item in manifest["histories"]:
        data = json.loads((folder / item["file"]).read_text(encoding="utf-8"))
        _require(_payload_sha256(data["rounds"]) == data["payload_sha256"] == item["payload_sha256"],
                 f"Payload mismatch: {folder.name}/{item['file']}")
        rounds = [np.asarray(r, dtype=float) for r in data["rounds"]]
        _require(rounds and all(np.isfinite(r).all() and (r >= 0).all() for r in rounds),
                 f"Invalid values in {folder.name}/{item['file']}")
        entries.append(dict(host=manifest["host"], label=data["label"], source=item["source"],
                            history=dict(rounds=rounds, missing=data["missing_rounds"],
                                         records_sha256=data["records_sha256"])))
    return manifest, entries


def list_extracts(extract_dirs):
    lines = []
    for folder in extract_dirs:
        manifest, entries = load_extract(folder)
        lines += [f"{e['host']} | {e['label']} | rounds {len(e['history']['rounds'])}" for e in entries]
        lines += [f"{manifest['host']} | SKIPPED {s['label']} | {s['reason']}" for s in manifest["skipped"]]
    return lines


def combine(output, extract_dirs, dataset, include, multipliers=DEFAULT_MULTIPLIERS,
            expect_histories=None, revision=None):
    _require(not Path(output).exists(), f"Output directory already exists: {output}")
    _require(include, "An include pattern is required; there is no default selection")
    try:
        pattern = re.compile(include)
    except re.error as error:
        raise CalibrationError(f"Invalid include pattern: {error}")
    _require(extract_dirs, "No bundles supplied")
    manifests, entries = [], []
    for folder in extract_dirs:
        manifest, found = load_extract(folder)
        manifests.append(manifest)
        entries += found
    windows = {tuple(m["window"]) for m in manifests}
    _require(len(windows) == 1, f"Bundles use different windows: {sorted(windows)}")
    window = windows.pop()
    chosen = [e for e in entries if pattern.search(e["label"])]
    _require(chosen, f"Include pattern matched none of {len(entries)} histories")
    keys = [f"{e['host']}|{e['label']}" for e in chosen]
    _require(len(set(keys)) == len(keys), "Duplicate host and label among the selected histories")
    digests = [e["history"]["records_sha256"] for e in chosen]
    _require(len(set(digests)) == len(digests),
             "Two selected histories have identical records (the same run twice, e.g. a ZIP and its extracted copy)")
    _require(expect_histories is None or len(chosen) == expect_histories,
             f"Expected {expect_histories} histories, got {len(chosen)}")
    loaded = {key: e["history"] for key, e in zip(keys, chosen)}
    selection = dict(include=include,
                     bundles=[dict(host=m["host"], revision=m["revision"], window=m["window"],
                                   histories=len(m["histories"]), skipped=len(m["skipped"])) for m in manifests],
                     sources={key: e["source"] for key, e in zip(keys, chosen)})
    return _write_report(output, dataset, loaded, window, multipliers, revision, selection)


# ---- command line ---------------------------------------------------------------------------

def _pair(text):
    label, sep, folder = text.partition("=")
    if not sep or not label or not folder:
        raise argparse.ArgumentTypeError("use LABEL=FOLDER")
    return label, folder


def _show(result):
    print(json.dumps({k: result[k] for k in ("dataset", "references", "ratio_pooled_over_round_mean",
                                             "sigma_candidates")}, indent=2, sort_keys=True))


def _main_calibrate(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", help="new directory for the report; must not exist")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--window", required=True, nargs=2, type=int, metavar=("START", "STOP"),
                        help="inclusive clean rounds to use; there is no default")
    parser.add_argument("--history", required=True, action="append", type=_pair, metavar="LABEL=FOLDER")
    parser.add_argument("--multipliers", nargs="+", type=float, default=list(DEFAULT_MULTIPLIERS))
    parser.add_argument("--expect-histories", type=int)
    parser.add_argument("--revision", help="code revision to record in the report")
    parser.add_argument("--allow-missing", action="store_true",
                        help="skip rounds without per-client RMS and report them")
    args = parser.parse_args(argv)
    labels = [label for label, _ in args.history]
    if len(set(labels)) != len(labels):
        parser.error("history labels must be unique")
    try:
        result = run(args.output, args.dataset, dict(args.history), tuple(args.window), args.multipliers,
                     args.allow_missing, args.expect_histories, args.revision)
    except CalibrationError as error:
        print("FAILED:", error, file=sys.stderr)
        return 1
    _show(result)
    return 0


def _main_extract(argv):
    parser = argparse.ArgumentParser(prog="client_rms_reference.py extract",
                                     description="Write a checksummed bundle of clean per-client RMS.")
    parser.add_argument("output", help="new directory for the bundle; must not exist")
    parser.add_argument("--source", required=True, help="folder to search for clean runs (folders and ZIPs)")
    parser.add_argument("--window", required=True, nargs=2, type=int, metavar=("START", "STOP"))
    parser.add_argument("--revision", help="code revision to record in the bundle")
    parser.add_argument("--allow-missing", action="store_true")
    args = parser.parse_args(argv)
    try:
        manifest = extract(args.output, args.source, tuple(args.window), args.allow_missing, args.revision)
    except CalibrationError as error:
        print("FAILED:", error, file=sys.stderr)
        return 1
    print(f"host {manifest['host']}: {len(manifest['histories'])} histories extracted, "
          f"{len(manifest['skipped'])} skipped")
    for item in manifest["histories"]:
        print("  OK     ", item["label"], f"({item['rounds_used']} rounds)")
    for item in manifest["skipped"]:
        print("  SKIPPED", item["label"], "-", item["reason"])
    return 0


def _main_combine(argv):
    parser = argparse.ArgumentParser(prog="client_rms_reference.py combine",
                                     description="Merge extract bundles and write the calibration report.")
    parser.add_argument("output", nargs="?", help="new directory for the report; must not exist")
    parser.add_argument("--extracts", required=True, nargs="+", help="bundle folders from the machines")
    parser.add_argument("--dataset")
    parser.add_argument("--include", help="regular expression a history label must match; no default")
    parser.add_argument("--multipliers", nargs="+", type=float, default=list(DEFAULT_MULTIPLIERS))
    parser.add_argument("--expect-histories", type=int)
    parser.add_argument("--revision", help="code revision to record in the report")
    parser.add_argument("--list", action="store_true", help="list available histories and exit")
    args = parser.parse_args(argv)
    try:
        if args.list:
            print("\n".join(list_extracts(args.extracts)))
            return 0
        if not (args.output and args.dataset and args.include):
            parser.error("output, --dataset and --include are required unless --list is used")
        result = combine(args.output, args.extracts, args.dataset, args.include, args.multipliers,
                         args.expect_histories, args.revision)
    except CalibrationError as error:
        print("FAILED:", error, file=sys.stderr)
        return 1
    _show(result)
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "extract":
        return _main_extract(argv[1:])
    if argv and argv[0] == "combine":
        return _main_combine(argv[1:])
    return _main_calibrate(argv)


if __name__ == "__main__":
    sys.exit(main())
