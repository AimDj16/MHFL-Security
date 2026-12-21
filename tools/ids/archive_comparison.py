"""Read-only: summarise archive-comparison.json inside IDS clean-run archives.

Usage:  python -B -E -s archive_comparison.py ARCHIVE.zip [ARCHIVE.zip ...]
"""
import json
import sys
from pathlib import Path
from zipfile import ZipFile


def summarise(path):
    with ZipFile(path) as z:
        if 'archive-comparison.json' not in z.namelist():
            return dict(name=Path(path).name, status='no archive-comparison.json', rows=0, identical=0, not_identical=0, missing=0)
        rows = json.loads(z.read('archive-comparison.json'))
    same = sum(1 for r in rows if r.get('identical') is True)
    diff = sum(1 for r in rows if r.get('status') == 'compared' and r.get('identical') is not True)
    missing = sum(1 for r in rows if r.get('status') != 'compared')
    status = 'PASS' if rows and same == len(rows) else 'DIFFERENT'
    return dict(name=Path(path).name, status=status, rows=len(rows), identical=same, not_identical=diff, missing=missing,
                largest_weight_difference=max([r.get('max_abs_weight_difference') or 0.0 for r in rows] or [0.0]))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        r = summarise(p)
        print(f"{r['status']:<10} rows {r['rows']}, identical {r['identical']}, not identical {r['not_identical']}, "
              f"missing {r['missing']}  {r['name']}")
