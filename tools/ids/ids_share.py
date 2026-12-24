"""Question C5: how does the damage grow from 10 to 20 to 30 percent attackers? 10 and 20 percent are registered secondary.

  python ids_share.py [FOLDER or ids-clients.zip]      default: MHFL-IDS-ANALYSIS in the user folder

Prints per configuration: damage at each share, both steps, and the jump (second step minus first step; zero = straight line).
Then the smallest share at which a seed loses at least 5, 10 or 20 pp, and HSM minus HS at every share.
The jump and the limits were chosen after the averages were seen: exploratory. fill='low'/'high' counts collapsed runs.
"""
import sys
from pathlib import Path

import ids_rounds as r

SHARES = (10, 20, 30)
MAIN = ('sign_flip', 'label_random', 'label_toward_benign')
ARMS = [('HOMO', 'FedAvg'), *(('HM', m) for m in r.MIXED), ('HS', 'FedAvg'), *(('HSM', m) for m in r.MIXED)]


def by_share(runs, d, condition, method, attack, **how):
    return {p: [runs.damage(d, s, condition, method, f'{attack}-{p}', **how) for s in r.SEEDS] for p in SHARES}


def mix(weights, x):
    """Weighted sum of the shares, seed by seed. None where a run that is needed (weight not zero) is missing."""
    use = [(w, x[p]) for w, p in zip(weights, SHARES) if w]
    return [None if any(v[i] is None for _, v in use) else sum(w * v[i] for w, v in use) for i in range(len(r.SEEDS))]


def first_share(x, limit):
    """Per seed the smallest share with at least this damage; '>30' if never. A collapsed run counts as reached."""
    return [next((str(p) for p in SHARES if x[p][i] is None or x[p][i] >= limit), '>30') for i in range(len(r.SEEDS))]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    jumps = []
    for attack in MAIN:
        for d in r.DATASETS:
            print(f'\n{attack} {d}: mean [95 % interval] in pp | seeds', *r.SEEDS)
            for condition, method in ARMS:
                x = by_share(runs, d, condition, method, attack)
                print(f'  {condition} {method}')
                for p in SHARES:
                    print(f'    {p} %      {r.text(x[p])}')
                for name, w in (('10 to 20', (-1, 1, 0)), ('20 to 30', (0, -1, 1)), ('jump', (1, -2, 1))):
                    print(f'    {name:9} {r.text(mix(w, x))}')
                jumps.append(mix((1, -2, 1), x))
                if attack != 'label_toward_benign':
                    print('    first share with 5 / 10 / 20 pp: ' + ' | '.join(' '.join(first_share(x, k)) for k in (5, 10, 20)))
            for m in r.MIXED:
                for p in SHARES:
                    for fill in (None, 'low', 'high'):
                        x = runs.contrast('HSM-HS', d, f'{attack}-{p}', (m,), fill=fill)
                        if fill is None or None in runs.contrast('HSM-HS', d, f'{attack}-{p}', (m,)) and None not in x:
                            print(f"  HSM - HS {m:14}{p} % {fill or '':5}{r.text(x)}")
    n, clear, mean, _ = r.luck(jumps)
    print(f'\nJumps: {clear} of {n} complete ones are clear. Luck gives {mean:.1f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
