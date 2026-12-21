"""Read-only: show what one clean checkpoint's JSON record contains, without printing arrays.

    python inspect_clean_record.py ARCHIVE.zip [--prefix RUN] [--round 1]

Prints the record's top-level keys and, for the first client entry, each key with the
type and a short value. Opens the ZIP read-only and writes nothing.
"""
import argparse
import io
import json
import re
import sys
import zipfile

import numpy as np

MEMBER = re.compile(r"^(?:(?P<prefix>.*)/)?round-(?P<n>\d{3,})\.npz$")


def short(value):
    text = json.dumps(value) if isinstance(value, (dict, list, int, float, str, bool, type(None))) else repr(value)
    return text if len(text) <= 80 else text[:77] + "..."


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("archive")
    parser.add_argument("--prefix", help="run folder inside the ZIP; default is every run")
    parser.add_argument("--round", type=int, default=1)
    args = parser.parse_args(argv)
    with zipfile.ZipFile(args.archive) as archive:
        runs = {}
        for name in archive.namelist():
            match = MEMBER.match(name)
            if match:
                runs.setdefault(match["prefix"] or "", {})[int(match["n"])] = name
        if not runs:
            print("No round-NNN.npz checkpoints in this archive.")
            return 1
        for prefix, members in sorted(runs.items()):
            if args.prefix is not None and prefix != args.prefix:
                continue
            print(f"\n== {prefix or '.'}  ({len(members)} checkpoints)")
            if args.round not in members:
                print(f"  no round {args.round}")
                continue
            with np.load(io.BytesIO(archive.read(members[args.round])), allow_pickle=False) as z:
                print("  npz arrays:", sorted(z.files))
                record = json.loads(str(z["record"])) if "record" in z.files else None
            if record is None:
                print("  no 'record' entry")
                continue
            print("  record keys:", sorted(record))
            clients = record.get("clients")
            print("  clients:", type(clients).__name__, "length", len(clients) if hasattr(clients, "__len__") else "-")
            if clients:
                first = clients[0]
                print("  first client keys:", sorted(first) if isinstance(first, dict) else type(first).__name__)
                if isinstance(first, dict):
                    for key in sorted(first):
                        print(f"    {key}: {short(first[key])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
