"""Question C6: which part comes from separating the clients by size, and which from sharing parts between the sizes? Exploratory.

  python ids_sharing.py [FOLDER or ids-clients.zip]      default: MHFL-IDS-ANALYSIS in the user folder

Separation = ClusterFedAvg minus FedAvg at the same sizes: ten clients per model instead of 30, nothing shared.
Sharing    = HeteroFL or FedRolex minus ClusterFedAvg: the same clients and sizes, but parts of the model are shared.
Separation + sharing = the registered H1 contrast of HeteroFL or FedRolex. The aggregation rules differ in more than sharing alone.
Fixed before reading the results: damage in rounds 65-96 as the mean of the sizes, of the best size, of the worst size and their spread.
The best and the worst size are chosen per run in rounds 65-96, so the worst is above the mean by construction, also without heterogeneity.
Also: macro-F1 under attack (FedRolex starts lower), damage left in rounds 225-256, every size on its own, and collapsed runs.
"""
import statistics as st
import sys
from pathlib import Path

import ids_full as f
import ids_onset as o
import ids_rounds as r

RESIDUAL = range(225, 257)
PAIRS = {'HM': 'HOMO', 'HSM': 'HS'}
SHARING = ('HeteroFL', 'FedRolex')
METHODS = ('ClusterFedAvg', *SHARING, 'FedDF', 'DCFL-S4')
MEASURES = ('mean', 'best size', 'worst size', 'spread', 'macro-F1 under attack', 'left 225-256')


def sizes(runs, d, seed, condition, method, cell, window=r.IMPACT):
    x = [runs.damage(d, seed, condition, method, cell, window, sizes=(z,)) for z in r.SIZES]
    return None if None in x else x


def extremes(runs, d, seed, condition, method, cell):
    """(best size, worst size) of a run by its damage in rounds 65-96. None: collapsed."""
    x = sizes(runs, d, seed, condition, method, cell)
    return None if x is None else (r.SIZES[x.index(min(x))], r.SIZES[x.index(max(x))])


def value(runs, d, seed, condition, method, cell, measure):
    if measure == 'macro-F1 under attack':
        x = [runs.level(d, seed, condition, method, cell, z, r.IMPACT, by_evasion=False) for z in r.SIZES]
        return None if None in x else st.fmean(x)
    x = sizes(runs, d, seed, condition, method, cell, RESIDUAL if measure.startswith('left') else r.IMPACT)
    if x is None:
        return None
    return {'best size': min(x), 'worst size': max(x), 'spread': max(x) - min(x)}.get(measure, st.fmean(x))


def values(runs, d, condition, method, cell, measure):
    return [value(runs, d, s, condition, method, cell, measure) for s in r.SEEDS]


def separation(runs, d, condition, cell, measure):
    return o.minus(values(runs, d, condition, 'ClusterFedAvg', cell, measure), values(runs, d, PAIRS[condition], 'FedAvg', cell, measure))


def sharing(runs, d, condition, method, cell, measure):
    return o.minus(values(runs, d, condition, method, cell, measure), values(runs, d, condition, 'ClusterFedAvg', cell, measure))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    for c in PAIRS:
        for cell in f.CELLS:
            for d in r.DATASETS:
                print(f'{c} {cell} {d}')
                for m in MEASURES:
                    for name, x in (('separation', separation(runs, d, c, cell, m)), *((f'sharing {k}', sharing(runs, d, c, k, cell, m)) for k in SHARING)):
                        print(f'  {m:22}{name:18}', r.text(x), f.stays(x))
                for i, z in enumerate(r.SIZES):
                    for k in SHARING:
                        a, b = ([runs.damage(d, s, c, m, cell, sizes=(z,)) for s in r.SEEDS] for m in (k, 'ClusterFedAvg'))
                        x = o.minus(a, b)
                        print(f'  {z:22}sharing {k:10}', r.text(x), f.stays(x))
    print('\nCollapsed runs of five, ToN-IoT, HSM, sign flip 30 / 20 %')
    for m in r.MIXED:
        print(f'  {m:14}', ' / '.join(str(values(runs, 'ton-iot', 'HSM', m, f'sign_flip-{p}', 'mean').count(None)) for p in (30, 20)))
    print('\nSign flip 20 %, HSM: mean of the best size, worst size and spread over the finished runs, and spread minus ClusterFedAvg')
    for d in r.DATASETS:
        for c, m in (('HS', 'FedAvg'), *(('HSM', m) for m in METHODS)):
            x = [[v for v in values(runs, d, c, m, 'sign_flip-20', k) if v is not None] for k in ('best size', 'worst size', 'spread')]
            more = o.minus(values(runs, d, c, m, 'sign_flip-20', 'spread'), values(runs, d, 'HSM', 'ClusterFedAvg', 'sign_flip-20', 'spread'))
            print(f'  {d:8}{c:4}{m:14}', ' '.join(f'{st.fmean(v):6.1f}' for v in x), f'(n = {len(x[0])})', '' if m.endswith('FedAvg') else r.text(more) + ' ' + f.stays(more))
    print('\nRuns with at least 20 points between the best and the worst size: count of finished runs')
    for cell in f.CELLS:
        out = []
        for c, m in (('HOMO', 'FedAvg'), *(('HM', m) for m in r.MIXED), ('HS', 'FedAvg'), *(('HSM', m) for m in r.MIXED)):
            x = [v for d in r.DATASETS for v in values(runs, d, c, m, cell, 'spread') if v is not None]
            out.append(f'{c} {m} {sum(v >= 20 for v in x)}/{len(x)}')
        print(f'  {cell:24}', ', '.join(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
