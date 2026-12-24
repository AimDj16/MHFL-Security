"""Attacker share, combined effect and leave-one-seed-out, from the ids-values.csv written by ids_analysis.py.

Usage: python ids_robustness.py ids-values.csv [ids-clients.zip]
With ids-clients.zip the contrasts that miss collapsed runs are also shown low and high (IDS-COLLAPSE-v1).
A clear result has five seeds of one sign, so leaving one out never turns it round. It only shows whether the interval still
excludes zero. The end lists every clear result by strength, with the seeds it needs, and the unclear ones that one seed blocks.
A result is never called clear because a seed was left out.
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
CELLS = [f'{k}-{p}' for k in KINDS for p in (10, 20, 30)] + ['boosted_target-30', 'label_targeted-30', 'gaussian-30']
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


def needed(x):
    """Seeds without which a clear result is no longer clear."""
    return [s for i, s in enumerate(SEEDS) if not summary(x[:i] + x[i + 1:])[3]]


def blocking(x):
    """Seeds that alone keep a result from being clear."""
    return [s for i, s in enumerate(SEEDS) if summary(x[:i] + x[i + 1:])[3]]


def contrasts():
    """(name, terms). H1, data heterogeneity, combined effect and H2; the damage itself is not a contrast."""
    rows = [('HS - HOMO  FedAvg', [(1, 'HS', 'FedAvg'), (-1, 'HOMO', 'FedAvg')])]
    rows += [(f'HM - HOMO  {m}', [(1, 'HM', m), (-1, 'HOMO', 'FedAvg')]) for m in MIXED]
    rows += [(f'HSM - HS   {m}', [(1, 'HSM', m), (-1, 'HS', 'FedAvg')]) for m in MIXED]
    rows += [(f'together   {m}', [(1, 'HSM', m), (-1, 'HS', 'FedAvg'), (-1, 'HM', m), (1, 'HOMO', 'FedAvg')]) for m in MIXED]
    rows += [(f'{c} server  {m}', [(1, c, m), (-1, c, 'ClusterFedAvg')]) for c in ('HM', 'HSM') for m in ('FedDF', 'DCFL-S4')]
    return rows


def main(argv):
    v = read(argv[0])
    runs = None
    if len(argv) > 1:
        import ids_rounds
        runs = ids_rounds.Runs(argv[1])
    found = []
    for d in ('5g-nidd', 'ton-iot'):
        for cell in CELLS:
            print(f'\n{d} {cell}')
            for name, terms in contrasts():
                x = combine(v, d, cell, terms)
                print(f'  {name:26}', text(x) if x else 'no complete seed')
                if len(x) == 5:
                    found.append((f'{d} {cell} {name}', x))
                    continue
                for fill in ('low', 'high') if runs else ():
                    other = dict(low='high', high='low')[fill]     # smallest and largest difference, IDS-COLLAPSE-v1
                    y = [[runs.damage(d, s, c, m, cell, fill=fill if w > 0 else other) for w, c, m in terms] for s in SEEDS]
                    if not any(None in z for z in y):
                        y = [sum(w * q for (w, _, _), q in zip(terms, z)) for z in y]
                        print(f'  {name:26}', text(y), fill)
                        found.append((f'{d} {cell} {name} {fill}', y))
    clear = sorted(((5 - len(needed(x)), n, x) for n, x in found if summary(x)[3]), key=lambda q: -q[0])
    print(f'\nCLEAR: {len(clear)} of {len(found)} (low and high counted apart)')
    for kept, name, x in clear:
        print(f'  {kept}/5  {name:52}{summary(x)[0]:+7.2f}  needs {" ".join(map(str, needed(x))) or "no single seed"}')
    stuck = [(n, x) for n, x in found if not summary(x)[3] and blocking(x)]
    print(f'\nNOT CLEAR, but one seed alone stands in the way: {len(stuck)}. They stay unclear.')
    for name, x in stuck:
        print(f'  {name:57}{summary(x)[0]:+7.2f}  seed {" or ".join(map(str, blocking(x)))}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
