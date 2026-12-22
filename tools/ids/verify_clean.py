"""Read-only: do clean seed-42/211 runs from any PC reproduce the E60HI clean archive?

Usage:  python -B -E -s verify_clean.py E60HI.zip FOLDER_OR_RUN.zip [...]

Folders are searched recursively for IDS-ATK-*-clean*.zip. The host comes from each run's run.json.
All checkpoints in a run are compared: weights byte for byte, and macro-F1.
"""
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np

SKIP = {'record', 'cpu', 'gpu', 'checksum'}


def compare(archive, run):
    with ZipFile(run) as z:
        info = json.loads(z.read('run.json'))
        host, prefix = info['env']['host'], f"training/{info['key']}/"
        names = sorted(n for n in z.namelist() if n.startswith('round-') and n.endswith('.npz'))
        known = set(archive.namelist())
        shared = [n for n in names if prefix + n in known]
        same, worst, f1 = 0, 0.0, 0.0
        for n in shared:
            with np.load(io.BytesIO(z.read(n)), allow_pickle=False) as a, \
                    np.load(io.BytesIO(archive.read(prefix + n)), allow_pickle=False) as b:
                keys = sorted(set(a.files) - SKIP)
                if keys != sorted(set(b.files) - SKIP) or any(a[k].shape != b[k].shape for k in keys):
                    worst = float('inf')
                    continue
                same += all(a[k].tobytes() == b[k].tobytes() for k in keys)
                worst = max([worst] + [float(np.max(np.abs(a[k].astype(float) - b[k].astype(float))))
                                       for k in keys if a[k].size])
                ra, rb = json.loads(str(a['record'])), json.loads(str(b['record']))
                if 'macro_f1' in ra and 'macro_f1' in rb:
                    f1 = max(f1, abs(ra['macro_f1'] - rb['macro_f1']))
    verdict = 'NOT IN ARCHIVE' if not shared else 'IDENTICAL' if same == len(names) else 'DIFFERENT'
    return dict(host=host, key=info['key'], checkpoints=len(names), shared=len(shared), identical=same,
                max_weight_difference=worst, max_macro_f1_difference=f1, verdict=verdict)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    runs = []
    for p in map(Path, sys.argv[2:]):
        runs += [f for f in sorted(p.rglob('IDS-ATK-*-clean*.zip')) if not f.name.endswith('-results.zip')] if p.is_dir() else [p]
    with ZipFile(sys.argv[1]) as archive:
        for run in runs:
            r = compare(archive, run)
            print(f"{r['verdict']:<15} {r['host']:<16} {r['key']:<36} {r['identical']}/{r['checkpoints']} "
                  f"max dW {r['max_weight_difference']:.3g}  max dF1 {r['max_macro_f1_difference']:.3g}", flush=True)
