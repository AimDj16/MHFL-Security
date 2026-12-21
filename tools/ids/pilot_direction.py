"""Read-only: apply the IDS-TARGET-DIRECTION-PILOT-v1 rule to attacked-run archives.

Usage:  python -B -E -s pilot_direction.py FOLDER_OR_ARCHIVE [...]
Reads rounds.csv from archives named IDS-ATK-<dataset>-<seed>-<condition>-FedAvg-<cell>.zip.
"""
import csv
import io
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

RULE = Path(__file__).resolve().parents[2] / 'configs/studies/ids/IDS-TARGET-DIRECTION-PILOT-v1.json'
NAME = re.compile(r'IDS-ATK-(?P<dataset>5g-nidd|ton-iot)-(?P<seed>\d+)-(?P<condition>[A-Z]+)-FedAvg-(?P<cell>label_targeted-30|label_toward_benign-30)\.zip')
FIRST, LAST = 65, 96


def window_mean(rows, first=FIRST, last=LAST):
    values = [float(r['source_to_target']) for r in rows if first <= int(r['round']) <= last]
    if len(values) != last - first + 1:
        raise ValueError(f'rounds {first}-{last} incomplete: {len(values)} found')
    return sum(values) / len(values)


def collect(paths):
    files = []
    for p in map(Path, paths):
        files += sorted(p.glob('IDS-ATK-*.zip')) if p.is_dir() else [p]
    found = {}
    for f in files:
        m = NAME.fullmatch(f.name)
        if not m:
            continue
        with ZipFile(f) as z:
            rows = list(csv.DictReader(io.StringIO(z.read('rounds.csv').decode())))
        key = (m['dataset'], 'registered' if m['cell'] == 'label_targeted-30' else 'toward_benign',
               int(m['seed']), m['condition'])
        found[key] = window_mean(rows) * 100
    return found


def decide(found, rule):
    out = {}
    for dataset in rule['datasets']:
        verdict = {}
        for direction in rule['directions_compared']:
            cells = [(s, c) for s in rule['seeds'] for c in rule['conditions']]
            values = {f'{s}-{c}': found.get((dataset, direction, s, c)) for s, c in cells}
            missing = [k for k, v in values.items() if v is None]
            ok = None if missing else all(v >= rule['converts_threshold_pp'] for v in values.values())
            verdict[direction] = dict(window_mean_pp=values, missing=missing, converts=ok)
        reg, ben = verdict['registered']['converts'], verdict['toward_benign']['converts']
        if reg is None or ben is None:
            action = 'INCOMPLETE: not all eight runs are present'
        elif ben and not reg:
            action = rule['decision']['toward_benign_only_converts']
        elif reg:
            action = rule['decision']['registered_converts'] + (' toward_benign also converts.' if ben else '')
        else:
            action = rule['decision']['neither_converts']
        out[dataset] = dict(verdict, action=action)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    rule = json.loads(RULE.read_text())
    print(json.dumps(decide(collect(sys.argv[1:]), rule), indent=2))
