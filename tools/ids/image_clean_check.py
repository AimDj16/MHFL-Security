"""Read-only: are the clean image references for seeds 42 and 211 healthy enough to pair with attacks?

Usage:  python -B image_clean_check.py [ARCHIVE.zip]

Reads the frozen audit archive E60MNOP-20261221-103659-evcelmy3.zip, found in MHFL-results or the UWE OneDrive
when no path is given. Prints clean macro-F1 (%) per configuration and model size over rounds 65-96 and 161-192.
The flags describe the clean runs. They exclude nothing. Thresholds were fixed before the full table was read.
"""
import csv
import hashlib
import io
import sys
from pathlib import Path
from zipfile import ZipFile

NAME = 'E60MNOP-20261221-103659-evcelmy3.zip'
SHA = '4bf3bd3eb49be0ea35a9ed9f3b5537de26a583f6bff890aeab3e3cc40f763300'
SEEDS = '42', '211'
WINDOWS = ('65', '96'), ('161', '192')
SIZE = {'4': 'Small', '8': 'Medium', '16': 'Large'}
LOW, GAP = 30.0, 10.0
MIXED = 'HeteroFL', 'FedRolex', 'ClusterFedAvg', 'FedDF', 'DCFL-S4'
CELLS = {(d, mode, m, w) for d in ('cifar10', 'fashion-mnist') for w in SIZE
         for mode, methods in (('HOMO', ('FedAvg',)), ('HS', ('FedAvg',)), ('HM', MIXED), ('HSM', MIXED)) for m in methods}


def find():
    home = Path.home()
    for root in (home / 'MHFL-results', home / 'OneDrive - UWE Bristol' / 'PhD' / 'MHFL-Security',
                 home / 'OneDrive - UWE Bristol' / 'MHFL-Transfer'):
        for p in root.rglob(NAME) if root.is_dir() else ():
            return p
    raise SystemExit(f'{NAME} not found. Give its full path after the command.')


def load(path, sha=SHA):
    raw = Path(path).read_bytes()
    if sha and hashlib.sha256(raw).hexdigest() != sha:
        raise SystemExit('Checksum differs from the frozen audit archive')
    with ZipFile(io.BytesIO(raw)) as z:
        rows = list(csv.DictReader(io.StringIO(z.read('P_summary.csv').decode('utf-8'))))
    got = {}
    for r in rows:
        if r['scope'] == 'primary' and (r['start'], r['end']) in WINDOWS:
            k = (r['dataset'], r['mode'], r['method'], r['width']), r['seed'], r['start']
            if k in got:
                raise SystemExit('Repeated row ' + str(k))
            got[k] = 100 * float(r['macro_f1']), int(r['omitted_class_rounds'])
    want = {(c, s, a) for c in CELLS for s in SEEDS for a, _ in WINDOWS}
    if set(got) != want:
        raise SystemExit(f'Incomplete table: {len(want - set(got))} missing, {len(set(got) - want)} unexpected')
    return got


def report(got):
    out, flagged = [], 0
    for d in ('cifar10', 'fashion-mnist'):
        out += ['', d, f'{"":<27}{"rounds 65-96":^17}{"rounds 161-192":^17}', f'{"":<27}{"42":>8}{"211":>8} {"42":>8}{"211":>8}']
        order = {'HOMO': 0, 'HS': 1, 'HM': 2, 'HSM': 3}
        for c in sorted((c for c in CELLS if c[0] == d), key=lambda c: (order[c[1]], c[2], int(c[3]))):
            v = [[got[c, s, a] for s in SEEDS] for a, _ in WINDOWS]
            notes = []
            for name, pair in zip(('attack', 'final'), v):
                if min(x[0] for x in pair) < LOW:
                    notes.append(f'LOW {name}')
                if abs(pair[0][0] - pair[1][0]) > GAP:
                    notes.append(f'SEEDS DIFFER {name}')
                if any(x[1] for x in pair):
                    notes.append(f'MISSING CLASS {name}')
            flagged += bool(notes)
            nums = ' '.join(''.join(f'{x[0]:8.1f}' for x in pair) for pair in v)
            out.append(f'{c[1]:<5}{c[2]:<15}{SIZE[c[3]]:<7}{nums}  {", ".join(notes)}'.rstrip())
    return out + ['', f'{len(CELLS) - flagged} of {len(CELLS)} configurations by model size have no flag',
                  f'LOW: below {LOW:.0f}%. SEEDS DIFFER: gap above {GAP:.0f} pp. MISSING CLASS: a class never predicted in some round.']


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit(__doc__)
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else find()
    print('Reading', path.name)
    print('\n'.join(report(load(path))))
