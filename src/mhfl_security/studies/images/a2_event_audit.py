"""Read-only clean-evidence check for proposed IMG-192 A2 class events."""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[4]
CANDIDATES = ROOT / "configs/studies/images/IMG-A2-EVENT-CANDIDATES-v1.json"
REGISTRATION = ROOT / "configs/studies/images/IMG-A2-EVENT-v1.json"
WIDTHS = (4, 8, 16)
SEEDS = (42, 211)
WINDOWS = ((65, 96), (161, 192))


def inspect(archive: Path, candidates: Path = REGISTRATION) -> list[dict]:
    """Check the audit ZIP and return clean source/target measurements.

    This does not rank attack effects, choose a dose, or open test data.
    """
    plan = json.loads(candidates.read_text(encoding="utf-8"))
    if plan["status"] not in ("PENDING_CLEAN_AUDIT_NOT_RUNNABLE", "EVENT_FROZEN_DOSE_UNREGISTERED"):
        raise ValueError("Expected A2 event candidates or event-only registration")
    digest = sha256(archive.read_bytes()).hexdigest()
    sidecar = Path(str(archive) + ".sha256")
    if not sidecar.is_file() or sidecar.read_text(encoding="utf-8-sig").strip().lower() != digest:
        raise ValueError("Missing or mismatched clean audit sidecar")
    if plan["status"] == "EVENT_FROZEN_DOSE_UNREGISTERED" and plan["clean_audit"]["sha256"] != digest:
        raise ValueError("Wrong clean audit for frozen A2 event")
    with ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate clean audit ZIP entry")
        manifest = json.loads(z.read("SHA256.json"))
        if set(names) != set(manifest) | {"SHA256.json"}:
            raise ValueError("Incomplete clean audit ZIP manifest")
        for name, expected in manifest.items():
            if sha256(z.read(name)).hexdigest() != expected:
                raise ValueError("Clean audit entry checksum mismatch: " + name)
        def rows(name):
            return list(csv.DictReader(io.StringIO(z.read(name + ".csv").decode("utf-8-sig"))))
        confusion = rows("P_confusion")
        classes = rows("P_classes")
        sources = rows("sources")
        if not sources:
            raise ValueError("No verified clean audit sources")
    def index(data, class_field):
        result = {}
        for row in data:
            if row["mode"] != "HOMO" or row["method"] != "FedAvg" or row["scope"] != "primary":
                continue
            key = (row["dataset"], int(row["seed"]), int(row["width"]),
                   int(row["start"]), int(row["end"]), int(row[class_field]))
            if key in result:
                raise ValueError("Duplicate clean evidence row: " + str(key))
            result[key] = row
        return result
    cm, support = index(confusion, "true_class"), index(classes, "class_id")
    result = []
    for dataset, event in plan["events"].items():
        names = event["class_names"]
        canonical = json.dumps(names, ensure_ascii=False, separators=(",", ":")).encode()
        if (sha256(canonical).hexdigest() != event["class_names_sha256"] or
                names[event["source_id"]] != event["source_name"] or
                names[event["target_id"]] != event["target_name"]):
            raise ValueError("Candidate vocabulary mismatch")
        for seed in SEEDS:
            for width in WIDTHS:
                for start, end in WINDOWS:
                    key = (dataset, seed, width, start, end, event["source_id"])
                    if key not in cm or key not in support:
                        raise ValueError("Missing full clean HOMO source evidence: " + str(key))
                    n = float(support[key]["support"])
                    if n != event["expected_primary_development_source_support"]:
                        raise ValueError("Wrong clean source support: " + str(key))
                    rate = float(cm[key]["pred" + str(event["target_id"])])
                    recall = float(support[key]["recall"])
                    if not 0 <= rate <= 1 or not 0 <= recall <= 1:
                        raise ValueError("Invalid clean rate")
                    result.append(dict(dataset=dataset, source=event["source_name"],
                                       target=event["target_name"], seed=seed, width=width,
                                       start=start, end=end, support=int(n),
                                       clean_target_rate=rate, clean_source_recall=recall,
                                       audit_sha256=digest))
    if plan["status"] == "EVENT_FROZEN_DOSE_UNREGISTERED":
        for row in result:
            expected = next(x for x in plan["events"][row["dataset"]]["clean_homo_primary"]
                            if (x["seed"], x["width"], x["window"]) ==
                            (row["seed"], row["width"], [row["start"], row["end"]]))
            if (expected["source_support"] != row["support"] or
                    expected["source_recall"] != row["clean_source_recall"] or
                    expected["source_to_target_rate"] != row["clean_target_rate"]):
                raise ValueError("Frozen A2 clean evidence differs")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit_zip", type=Path, help="verified E60MNOP clean audit ZIP")
    args = parser.parse_args()
    print(json.dumps(inspect(args.audit_zip), indent=2))


if __name__ == "__main__":
    main()
