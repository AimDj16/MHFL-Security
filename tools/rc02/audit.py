"""RC-02 inventory for a clean clone. All report files are created outside results and Git."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re
import sys
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

import rc02_dependencies as deps
import rc02_evidence as evidence
import rc02_repository as repo
from rc02_repository import require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_inputs(folder):
    sources = json.loads((folder / "sources.json").read_bytes())
    pins = json.loads((folder / "evidence_pins.json").read_bytes())
    require(sources["schema"] == "RC02-source-v1" and pins["schema"] == "RC02-pins-v1",
            "Unexpected audit schema")
    expected = {r["path"]: r["sha256"] for r in pins["records"]}
    require(len(expected) == len(pins["records"]) == 31 and
            len({s.casefold() for s in expected}) == len(expected) and
            all(re.fullmatch("[a-f0-9]{64}", d) for d in expected.values()), "Evidence pin coverage")
    return sources, pins, expected


def output_guard(root, results, output):
    for source in (root, results):
        a, b = source.resolve(), output.resolve()
        require(not (b.is_relative_to(a) or a.is_relative_to(b)), "Output must be separate from checkout and results")
    require(not output.exists() and not output.is_symlink(), "Output must be a new directory")


def publish(folder, reports):
    folder.mkdir(parents=True, exist_ok=False)
    payload = {name+".json": encoded(obj) for name, obj in reports.items()}
    payload["SHA256.json"] = encoded({n: sha(data) for n, data in payload.items()})
    archive = folder / "RC02.zip"
    with ZipFile(archive, "x", ZIP_DEFLATED) as z:
        for name, data in payload.items():
            with (folder / name).open("xb") as f:
                f.write(data)
            z.writestr(name, data)
    with ZipFile(archive) as z:
        require(z.namelist() == list(payload), "Unexpected archive inventory")
        for name, data in payload.items():
            require(z.read(name) == data == (folder / name).read_bytes(), "Readback failure: "+name)
    digest = sha(archive.read_bytes())
    with (folder / "RC02.zip.sha256").open("x", encoding="ascii") as f:
        print(digest, archive.name, file=f)
    return archive, digest


def run(root, results, out, full=False):
    output_guard(root, results, out)
    source, pins, expected = load_inputs(root/"tools"/"rc02")
    checkout = repo.check_checkout(root, source)
    print("Checked original Git blobs and modes:", len(checkout["baseline_files"]), flush=True)
    initial = evidence.audit(results, expected, False)
    try:
        history = repo.branches(root, source, checkout)
        print("Git history:", history["counts"], flush=True)
        decisions = repo.decision_audit(root, source, expected)
        imports = deps.audit(root, list(checkout["baseline_files"]))
        print("Policy records:", decisions["documents"], "| Python sources:", imports["parsed"],
              "/", imports["python_files"], flush=True)
        print("Local evidence:", "SHA-256 checks" if full else "metadata only", flush=True)
        local = evidence.audit(results, expected, full)
        # Verify that no pinned path appeared, disappeared or changed during the scan.
        end = evidence.audit(results, expected, False)
        def signature(r):
            return [(x["name"], x.get("bytes"), x.get("mtime_ns")) for x in r["records"]]
        require(signature(initial) == signature(local) == signature(end), "Pinned file metadata changed during review")
    finally:
        require(repo.check_checkout(root, source) == checkout, "Repository changed during review")
    # Local occurrence and remote completion are separate facts. Unpinned results
    # are never opened, even when an adjacent checksum sidecar exists.
    extras = {x["name"]: x["status"] for x in local["extras"]}
    local["kd_archives_without_independent_pins"] = {
        name: extras.get(name, "NOT_OBSERVED_IN_LOCAL_ROOT")
        for name in ("ImagesKD192-v1-PC03.zip", "ImagesKD192-v1-PC04.zip")
    }
    local["by_domain"] = {}
    for domain in ("IDS", "images"):
        names = {p["path"] for p in pins["records"] if p["domain"] == domain}
        matched = sum(r["name"] in names and r["status"] == "MATCH" for r in local["records"])
        local["by_domain"][domain] = dict(expected=len(names), matched=matched)
    groups = {"repository": history, "dependencies": imports, "decisions": decisions, "evidence": local}
    issues = {key: row["issues"] for key,row in groups.items() if row["issues"]}
    failed = local["status"] == "FAIL" or imports["parsed"] != imports["python_files"]
    summary = dict(schema="RC02-audit-v1", utc=datetime.now(timezone.utc).isoformat(),
                   host=platform.node(), python=sys.version.split()[0], revision=checkout["head"],
                   baseline=checkout["baseline"], baseline_files=len(checkout["baseline_files"]),
                   branches=history["counts"], absent_paths=len(history["absent_from_baseline"]),
                   changed_on_both_sides=history["both_changed"], decisions=decisions["status"],
                   source_integrity="MATCH", evidence_mode=local["mode"], historical_evidence=local["status"], evidence=local["counts"],
                   by_domain=local["by_domain"], unpinned_kd=local["kd_archives_without_independent_pins"],
                   verification="FAIL" if failed else "COMPLETED", migration="HOLD",
                   runtime_qualified=False, release_authorised=False, issues=issues)
    reports = dict(summary=summary, checkout=checkout, evidence_pins=pins, **groups)
    archive, digest = publish(out, reports)
    print("Historical evidence:", local["status"], local["counts"])
    print("Both sides changed:", history["both_changed"])
    print("RC-02", summary["verification"], "| Migration HOLD | No jobs released")
    print("Summary:", out/"summary.json")
    print("Report:", archive, "SHA256", digest, flush=True)
    return 2 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path.home()/"MHFL-results")
    parser.add_argument("--output", type=Path, default=Path.home()/"MHFL-audits"/(
        "RC02-"+datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-")+uuid4().hex[:10]))
    parser.add_argument("--full", action="store_true", help="Read and verify matching local archive pins")
    args = parser.parse_args()
    return run(ROOT, args.results.absolute(), args.output.absolute(), args.full)


if __name__ == "__main__":
    sys.exit(main())
