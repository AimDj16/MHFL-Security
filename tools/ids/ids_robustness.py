"""Attacker share, combined effect and leave-one-seed-out, from the ids-values.csv written by ids_analysis.py.

Usage: python ids_robustness.py ids-values.csv
"""
import csv
import math
import statistics as st
import sys

SEEDS = (42, 211, 307, 509, 701)
SIZES = ('small', 'medium', 'large')
SAME = dict(small='FedAvg-Small', medium='FedAvg-Medium', large='FedAvg')
MIXED = ('HeteroFL', 'FedRolex', 'ClusterFedAvg')
KINDS = ('sign_flip', 'label_random', 'label_toward_benign')
T = {5: 2.776, 4: 3.182}


def read(path):
    with open(path, newline='') as h:
        return {(r['dataset'], int(r['seed']), r['condition'], r['method'], r['cell'], r['size']): r for r in csv.DictReader(h)}


def damage(v, d, seed, condition, method, cell):
    """Attacked against clean, mean of the three sizes. None if a run is missing (collapsed)."""
    evasion = 'benign' in cell or 'boost' in cell
    column, sign = ('evasion_impact', 1) if evasion else ('macro_f1_impact', -1)
    out = []
    for size in SIZES:
        m = SAME[size] if method == 'FedAvg' else method
        a, b = v.get((d, seed, condition, m, cell, size)), v.get((d, seed, condition, m, 'clean', size))
        if a is None or b is None:
            return None
        out.append(sign * (float(a[column]) - float(b[column])))
    return st.mean(out)


def combine(v, d, cell, terms):
    """Sum of weight * damage per seed; seeds with a missing run are left out."""
    out = []
    for seed in SEEDS:
        x = [(w, damage(v, d, seed, c, m, cell)) for w, c, m in terms]
        if all(y is not None for _, y in x):
            out.append(sum(w * y for w, y in x))
    return out


def summary(x):
    mean, half = st.mean(x), T[len(x)] * st.stdev(x) / math.sqrt(len(x))
    same = all(i > 0 for i in x) or all(i < 0 for i in x)
    return mean, mean - half, mean + half, same and (mean - half) * (mean + half) > 0


def text(x):
    seeds = ', '.join(f'{i:.1f}' for i in x)
    if len(x) < 5:
        return f'{len(x)} seeds only: {seeds}'
    mean, low, high, clear = summary(x)
    kept = sum(summary(x[:i] + x[i + 1:])[3] for i in range(5))
    return f'{mean:+6.1f} [{low:6.1f}, {high:6.1f}] ' + (f'CLEAR, {kept}/5 without one seed' if clear else 'no clear direction') + f' | {seeds}'


def main(argv):
    v = read(argv[0])
    for d in ('5g-nidd', 'ton-iot'):
        for kind in KINDS:
            for percent in (10, 20, 30):
                cell = f'{kind}-{percent}'
                rows = [('HS - HOMO  FedAvg', [(1, 'HS', 'FedAvg'), (-1, 'HOMO', 'FedAvg')])]
                rows += [(f'HM - HOMO  {m}', [(1, 'HM', m), (-1, 'HOMO', 'FedAvg')]) for m in MIXED]
                rows += [(f'HSM - HS   {m}', [(1, 'HSM', m), (-1, 'HS', 'FedAvg')]) for m in MIXED]
                rows += [(f'together   {m}', [(1, 'HSM', m), (-1, 'HS', 'FedAvg'), (-1, 'HM', m), (1, 'HOMO', 'FedAvg')]) for m in MIXED]
                rows += [(f'HM server  {m}', [(1, 'HM', m), (-1, 'HM', 'ClusterFedAvg')]) for m in ('FedDF', 'DCFL-S4')]
                print(f'\n{d} {cell}')
                for name, terms in rows:
                    print(f'  {name:26}', text(combine(v, d, cell, terms)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
