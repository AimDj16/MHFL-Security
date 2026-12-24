"""Question D2: which attacks hide attack traffic, which raise false alarms, and does macro-F1 show it? Exploratory.

  python ids_hidden.py [FOLDER]                         default: MHFL-IDS-ANALYSIS in the user folder
  python ids_hidden.py ids-clients.zip ids-deep.zip

Rounds 65-96. Every value is the attacked run against its own clean model, sizes averaged first, then seeds:
  missed: rise in missed attacks (attack traffic called Benign or normal), alarms: rise in false alarms (normal traffic called an
  attack), damage: drop in macro-F1. Missed attacks and false alarms are always printed together.
  source: rise in the share of the attacked class (UDPFlood, ddos) that is called Benign or normal, for the two flips to Benign.
Fixed before reading the counts: a run is quiet if missed >= 10, damage < 5 and alarms < 5 points. Also with 5/5 and 20/5, 10/10.
No detector was tested. Quiet only means little change in macro-F1 and in false alarms.
Collapsed runs are left out and counted.
"""
import collections
import csv
import io
import statistics as st
import sys
import zipfile
from pathlib import Path

import ids_full as f
import ids_onset as o
import ids_recovery as q
import ids_rounds as r
import ids_score as s

CONFIGS = q.CONFIGS
NAMES = ('missed', 'alarms', 'damage')
LIMITS = ((10, 5), (5, 5), (20, 5), (10, 10))                  # missed at least, damage and alarms below
SOURCE = {'5g-nidd': 'UDPFlood', 'ton-iot': 'ddos'}


def rises(runs, table, d, condition, method, cell):
    a, b = (s.measures(runs, table, d, condition, method, c) for c in ('clean', cell))
    return {'missed': o.minus(a['attacks detected'], b['attacks detected']), 'alarms': o.minus(b['false alarms'], a['false alarms']),
            'damage': o.minus(a['macro-F1'], b['macro-F1'])}


def difference(runs, table, d, cell, upper, lower):
    """Rise in one (condition, method) minus the rise in another."""
    a, b = (rises(runs, table, d, *x, cell) for x in (upper, lower))
    return {n: o.minus(a[n], b[n]) for n in NAMES}


def quiet(x, limits=LIMITS[0]):
    """One entry per seed: True, False, or None for a collapsed run."""
    hide, small = limits
    return [None if None in v else v[0] >= hide and v[1] < small and v[2] < small for v in zip(*(x[n] for n in NAMES))]


def by_size(runs, table, d, condition, method, cell):
    """Per seed and size: (rise in missed attacks, rise in false alarms). None: collapsed."""
    out = []
    for seed in r.SEEDS:
        row = []
        for z in r.SIZES:
            a, b = (table.get((d, seed, condition, method, c, z)) for c in ('clean', cell))
            e, h = (runs.level(d, seed, condition, method, c, z, r.IMPACT, by_evasion=True) for c in ('clean', cell))
            row.append(None if None in (a, b, e, h) else (h - e, b - a))
        out.append(row)
    return out


def hidden_classes(path):
    """Percent of each attack class called Benign or normal, per run and size."""
    out = {}
    with zipfile.ZipFile(path) as z, z.open('ids-classes.csv') as h:
        for row in csv.DictReader(io.TextIOWrapper(h, encoding='utf-8')):
            method = 'FedAvg' if row['method'].startswith('FedAvg') else row['method']
            out[row['dataset'], int(row['seed']), row['condition'], method, row['cell'], row['size'], row['class']] = float(row['to_benign'])
    return out


def source(classes, d, condition, method, cell):
    out = []
    for seed in r.SEEDS:
        x = [[classes.get((d, seed, condition, method, c, z, SOURCE[d])) for z in r.SIZES] for c in (cell, 'clean')]
        out.append(None if None in x[0] + x[1] else st.fmean(x[0]) - st.fmean(x[1]))
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    deep = path / 'ids-deep.zip' if path.is_dir() else argv[1]
    table, classes = s.alarms(deep), hidden_classes(deep)
    for cell in f.CELLS:
        for d in r.DATASETS:
            for c, m in CONFIGS:
                x = rises(runs, table, d, c, m, cell)
                print(f'{cell} {d} {c} {m}')
                for n in NAMES:
                    print(f'  {n:8}', r.text(x[n]), f.stays(x[n]))
                if r.evasion(cell):
                    v = source(classes, d, c, m, cell)
                    print('  source  ', r.text(v), f.stays(v))
    print('\nPer size, small medium large in every seed: rise in missed attacks / rise in false alarms')
    for cell in f.CELLS:
        for d in r.DATASETS:
            for c, m in CONFIGS:
                x = by_size(runs, table, d, c, m, cell)
                flat = [v for row in x for v in row if v]
                print(f'  {cell} {d} {c} {m}: ' + ' | '.join('collapsed' if None in row else ' '.join(f'{a:.0f}/{b:.0f}' for a, b in row) for row in x)
                      + f' | false alarms +50 or more: {sum(b >= 50 for _, b in flat)} of {len(flat)}')
    print('\nDifferences between conditions')
    for name, pairs in (('HS - HOM', [(('HS', 'FedAvg'), ('HOMO', 'FedAvg'))]), ('HM - HOM', [(('HM', m), ('HOMO', 'FedAvg')) for m in r.MIXED]),
                        ('HSM - HS', [(('HSM', m), ('HS', 'FedAvg')) for m in r.MIXED])):
        for cell in f.CELLS:
            for d in r.DATASETS:
                for a, b in pairs:
                    x = difference(runs, table, d, cell, a, b)
                    print(f'{name}, {cell} {d} {a[1]}')
                    for n in NAMES:
                        print(f'  {n:8}', r.text(x[n]), f.stays(x[n]))
    for limits in LIMITS:
        print(f'\nQuiet runs: missed >= {limits[0]}, damage and false alarms < {limits[1]}. Quiet / finished runs')
        for cell in f.CELLS:
            for d in r.DATASETS:
                line = []
                for c in ('HOMO', 'HM', 'HS', 'HSM'):
                    v = [y for k, m in CONFIGS if k == c for y in quiet(rises(runs, table, d, c, m, cell), limits)]
                    line.append(f'{c} {sum(y is True for y in v)} / {len(v) - v.count(None)}')
                print(f'  {cell:24}{d:8} ' + ', '.join(line))
    return 0


if __name__ == '__main__':
    sys.exit(main())
