"""Question G2: how much damage remains after the attack stops, and does heterogeneity slow recovery?

  python ids_recovery.py [FOLDER or ids-clients.zip]      default: MHFL-IDS-ANALYSIS in the user folder

The attack stops after round 96. All clients then train honestly until round 256. Damage is always against the run's own clean model.
Registered (IDS-GRID-v1, secondary): impact = rounds 65-96, residual = rounds 225-256, recovery = impact minus residual.
Fixed before reading the results, exploratory:
  At the stop: rounds 89-96, the last eight attacked rounds.
  Contrasts of the residual between conditions, and the share of the impact that is left (ratio of the means).
  Time: rounds after 96 until damage stays below a limit in every 8-round block until round 256. Limits 5 (main), 2 and 10 points.
  FedRolex on ToN-IoT needs 128 rounds per rotation: residual over rounds 129-256 as a check.
  Outcome per run: collapsed, or 10 points and more, 5 to 10, or below 5 points left in rounds 225-256.
Collapsed runs have no recovery. They are counted and never averaged in.
Added on the owner's request after the first results: every size model on its own, because one failed size disappears in the mean of three.
Added after the first look: the fate of size models by their macro-F1 at the stop, and the residual of the two flips to Benign in macro-F1, because the files hold no false alarms per round.
"""
import statistics as st
import sys
from pathlib import Path

import ids_full as f
import ids_onset as o
import ids_rounds as r

STOP, RESIDUAL, WHOLE = range(89, 97), range(225, 257), range(129, 257)
AFTER = tuple(range(a, a + 8) for a in range(97, 257, 8))
LIMITS = (5, 2, 10)
LOST = (10, 20, 30, 40, 50, 60)
SIGN = ('sign_flip-30', 'sign_flip-20', 'sign_flip-10')
SERVER = ('FedDF', 'DCFL-S4')
CONFIGS = [('HOMO', 'FedAvg'), *(('HM', m) for m in (*r.MIXED, *SERVER)), ('HS', 'FedAvg'), *(('HSM', m) for m in (*r.MIXED, *SERVER))]


def phases(runs, d, cell, method, condition):
    """Impact, last eight attacked rounds, residual, recovery. A collapsed run is None everywhere."""
    impact, stop, left = (o.damages(runs, d, condition, method, cell, w) for w in (r.IMPACT, STOP, RESIDUAL))
    gone = [v is None for v in left]
    impact, stop = ([None if g else v for g, v in zip(gone, x)] for x in (impact, stop))
    return impact, stop, left, o.minus(impact, left)


def remaining(runs, d, cell, method, upper, lower, base='FedAvg'):
    """Residual of one condition minus another; the lower one is FedAvg at the same sizes unless base says otherwise."""
    return o.minus(o.damages(runs, d, upper, method, cell, RESIDUAL), o.damages(runs, d, lower, base, cell, RESIDUAL))


def rounds_needed(runs, d, seed, condition, method, cell, limit):
    """Rounds after 96 until damage stays below the limit. 0: never above it. None: not reached by round 256. 'coll.': collapsed."""
    x = [runs.damage(d, seed, condition, method, cell, w) for w in AFTER]
    if None in x:
        return 'coll.'
    above = [i for i, v in enumerate(x) if v >= limit]
    return 0 if not above else None if above[-1] == len(x) - 1 else 8 * (above[-1] + 1)


def outcomes(runs, cells, condition, methods, datasets=r.DATASETS):
    """Counts of single runs: (collapsed, 10 points and more left, 5 to 10, below 5)."""
    left = [v for cell in cells for d in datasets for m in methods for v in o.damages(runs, d, condition, m, cell, RESIDUAL)]
    kept = [v for v in left if v is not None]
    return len(left) - len(kept), sum(v >= 10 for v in kept), sum(5 <= v < 10 for v in kept), sum(v < 5 for v in kept)


def size_model(runs, d, seed, condition, method, cell, size):
    """(clean, attacked, lost) macro-F1 in rounds 225-256 and the attacked level in rounds 89-96. None: collapsed or not scored."""
    a, b = (runs.level(d, seed, condition, method, c, size, RESIDUAL, by_evasion=False) for c in ('clean', cell))
    return None if None in (a, b) else (a, b, a - b, runs.level(d, seed, condition, method, cell, size, STOP, by_evasion=False))


def size_models(runs, cells, conditions, methods=None, datasets=r.DATASETS):
    """Every size model: ((dataset, seed, condition, method, cell, size), values)."""
    return [((d, s, c, m, cell, z), size_model(runs, d, s, c, m, cell, z)) for cell in cells for d in datasets for c, m in CONFIGS
            if c in conditions and (methods is None or m in methods) for s in r.SEEDS for z in r.SIZES]


def lost(models, limit):
    return sum(x is not None and x[2] >= limit for _, x in models)


