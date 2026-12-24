"""Question E3: what is the validation of DC-FL worth? Checks ids-dcfl.zip against the main files and adds the links. DC-FL is our own method.

  python ids_validation.py [FOLDER]      default: MHFL-IDS-ANALYSIS in the user folder
  needs ids-dcfl.zip (made by ids_dcfl.py), ids-clients.zip and ids-deep.zip

Registered (IDS-DCFL-V0-v1): damage without minus with validation at 30 %, main measure, rounds 65-96. Positive: validation helps.
Exploratory: macro-F1 under attack, false alarms, minus ClusterFedAvg, recall per class, teacher choice, sizes still lost at the end.
One ablation at 30 % on IDS. Choosing the teacher and accepting a model were switched off together, so neither can be judged alone.
"""
import csv
import io
import statistics as st
import sys
from pathlib import Path
from zipfile import ZipFile

import ids_full as f
import ids_onset as o
import ids_rounds as r
import ids_score as s

WITH, WITHOUT = 'DCFL-S4', 'DCFL-V0'
CELLS = ('label_random-30', 'sign_flip-30', 'label_toward_benign-30')
IMPACT, LATER = range(9, 13), range(29, 33)          # blocks of 8 rounds: 65-96 and 225-256
KEY = ('dataset', 'seed', 'condition', 'method', 'cell', 'size')


def rows(path, part):
    with ZipFile(path) as z:
        name = next(n for n in z.namelist() if part in n)
        return list(csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8')))


def key(x):
    return (x['dataset'], int(x['seed']), *(x[k] for k in KEY[2:]))


class Ablation:
    """Both versions of DC-FL from ids-dcfl.zip."""
    def __init__(self, path):
        self.curves = {key(x): x for x in rows(path, 'curves')}
        self.recall = {(*key(x), x['class']): float(x['recall']) for x in rows(path, 'classes')}
        self.decisions = rows(path, 'decisions')

    def level(self, d, seed, condition, method, cell, size, measure='f1', window=IMPACT):
        k = (d, seed, condition, method, cell, size)
        if k not in self.curves:
            return None
        if measure == 'alarms':
            return 100 - self.recall[(*k, 'Benign' if d == '5g-nidd' else 'normal')]
        return st.fmean(float(self.curves[k][f'{measure}_{b:02}']) for b in window)

    def damages(self, d, condition, method, cell, measure=None, window=IMPACT, sizes=r.SIZES):
        """Five seeds. Measure: f1, ev (missed attacks) or alarms; None: the registered main measure of the attack."""
        measure = measure or ('ev' if 'benign' in cell else 'f1')
        out = []
        for seed in r.SEEDS:
            x = [[self.level(d, seed, condition, method, c, z, measure, window) for c in ('clean', cell)] for z in sizes]
            out.append(None if any(None in p for p in x) else st.fmean((a - b) if measure == 'f1' else (b - a) for a, b in x))
        return out

    def scores(self, d, condition, method, cell):
        x = [[self.level(d, seed, condition, method, cell, z) for z in r.SIZES] for seed in r.SEEDS]
        return [None if None in v else st.fmean(v) for v in x]

    def lost(self, d, condition, method, cell, limit=50):
        """(size models that still lose at least LIMIT points of macro-F1 in rounds 225-256, finished size models)"""
        x = [v for z in r.SIZES for v in self.damages(d, condition, method, cell, 'f1', LATER, (z,)) if v is not None]
        return sum(v >= limit for v in x), len(x)


def difference(a, d, condition, cell, **how):
    return o.minus(a.damages(d, condition, WITHOUT, cell, **how), a.damages(d, condition, WITH, cell, **how))


def link(a, runs, d, condition, method, cell):
    """Minus ClusterFedAvg, as in H2."""
    return o.minus(a.damages(d, condition, method, cell), [runs.damage(d, seed, condition, 'ClusterFedAvg', cell) for seed in r.SEEDS])


def same(a, runs):
    """Largest difference between DC-FL with validation here and in ids-clients.zip."""
    out = []
    for d, seed, condition, method, cell, size in a.curves:
        if method == WITH:
            for m, by in (('f1', False), ('ev', True)):
                out.append(abs(a.level(d, seed, condition, method, cell, size, m) - runs.level(d, seed, condition, method, cell, size, by_evasion=by)))
    return max(out), len(out)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    a, runs = Ablation(path / 'ids-dcfl.zip'), r.Runs(path / 'ids-clients.zip')
    show = lambda name, x: print(f'  {name:44}', r.text(x), f.stays(x))
    print('DC-FL with validation, here against ids-clients.zip: largest difference %.4f in %d values' % same(a, runs))
    for c in ('HM', 'HSM'):
        for d in r.DATASETS:
            print(f'\n=== {c} {d}')
            show('clean macro-F1, without - with', o.minus(a.scores(d, c, WITHOUT, 'clean'), a.scores(d, c, WITH, 'clean')))
            for cell in CELLS:
                print(cell)
                show('REGISTERED damage without - with', difference(a, d, c, cell))
                for m in (WITHOUT, WITH):
                    show(f'  damage {m}', a.damages(d, c, m, cell))
                    show(f'  {m} - ClusterFedAvg', link(a, runs, d, c, m, cell))
                show('rounds 225-256, without - with', difference(a, d, c, cell, window=LATER))
                show('macro-F1 under attack, without - with', o.minus(a.scores(d, c, WITHOUT, cell), a.scores(d, c, WITH, cell)))
                show('missed attacks, without - with', difference(a, d, c, cell, measure='ev'))
                show('false alarms, without - with', difference(a, d, c, cell, measure='alarms'))
                print('  sizes that lose 50 points at the end: ' + ', '.join('%s %d of %d' % (m, *a.lost(d, c, m, cell)) for m in (WITHOUT, WITH)))
    deep = {(*key(x), x['class']): float(x['recall']) for x in rows(path / 'ids-deep.zip', 'classes')}
    print('\nRecall in %, 5G-NIDD, HM, random flip 30 %, Small / Medium / Large, mean and five seeds')
    for k in ('ICMPFlood', 'TCPConnectScan'):
        for m in ('ClusterFedAvg', WITHOUT, WITH, 'FedDF'):
            x = [[(a.recall if m == WITHOUT else deep)['5g-nidd', seed, 'HM', m, 'label_random-30', z, k] for seed in r.SEEDS] for z in r.SIZES]
            print(f'  {k:16}{m:14}', ' / '.join(f'{st.fmean(v):.1f} ({" ".join(f"{q:.0f}" for q in v)})' for v in x))
    print('\nRounds 65-96 in which DC-FL with validation chose each size as teacher, %: Small Medium Large (five seeds each)')
    for c in ('HM', 'HSM'):
        for d in r.DATASETS:
            for cell in ('clean', *CELLS):
                x = sorted((int(q['seed']), q) for q in a.decisions if (q['condition'], q['dataset'], q['cell']) == (c, d, cell))
                print(f'  {c:4}{d:8}{cell:24}', ' | '.join(' '.join(f"{100 * float(q[f'teacher_{z}_impact']):.0f}" for _, q in x) for z in r.SIZES))
    return 0


if __name__ == '__main__':
    sys.exit(main())
