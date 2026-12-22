"""Read-only: clean client update size per width tier in IDS clean archives.

Usage:  python -B -E -s tier_rms.py ARCHIVE.zip [ARCHIVE.zip ...] [--window A B]

For every trajectory found in each archive (checkpoints round-NNN.npz whose JSON 'record' holds
clients[*], or a history.json holding the same records), takes the per-client update RMS
(field 'rms', or 'update_l2' / 'l2' divided by 'dimension' when present), groups clients by 'width'
(or 'tier'), and for each tier reports the temporal median over the window of that tier's round mean
(the E6.0-R convention). Default window 1 128 (the registered IDS reference window).
If a record lacks the fields it says which keys it did find and stops for that trajectory.
Nothing is extracted or written.
"""
import io
import json
import re
import statistics
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np

CKPT = re.compile(r'^(?P<traj>.*)/round-(?P<n>\d+)\.npz$')


def client_value(c):
    if c.get('rms') is not None:
        return float(c['rms'])
    for key in ('update_l2', 'l2'):
        if c.get(key) is not None and c.get('dimension'):
            return float(c[key]) / float(c['dimension']) ** 0.5
    return None


def tier_of(c):
    for key in ('width', 'tier'):
        if c.get(key) is not None:
            return c[key]
    return None


def records(z):
    """Yield (trajectory, round, record) from checkpoints or history.json files."""
    names = z.namelist()
    seen = set()
    for name in sorted(names):
        m = CKPT.match(name)
        if m:
            with np.load(io.BytesIO(z.read(name)), allow_pickle=False) as a:
                if 'record' in a.files:
                    seen.add(m['traj'])
                    yield m['traj'], int(m['n']), json.loads(str(a['record']))
    for name in sorted(names):
        parts = name.split('/')
        if parts[-1] == 'history.json':
            traj = '/'.join(parts[:-1])
            if traj in seen:
                continue
            for r in json.loads(z.read(name)):
                if isinstance(r, dict) and 'round' in r:
                    yield traj, int(r['round']), r


def summarise(path, first=1, last=128):
    rows, notes = {}, {}
    with ZipFile(path) as z:
        per = {}
        for traj, n, rec in records(z):
            if not first <= n <= last:
                continue
            clients = rec.get('clients') or []
            if not clients:
                notes.setdefault(traj, 'round records have no clients list')
                continue
            by = {}
            for c in clients:
                v, t = client_value(c), tier_of(c)
                if v is None or t is None:
                    notes.setdefault(traj, 'client keys found: ' + ', '.join(sorted(clients[0])))
                    by = None
                    break
                by.setdefault(t, []).append(v)
            if by is None:
                continue
            for t, vals in by.items():
                per.setdefault(traj, {}).setdefault(t, []).append(sum(vals) / len(vals))
        for traj, tiers in per.items():
            rows[traj] = {str(t): statistics.median(v) for t, v in sorted(tiers.items())}
            rows[traj]['rounds'] = min(len(v) for v in tiers.values())
    return rows, notes


def report(path, first, last):
    rows, notes = summarise(path, first, last)
    print(f'== {Path(path).name}  window {first}-{last}')
    for traj, tiers in rows.items():
        values = {k: v for k, v in tiers.items() if k != 'rounds'}
        low, high = min(values.values()), max(values.values())
        text = '  '.join(f'{k}: {v:.6g}' for k, v in values.items())
        ratio = f'{high / low:.2f}' if low > 0 else 'n/a'
        print(f'  {traj}  rounds {tiers["rounds"]}  tiers {len(values)}  {text}  max/min {ratio}')
    for traj, note in notes.items():
        if traj not in rows:
            print(f'  {traj}  NOT READ: {note}')
    if not rows and not notes:
        print('  no checkpoint or history records found')


if __name__ == '__main__':
    args = sys.argv[1:]
    first, last = 1, 128
    if '--window' in args:
        i = args.index('--window')
        first, last = int(args[i + 1]), int(args[i + 2])
        del args[i:i + 3]
    if not args:
        raise SystemExit(__doc__)
    for a in args:
        report(a, first, last)
