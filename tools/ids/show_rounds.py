"""Read-only: show realised attack dose and selected rounds from IDS attacked-run archives.

Usage:  python -B -E -s show_rounds.py ARCHIVE.zip [ARCHIVE.zip ...]
"""
import csv
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

ROUNDS = (0, 48, 95, 96, 97, 127, 192, 256)


def describe(path):
    with ZipFile(path) as z:
        mark = json.loads(z.read('manifest.json'))
        rows = {int(r['round']): r for r in csv.DictReader(io.StringIO(z.read('rounds.csv').decode()))}
    attack = mark.get('attack')
    lines = [f'== {Path(path).name}']
    if attack is None:
        lines.append('no attack (control)')
    else:
        counts = {k: v['count'] for k, v in attack['affected_positions'].items()}
        lines.append(f"kind {attack['spec']['kind']}  clients {len(attack['members'])}  members {attack['members']}")
        lines.append(f"rows relabelled per attacked client: {counts}  total {sum(counts.values())}")
    columns = [c for c in next(iter(rows.values())) if c != 'round']
    lines.append('round  ' + '  '.join(f'{c:>18}' for c in columns))
    for r in ROUNDS:
        if r in rows:
            lines.append(f'{r:>5}  ' + '  '.join(f"{float(rows[r][c]):>18.6f}" for c in columns))
    return '\n'.join(lines)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        print(describe(p))
        print()
