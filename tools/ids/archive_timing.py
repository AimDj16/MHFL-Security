"""Read-only: how long did each clean IDS trajectory take, as recorded in its archive?

Usage:  python -B -E -s archive_timing.py ARCHIVE.zip [--csv OUT.csv]

Reads training/<trajectory>/history.json from the archive and sums the recorded per-round
wall times. Nothing is extracted or written except the optional CSV.
"""
import csv
import json
import statistics
import sys
from pathlib import Path
from zipfile import ZipFile


def trajectories(z):
    for name in sorted(z.namelist()):
        parts = name.split('/')
        if len(parts) == 3 and parts[0] == 'training' and parts[2] == 'history.json':
            yield parts[1], name


def summarise(z):
    rows = []
    for key, name in trajectories(z):
        history = json.loads(z.read(name))
        times = [r['round_s'] for r in history if isinstance(r, dict) and r.get('round_s') is not None]
        rows.append(dict(trajectory=key, rounds=len(history) - 1, timed_rounds=len(times),
                         total_min=round(sum(times) / 60, 2) if times else None,
                         median_round_s=round(statistics.median(times), 3) if times else None))
    return rows


def main(argv):
    if not argv or argv[0].startswith('-'):
        raise SystemExit(__doc__)
    path = Path(argv[0])
    out = Path(argv[argv.index('--csv') + 1]) if '--csv' in argv else None
    with ZipFile(path) as z:
        rows = summarise(z)
    if not rows:
        raise SystemExit('No training/<trajectory>/history.json found in ' + path.name)
    for r in rows:
        print(f"{r['trajectory']:<40} rounds {r['rounds']:>4}  timed {r['timed_rounds']:>4}  "
              f"total {r['total_min']} min  median {r['median_round_s']} s")
    timed = [r['total_min'] for r in rows if r['total_min'] is not None]
    print(f'{len(rows)} trajectories, {len(timed)} with recorded round times, '
          f'sum {round(sum(timed), 1)} min')
    if out:
        with out.open('x', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


if __name__ == '__main__':
    main(sys.argv[1:])