def residual_macro_f1(runs, d, condition, method, cell):
    out = []
    for s in r.SEEDS:
        a, b = ([runs.level(d, s, condition, method, c, z, RESIDUAL, by_evasion=False) for z in r.SIZES] for c in ('clean', cell))
        out.append(None if None in a + b else st.fmean(a) - st.fmean(b))
    return out


def left_share(impact, residual):
    a, b = ([v for v in x if v is not None] for x in (impact, residual))
    return 100 * st.fmean(b) / st.fmean(a) if a and st.fmean(a) >= 5 else None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    names = ('impact 65-96', 'at the stop 89-96', 'residual 225-256', 'recovery')
    for cell in f.CELLS:
        for d in r.DATASETS:
            for c, m in CONFIGS:
                x = phases(runs, d, cell, m, c)
                share = left_share(x[0], x[2])
                print(f'{cell} {d} {c} {m}: {x[2].count(None)} collapsed, ' + ('impact below 5' if share is None else f'{share:.0f} % of the impact left'))
                for n, v in zip(names, x):
                    print(f'  {n:18}', r.text(v), f.stays(v))
                if m == 'FedRolex' and d == 'ton-iot':
                    v = o.damages(runs, d, c, m, cell, WHOLE)
                    print('  rounds 129-256    ', r.text(v), f.stays(v))
    print('\nOutcome of single runs: collapsed, 10 points and more left, 5 to 10, below 5')
    for name, cells in (*((x, (x,)) for x in ('sign_flip-30', 'sign_flip-20', 'sign_flip-10')), ('all other attacks', [x for x in f.CELLS if not x.startswith('sign')])):
        for c in ('HOMO', 'HM', 'HS', 'HSM'):
            print(f'  {name:18}{c:5} all methods  ', outcomes(runs, cells, c, [m for k, m in CONFIGS if k == c]))
        for m in (*r.MIXED, *SERVER):
            print(f'  {name:18}HSM   {m:14}', outcomes(runs, cells, 'HSM', [m]))
    print('\nSize models that still lose at least this much macro-F1 in rounds 225-256; three size models per run')
    for name, cells in (('sign flip 20 and 30 %', SIGN[:2]), *((x, (x,)) for x in SIGN)):
        for c in ('HOMO', 'HM', 'HS', 'HSM'):
            x = size_models(runs, cells, (c,))
            gone = sum(v is None for _, v in x)
            print(f'  {name:22}{c:5} finished {len(x) - gone:4}, of collapsed runs {gone:3} | ' + ', '.join(f'>={k}: {lost(x, k)}' for k in LOST))
    print('\nThe size models that lose 50 points or more: clean, attacked, lost, attacked level at the stop')
    for key, x in size_models(runs, SIGN, ('HOMO', 'HM', 'HS', 'HSM')):
        if x and x[2] >= 50:
            print('  ', *key, ' '.join(f'{v:.1f}' for v in x))
    print('\nLost 50 points or more at the end, by macro-F1 at the stop, sign flip 10 to 30 %')
    for d in r.DATASETS:
        x = [v for _, v in size_models(runs, SIGN, ('HOMO', 'HM', 'HS', 'HSM'), datasets=(d,)) if v]
        for low, high in ((0, 5), (5, 10), (10, 20), (20, 101)):
            y = [v for v in x if low <= v[3] < high]
            print(f'  {d} {low}-{high}: {sum(v[2] >= 50 for v in y)} of {len(y)}')
    print('\nFlips to Benign, macro-F1 damage left in rounds 225-256')
    for cell in (x for x in f.CELLS if r.evasion(x)):
        for d in r.DATASETS:
            for c, m in CONFIGS:
                x = residual_macro_f1(runs, d, c, m, cell)
                print(f'  {cell} {d} {c} {m}', r.text(x), f.stays(x))
    print('\nResidual, differences between conditions')
    for name, methods, upper, lower, base in (('HS - HOM', ('FedAvg',), 'HS', 'HOMO', 'FedAvg'), ('HM - HOM', r.MIXED, 'HM', 'HOMO', 'FedAvg'),
                                              ('HSM - HS', r.MIXED, 'HSM', 'HS', 'FedAvg'), ('HSM, minus ClusterFedAvg', SERVER, 'HSM', 'HSM', 'ClusterFedAvg')):
        for cell in f.CELLS:
            for d in r.DATASETS:
                for m in methods:
                    x = remaining(runs, d, cell, m, upper, lower, base)
                    print(f'  {name}, {cell} {d} {m:14}', r.text(x), f.stays(x))
    for limit in LIMITS:
        print(f'\nRounds after the stop until damage stays below {limit} points, per seed ({" ".join(map(str, r.SEEDS))}); >160: not reached')
        for cell in f.CELLS:
            for d in r.DATASETS:
                print(f'  {cell} {d}: ' + '; '.join(f'{c} {m} ' + ' '.join(
                    '>160' if v is None else str(v) for v in (rounds_needed(runs, d, s, c, m, cell, limit) for s in r.SEEDS)) for c, m in CONFIGS))
    return 0


if __name__ == '__main__':
    sys.exit(main())
