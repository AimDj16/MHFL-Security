"""Question B2: clean score, damage and the score that remains under attack, side by side. Exploratory.

  python ids_score.py [FOLDER or ids-clients.zip]      default: MHFL-IDS-ANALYSIS in the user folder

Score: macro-F1, or for the two flips to Benign the share of attack traffic that is still detected (100 - evasion).
Remaining = clean - damage. A weak model has less to lose, so damage is never shown without the remaining score.
Then: does a low clean score go with small damage? Rank correlation over the five mixed methods, one value per seed. The clean
score is taken from rounds 33-64 there, because damage in rounds 65-96 already contains the clean score of those rounds.
Last: a method that loses less than another, does it also end higher? Clean, damage and remaining score of the pairs in PAIRS.
"""
import collections
import statistics as st
import sys
from pathlib import Path

import ids_full as f
import ids_rounds as r

METHODS = (*r.MIXED, 'FedDF', 'DCFL-S4')
CONFIGS = [('HOMO', 'FedAvg'), *(('HM', m) for m in METHODS), ('HS', 'FedAvg'), *(('HSM', m) for m in METHODS)]
CELLS = ('sign_flip-30', 'sign_flip-20', 'label_random-30', 'label_toward_benign-30')
EARLY = range(33, 65)
PAIRS = [*((c, 'FedRolex', b) for c in ('HM', 'HSM') for b in ('HeteroFL', 'ClusterFedAvg')),
         *((c, a, 'ClusterFedAvg') for c in ('HM', 'HSM') for a in ('DCFL-S4', 'FedDF'))]


def score(runs, d, seed, condition, method, cell, by, window=r.IMPACT, sizes=r.SIZES, fill=None):
    """Mean of the sizes in percent. by: the attack whose measure is used."""
    ev = r.evasion(by)
    x = [runs.level(d, seed, condition, method, cell, z, window, fill, by_evasion=ev) for z in sizes]
    return None if None in x else st.fmean(100 - v if ev else v for v in x)


def three(runs, d, condition, method, cell, **how):
    """(clean, damage, remaining), five values each. A collapsed run gives None for damage and remaining."""
    clean, left = ([score(runs, d, s, condition, method, c, cell, **how) for s in r.SEEDS] for c in ('clean', cell))
    return clean, [None if b is None else a - b for a, b in zip(clean, left)], left


def difference(runs, d, condition, cell, a, b, **how):
    """Method a minus method b: (clean, damage, remaining), five values each."""
    return [[None if None in q else q[0] - q[1] for q in zip(x, y)]
            for x, y in zip(three(runs, d, condition, a, cell, **how), three(runs, d, condition, b, cell, **how))]


def average(x):
    got = [v for v in x if v is not None]
    return st.fmean(got) if got else None


def ranks(x):
    order = sorted(x)
    return [st.fmean(i for i, v in enumerate(order) if v == w) for w in x]


def relation(runs, d, condition, cell):
    """Per seed the rank correlation of the clean score with damage and with the remaining score, over the five methods."""
    out = []
    for i, s in enumerate(r.SEEDS):
        rows = [(score(runs, d, s, condition, m, 'clean', cell, EARLY), *(q[i] for q in three(runs, d, condition, m, cell)[1:])) for m in METHODS]
        if any(None in q for q in rows):
            out.append((None, None))
            continue
        clean, damage, left = (ranks(c) for c in zip(*rows))
        out.append((st.correlation(clean, damage), st.correlation(clean, left)))
    return [list(c) for c in zip(*out)]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    print('Clean macro-F1 per size and seed below 50 percent')
    for d in r.DATASETS:
        for c, m in CONFIGS:
            low = [(z, s, score(runs, d, s, c, m, 'clean', 'sign_flip', sizes=(z,))) for z in r.SIZES for s in r.SEEDS]
            if any(v < 50 for *_, v in low):
                print(f'  {d} {c} {m}: ' + ', '.join(f'{z} {s} {v:.1f}' for z, s, v in low if v < 50))
    for cell in CELLS:
        for d in r.DATASETS:
            print(f"\n{cell} {d}, {'detected attack traffic' if r.evasion(cell) else 'macro-F1'}: clean | damage | remaining | remaining per seed")
            for c, m in CONFIGS:
                clean, damage, left = three(runs, d, c, m, cell)
                lost = left.count(None)
                same = [None if b is None else q for q, b in zip(clean, left)]          # so that clean - damage = remaining
                print(f'  {c:5}{m:14}{average(same):6.1f} | {average(damage):5.1f} | {average(left):5.1f} | '
                      + ' '.join('    -' if v is None else f'{v:5.1f}' for v in left) + (f' | {lost} collapsed, means of the others' if lost else ''))
            for c in ('HM', 'HSM'):
                for label, x in zip(('damage', 'remaining'), relation(runs, d, c, cell)):
                    print(f'  {c} rank correlation of the clean score with {label:10}' + (r.text(x) if any(v is not None for v in x) else 'collapsed runs in every seed'))
    print('\nIs the smaller damage also a better score under attack? Every attack and share')
    for c, a, b in PAIRS:
        tally = collections.Counter()
        for cell in f.CELLS:
            for d in r.DATASETS:
                x = dict(zip(('clean', 'damage', 'remaining'), difference(runs, d, c, cell, a, b)))
                found = r.verdict(x['damage']), r.verdict(x['remaining'])
                tally[found] += 1
                print(f'{c} {a} minus {b}, {cell} {d}')
                for name, v in x.items():
                    print(f'  {name:10}', r.text(v), f.stays(v))
        print(f'COUNT {c} {a} minus {b} (damage, remaining): ' + ', '.join(f'{k}: {n}' for k, n in sorted(tally.items())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
