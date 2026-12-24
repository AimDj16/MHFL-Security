"""Do sign-flip attackers own most of a class in the group that explodes? Reads who holds which rows, no scores.

  python collapse_cause.py [FOLDER]      default: E6-IDS/Grid-v1 in OneDrive

Within a group of clients the honest clients push the model towards a class and sign-flip attackers push it away, about in
proportion to the rows they hold. If attackers hold more than half of a class in the group, the push away wins.
For every seed this prints the class with the largest attacker share: among all 30 clients (one model for everybody, HS)
and inside each size group of ten clients (HSM). Classes with fewer than MINIMUM rows in the group are left out.
"""
import json
import sys
from pathlib import Path
from zipfile import ZipFile

SIZES = ('small', 'medium', 'large')
SEEDS = (42, 211, 307, 509, 701)
MINIMUM = 50
EXPLODED = {('ton-iot', 211, 'small'), ('ton-iot', 42, 'large'), ('ton-iot', 701, 'large')}   # from collapse_origin.py


def shares(counts, members, group, classes, minimum=MINIMUM):
    """[(attacker share in percent, class, rows in the group)], largest first."""
    out = []
    for k, name in enumerate(classes):
        rows = sum(counts[i][k] for i in group)
        if rows >= minimum:
            out.append((100 * sum(counts[i][k] for i in group if i in members) / rows, name, rows))
    return sorted(out, reverse=True)


def push(counts, members, group):
    """Largest net push of any class: (attacker rows - honest rows) / all rows of the group, in percent."""
    total = sum(sum(counts[i]) for i in group)
    return max(100 * sum(counts[i][k] * (1 if i in members else -1) for i in group) / total for k in range(len(counts[0])))


def load(grid, d, seed, percent):
    path = Path(grid) / f'{d}-{seed}' / f'IDS-ATK-{d}-{seed}-HSM-ClusterFedAvg-label_random-{percent}-results.zip'
    with ZipFile(path) as z:
        manifest, allocation = json.loads(z.read('manifest.json')), json.loads(z.read('allocation.json'))
    widths = manifest['widths']
    groups = {s: [i for i in range(30) if widths[i] == w] for s, w in zip(SIZES, sorted(set(widths)))}
    return allocation['counts'], set(manifest['attack']['members']), groups, manifest['classes']


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ranking = []
    grid = Path(argv[0]) if argv else Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS/Grid-v1'
    for d in ('ton-iot', '5g-nidd'):
        for percent in (30, 20):
            print(f'\n{d}, {percent}% attackers. Attacker share of a class: the three largest per group')
            for seed in SEEDS:
                counts, members, groups, classes = load(grid, d, seed, percent)
                for name, group in [('all 30', range(30)), *groups.items()]:
                    top = shares(counts, members, group, classes)
                    over = sum(s > 50 for s, _, _ in top)
                    ranking.append((push(counts, members, group), d, percent, seed, name))
                    mark = '  <-- EXPLODED' if (d, seed, name) in EXPLODED else ''
                    print(f'  {seed:<4}{name:8}' + ', '.join(f'{c} {s:.0f}% of {n}' for s, c, n in top[:3]) +
                          f'   | classes over 50%: {over}{mark}')
    print('\nLargest net push of a class (attacker rows minus honest rows, percent of the group)')
    for d in ('ton-iot', '5g-nidd'):
        for percent in (30, 20):
            print(f'  {d} {percent}%: ' + ', '.join(f"{seed} {name} {v:.1f}{'*' if (d, seed, name) in EXPLODED else ''}"
                  for v, dd, p, seed, name in sorted(ranking, reverse=True) if (dd, p) == (d, percent)))
    print('  * this group exploded first')
    return 0


if __name__ == '__main__':
    sys.exit(main())
