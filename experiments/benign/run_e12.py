"""Replay the observation pilot in a new directory and archive verified outputs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

from analyse import analyse

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--root", type=Path)
    src.add_argument("--synthetic", action="store_true")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--baseline", type=Path, default=Path("outputs/benign-observation"))
    parser.add_argument("--output", type=Path, default=Path("outputs/benign-e12"))
    args = parser.parse_args()
    base, out = args.baseline.resolve(), args.output.resolve()
    archive = Path(str(out)+".zip")
    if out.exists() or archive.exists() or base in out.parents:
        raise FileExistsError("Choose a fresh --output outside the baseline directory")
    meta = base/"allocation.json"
    report = json.loads(meta.read_text())
    keys = {f"{s}-{k}" for s in (42, 211) for k in ("iid", "skew")}
    if report.get("allocation_policy") != "observation" or set(report["allocations"]) != keys:
        raise ValueError("Expected the four observation-level plans")
    analyse(base)
    files = [meta] + [base/f"{key}-{method}.jsonl" for key in sorted(keys)
                      for method in ("FedAvg", "FedRolex")]

    def hashes():
        return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}

    before = hashes()
    source = ["--synthetic"] if args.synthetic else ["--root", str(args.root)]
    subprocess.run([sys.executable, str(HERE/"pilot.py"), str(out), *source, "--device", args.device,
                    "--allocation-policy", "observation", "--qualified", str(meta),
                    "--train", "--diagnostics"], check=True)
    subprocess.run([sys.executable, str(HERE/"e12.py"), str(base), str(out)], check=True)
    if hashes() != before:
        raise RuntimeError("Baseline changed during execution")
    with (out/"baseline-sha256.json").open("x") as stream:
        json.dump(before, stream, indent=2)
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as bundle:
        for item in out.rglob("*"):
            if item.is_file():
                bundle.write(item, item.relative_to(out))
    print("Verified E1.2 archive", archive)


if __name__ == "__main__":
    main()
