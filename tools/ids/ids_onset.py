"""Question G1: how fast does damage appear, by condition? Exploratory. No timing measure is registered for IDS.

  python ids_onset.py [FOLDER or ids-clients.zip]      default: MHFL-IDS-ANALYSIS in the user folder

Fixed before reading the results:
  Main measure: damage in rounds 1-32, 33-64 and 65-96 (the attack is active in rounds 1-96), and growth = last block minus first.
  Check: onset, the first 8-round block from which damage stays at or above a limit until round 96. Limits 10 (main), 5 and 20 points.
  Clean score in the same blocks: an early model has less to lose. Therefore also damage as a share of the clean score.
Added after the first look: change of the attacked model's own score from rounds 33-64 to 65-96. Does it still learn?
Damage as everywhere: macro-F1 drop, or rise in evasion for the two flips to Benign.
"""
import statistics as st
import sys
from pathlib import Path

import ids_full as f
import ids_rounds as r

THIRDS = (range(1, 33), range(33, 65), range(65, 97))
EIGHTHS = tuple(range(a, a + 8) for a in range(1, 97, 8))
LIMITS = (10, 5, 20)
CELLS = f.CELLS[:10]                                        # three main attacks at 30, 20, 10 % and the boosted flip
CONTRASTS = [('HS - HOM', ('FedAvg',), 'HS', 'HOMO'), ('HM - HOM', r.MIXED, 'HM', 'HOMO'), ('HSM - HS', r.MIXED, 'HSM', 'HS')]


def damages(runs, d, condition, method, cell, window, **how):
    return [runs.damage(d, s, condition, method, cell, window, **how) for s in r.SEEDS]


def minus(a, b):
    return [None if None in q else q[0] - q[1] for q in zip(a, b)]


def blocks(runs, d, cell, method, upper, lower=None, **how):
    """Damage in the three blocks and growth; of one condition, or upper minus lower (FedAvg at the same sizes)."""
    out = [damages(runs, d, upper, method, cell, w, **how) for w in THIRDS]
    if lower:
        out = [minus(x, damages(runs, d, lower, 'FedAvg', cell, w, **how)) for x, w in zip(out, THIRDS)]
    return [*out, minus(out[2], out[0])]


def clean(runs, d, condition, method, by):
    """Clean score in the three blocks, mean of sizes and seeds: macro-F1, or attacks detected."""
    ev = r.evasion(by)
    x = [[runs.level(d, s, condition, method, 'clean', z, w, by_evasion=ev) for z in r.SIZES for s in r.SEEDS] for w in THIRDS]
    return [st.fmean(100 - v if ev else v for v in q) for q in x]


def learning(runs, d, condition, method, cell):
    """Macro-F1 in rounds 65-96 minus rounds 33-64 of one cell, five values. Below zero: the model gets worse during training."""
    x = [[[runs.level(d, s, condition, method, cell, z, w, by_evasion=False) for z in r.SIZES] for w in THIRDS[1:]] for s in r.SEEDS]
    return [None if None in a + b else st.fmean(b) - st.fmean(a) for a, b in x]


def onset(runs, d, seed, condition, method, cell, limit):
    """First round of the first 8-round block from which damage stays at or above the limit. None: never. 'coll.': collapsed run."""
    x = [runs.damage(d, seed, condition, method, cell, w) for w in EIGHTHS]
    if None in x:
        return 'coll.'
    first = None
    for w, v in zip(EIGHTHS, x):
        first = (first or w[0]) if v >= limit else None
    return first


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    names = ('rounds 1-32', 'rounds 33-64', 'rounds 65-96', 'growth')
    configs = [('HOMO', 'FedAvg'), *(('HM', m) for m in r.MIXED), ('HS', 'FedAvg'), *(('HSM', m) for m in r.MIXED)]
    print('Clean macro-F1 in rounds 1-32, 33-64, 65-96')
    for d in r.DATASETS:
        for c, m in configs:
            print(f'  {d:8}{c:5}{m:14}' + ' '.join(f'{v:5.1f}' for v in clean(runs, d, c, m, 'sign_flip')))
    print('\nDamage of each configuration')
    for cell in CELLS:
        for d in r.DATASETS:
            for c, m in configs:
                print(f'{cell} {d} {c} {m}')
                for n, x in zip(names, blocks(runs, d, cell, m, c)):
                    print(f'  {n:14}', r.text(x), f.stays(x))
    print('\nMacro-F1 in rounds 65-96 minus rounds 33-64')
    for cell in ('clean', *CELLS):
        for d in r.DATASETS:
            for c, m in configs:
                x = learning(runs, d, c, m, cell)
                print(f'  {cell:24}{d:8}{c:5}{m:14}', r.text(x), f.stays(x))
    print('\nDifferences between conditions')
    for name, methods, upper, lower in CONTRASTS:
        for cell in CELLS:
            for d in r.DATASETS:
                for m in methods:
                    print(f'{name}, {cell} {d} {m}')
                    for n, x in zip(names, blocks(runs, d, cell, m, upper, lower)):
                        print(f'  {n:14}', r.text(x), f.stays(x))
                    print('  growth, share of the clean score', r.text(blocks(runs, d, cell, m, upper, lower, relative=True)[3]))
    for limit in LIMITS:
        print(f'\nOnset: first block from which damage stays at {limit} points or more, per seed ({" ".join(map(str, r.SEEDS))})')
        for cell in CELLS:
            for d in r.DATASETS:
                print(f'  {cell} {d}: ' + '; '.join(
                    f'{c} {m} ' + ' '.join(str(onset(runs, d, s, c, m, cell, limit) or '-') for s in r.SEEDS) for c, m in configs))
    return 0


if __name__ == '__main__':
    sys.exit(main())
