"""Images, Block 4: the attacker share, 10, 20 and 30 % (C5), and the rule of the two scales.

  python image_share.py [img-results.zip] [ids-clients.zip] [table.csv]     default: MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS in the user folder

Definitions, written and pushed before this tool was run. Known before: every contrast HSM - HS at 10, 20 and 30 % in points and percent (Block 3),
the mean score of every arm (Block 2). Not known: steps, jumps, first shares, and any single size at 10 and 20 % per seed.

Rule of the two scales (owner, 26 December, exploratory, made after the results of Block 3 were seen): for every macro-F1 comparison "more" or "less"
   carries a claim only if it is clear in the same direction in points and in percent of the clean score (of each size, then averaged). The registered points
   always stay. Source-to-target rates have one scale only and are not touched by the rule. The FedRolex rule applies on top.
C5, same definitions as for IDS (ids_share.py): sign flip and random flip, FedAvg and the three methods without server training.
   Step      damage at 20 % minus 10 %, and at 30 % minus 20 %.   Jump   second step minus first step, zero is a straight line.
   First share with at least 5, 10 or 20 points of damage per seed; a collapsed run counts as reached. Seeds with at least 10, 15, 20, 25 points at each share.
   These limits are in points. No limit in percent was ever chosen, so none is used here: the percent values are shown as they are.
   Bottom: a model that has lost almost everything cannot show a second step. Therefore the score under attack stands beside every damage, and below 15 % it is
   marked. A negative jump there says nothing about the attack.
   Both datasets and all sizes and seeds: image-share.csv holds every single model.
Is the effect at 10 % on Fashion-MNIST carried by all seeds and sizes? HSM - HS, sign flip 10 %, for every seed and size (15 differences per method):
   how many are positive, per size the five seeds with the usual verdict, and the mean without each size in turn (as we do without each seed).
   "Carried by all" needs 15 of 15 positive and a clear result in every size. The same is shown for CIFAR-10.
Server training (FedDF, DC-FL) is Block 7.
"""
import csv
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import ids_full as f
import ids_rounds as r
import ids_score as s
import ids_share as h
import image_base as b
import image_clean as c
import image_core as k
import image_trust as t

ATTACKS = ('sign_flip', 'label_random')
LIMITS = (10, 15, 20, 25)
STEPS = (('10 to 20', (-1, 1, 0)), ('20 to 30', (0, -1, 1)), ('jump', (1, -2, 1)))
WORD = {'sign_flip': 'Sign flip', 'label_random': 'Random flip'}


# ---------------------------------------------------------------- the rule of the two scales

def holds(points, percent):
    """Clear in points, and clear in the same direction in percent of the clean score."""
    return r.verdict(points) in f.CLEAR and r.verdict(points) == r.verdict(percent)


def both_scales(runs, cells):
    """[(name, method, dataset, cell, points, percent)] of every macro-F1 contrast that is clear in points. All contrasts of ids_full, H2 included."""
    out = []
    for name, methods, make in f.CONTRASTS:
        for m in methods:
            for d in r.DATASETS:
                for cell in cells:
                    if not r.evasion(cell):
                        x = f.values(runs, d, cell, make(m))
                        if r.verdict(x) in f.CLEAR:
                            out.append((name, m, d, cell, x, k.damage(runs, d, cell, make(m), relative=True)))
    return out


# ---------------------------------------------------------------- C5

def scores(runs, d, condition, method, attack, sizes=r.SIZES):
    """{share: five values of macro-F1 under attack}; share 0 is the clean run."""
    return {p: [s.score(runs, d, q, condition, method, f'{attack}-{p}' if p else 'clean', 'sign_flip', sizes=sizes) for q in r.SEEDS] for p in (0, *h.SHARES)}


def reached(x, limit):
    """Seeds with at least this damage at each share. A collapsed run counts."""
    return {p: sum(v is None or v >= limit for v in x[p]) for p in h.SHARES}


def grid(runs, d, method, cell, relative=False):
    """{size: five differences HSM - HS}, one per seed."""
    return {z: k.damage(runs, d, cell, k.H1['HSM'][method], relative=relative, sizes=(z,)) for z in r.SIZES}


def without_size(runs, d, method, cell, relative=False):
    """{left out size: five differences HSM - HS, mean of the other two sizes}"""
    return {z: k.damage(runs, d, cell, k.H1['HSM'][method], relative=relative, sizes=tuple(q for q in r.SIZES if q != z)) for z in r.SIZES}


def carried(x):
    """(positive differences, all differences, sizes that are clearly MORE)"""
    every = [v for q in x.values() for v in q if v is not None]
    return sum(v > 0 for v in every), len(every), sum(r.verdict(q) == 'MORE' for q in x.values())


def models(runs):
    """One line per model: dataset, attack, share, condition, method, seed, size, clean, under attack, damage, percent. None: collapsed."""
    for d in r.DATASETS:
        for attack in ATTACKS:
            for p in h.SHARES:
                for condition, method in h.ARMS:
                    for q in r.SEEDS:
                        for z in r.SIZES:
                            u, v = (runs.level(d, q, condition, method, cell, z, by_evasion=False) for cell in ('clean', f'{attack}-{p}'))
                            yield [d, attack, p, 'HOM' if condition == 'HOMO' else condition, method, q, z, round(u, 3)] + ([None] * 3 if v is None else [round(v, 3), round(u - v, 3), round(100 * (u - v) / u, 3)])


def mean(x):
    got = [v for v in x if v is not None]
    return st.fmean(got) if got else None


def show(v):
    return '    -' if v is None else f'{v:5.1f}'


# ---------------------------------------------------------------- Markdown

def low(v):
    return f'**{v:.1f}**' if v < t.FLOOR else f'{v:.1f}'


def page(runs):
    """Tables for docs/results/IMAGES.md: {name: lines}"""
    out, name = {}, lambda a: c.label(*a)
    for attack in ATTACKS:
        lines = ['| Dataset | Condition, method | ' + ' | '.join(f'{p} %' for p in h.SHARES) + ' |', '|---|---|' + '---|' * 3]
        steps = ['| Dataset | Condition, method | Scale | 10 to 20 % | 20 to 30 % | Jump |', '|---|---|---|---|---|---|']
        sizes = ['| Dataset | Condition, method | ' + ' | '.join(f'{z.title()}: {p} %' for z in r.SIZES for p in h.SHARES) + ' |', '|---|---|' + '---:|' * 9]
        for d in r.DATASETS:
            for a in h.ARMS:
                x, y, z = h.by_share(runs, d, *a, attack), h.by_share(runs, d, *a, attack, relative=True), scores(runs, d, *a, attack)
                row = f'| {b.NAMES[d]} | {name(a)} |'
                for p in h.SHARES:
                    gone = x[p].count(None)
                    row += f" {mean(x[p]):.1f} ({mean(y[p]):.0f} %), leaves {low(mean(z[p]))}{f', {gone} coll.' if gone else ''}<br>{' '.join('-' if v is None else f'{v:.1f}' for v in x[p])} |"
                lines.append(row)
                for scale, v in (('points', x), ('%', y)):
                    parts = [h.mix(w, v) for _, w in STEPS]
                    steps.append(f'| {b.NAMES[d]} | {name(a)} | {scale} | ' + ' | '.join(k.cellof(q) for q in parts) + ' |')
                row = f'| {b.NAMES[d]} | {name(a)} |'
                for size in r.SIZES:
                    x, y, z = h.by_share(runs, d, *a, attack, sizes=(size,)), h.by_share(runs, d, *a, attack, sizes=(size,), relative=True), scores(runs, d, *a, attack, (size,))
                    row += ''.join(f' {mean(x[p]):.0f} ({mean(y[p]):.0f} %), {low(mean(z[p]))} |' for p in h.SHARES)
                sizes.append(row)
        out[f'share {attack}'], out[f'steps {attack}'], out[f'sizes {attack}'] = lines, steps, sizes
        lines = ['| Dataset | Method | Share | Points (main) | Seeds 42, 211, 307, 509, 701 | % of the clean score | Under attack: HSM and HS | Claim |', '|---|---|---|---|---|---|---:|---|']
        for d in r.DATASETS:
            for m in r.MIXED:
                for p in (30, 20, 10):
                    cell, terms = f'{attack}-{p}', k.H1['HSM'][m]
                    x, y = k.damage(runs, d, cell, terms), k.damage(runs, d, cell, terms, relative=True)
                    whole = k.damage(runs, d, cell, terms, window=c.WHOLE) if m == 'FedRolex' else None
                    first = k.cellof(x, whole)
                    if None in x:
                        first = 'smallest {}; largest {}'.format(*(k.cellof(k.damage(runs, d, cell, terms, fill=q)) for q in ('low', 'high')))
                        second = 'smallest {}; largest {}'.format(*(k.cellof(k.damage(runs, d, cell, terms, relative=True, fill=q)) for q in ('low', 'high')))
                    claim = '-' if None in x or r.verdict(x) not in f.CLEAR else 'yes' if holds(x, y) and (whole is None or c.carries(x, whole)) else 'no'
                    lines.append(f"| {b.NAMES[d]} | {m} | {p} % | {first} | {k.seeds(x)} | {second if None in x else k.cellof(y)} | {' and '.join(low(k.level(runs, d, *q, cell)) for q in terms)} | {claim} |")
        out[f'HSM - HS {attack}'] = lines
    lines = ['| Dataset | Method | Size | HSM minus HS, seeds 42, 211, 307, 509, 701 | Points | % of the clean score | Under attack, HSM | Under attack, HS |', '|---|---|---|---|---|---|---|---|']
    for d in reversed(r.DATASETS):
        for m in r.MIXED:
            x, y = grid(runs, d, m, 'sign_flip-10'), grid(runs, d, m, 'sign_flip-10', True)
            for z in r.SIZES:
                left = [scores(runs, d, *q, 'sign_flip', (z,))[10] for q in k.H1['HSM'][m]]
                lines.append(f"| {b.NAMES[d]} | {m} | {z.title()} | {k.seeds(x[z])} | {k.cellof(x[z])} | {k.cellof(y[z])} | " + ' | '.join(f"{low(mean(v))}: {' '.join(low(q) for q in v)}" for v in left) + ' |')
    out['ten percent'] = lines
    lines = ['| | ' + ' | '.join(f'{b.NAMES[d]}, {p} %' for d in r.DATASETS for p in h.SHARES) + ' |', '|---|' + '---:|' * 6]
    for a in h.ARMS:
        if a[0] in ('HS', 'HSM'):
            row = [reached(h.by_share(runs, d, *a, 'sign_flip'), q) for d in r.DATASETS for q in (20,)]
            lines.append(f'| {name(a)} | ' + ' | '.join(f'{q[p]} of 5' for q in row for p in h.SHARES) + ' |')
    out['twenty points'] = lines
    lines = ['| Sign flip 10 and 20 %, seeds of ten (both datasets) with at least | ' + ' | '.join(f'{p} %: {q} points' for p in (10, 20) for q in LIMITS) + ' |', '|---|' + '---:|' * 8]
    for a in h.ARMS:
        if a[0] in ('HS', 'HSM'):
            lines.append(f'| {name(a)} | ' + ' | '.join(str(sum(reached(h.by_share(runs, d, *a, 'sign_flip'), q)[p] for d in r.DATASETS)) for p in (10, 20) for q in LIMITS) + ' |')
    out['limits'] = lines
    return out


def failing(rows):
    """Markdown: every macro-F1 contrast that is clear in points and fails the rule of the two scales."""
    lines = ['| Comparison | Method | Dataset | Attack | Points (registered) | % of the clean score |', '|---|---|---|---|---|---|']
    names = {'H1 HM - HOM': 'HM minus HOM', 'H1 HSM - HS': 'HSM minus HS', 'H2 HM': 'HM, minus ClusterFedAvg', 'H2 HSM': 'HSM, minus ClusterFedAvg', 'combined': 'Both kinds minus their sum', 'HS - HOM': 'HS minus HOM'}
    return lines + [f"| {names[name]} | {m.replace('DCFL-S4', 'DC-FL')} | {b.NAMES[d]} | {t.named(cell)} | {k.cellof(x)} | {k.cellof(y)} |" for name, m, d, cell, x, y in rows if not holds(x, y)]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip'
    ids = Path(argv[1]) if len(argv) > 1 else Path.home() / 'MHFL-IDS-ANALYSIS/ids-clients.zip'
    with b.images(path) as runs:
        images = both_scales(runs, b.CELLS)
        passing = {id(q): holds(q[4], q[5]) for q in images}
        carry = [q for q in images if passing[id(q)] and (q[1] != 'FedRolex' or c.carries(q[4], f.values(runs, q[2], q[3], dict((n, mk) for n, _, mk in f.CONTRASTS)[q[0]]('FedRolex'), c.WHOLE)))]
    for where, rows in (('images', images), ('IDS', both_scales(r.Runs(ids), f.CELLS))):
        good = [q for q in rows if holds(q[4], q[5])]
        print(f'\nTwo scales, {where}: {len(rows)} macro-F1 contrasts are clear in points, {len(good)} of them also in percent and in the same direction')
        for name in dict.fromkeys(q[0] for q in rows):
            print(f'  {name:12} {sum(q[0] == name for q in good)} of {sum(q[0] == name for q in rows)} pass')
        print('  by direction', dict(Counter((r.verdict(q[4]), 'passes' if holds(q[4], q[5]) else 'fails') for q in rows)))
        for name, m, d, cell, x, y in rows:
            if not holds(x, y):
                print(f'  FAILS {name:12}{m:14}{d:14}{cell:18}', r.text(x), f.stays(x), '| percent', r.text(y))
    print(f'  images: {len(carry)} pass this rule and the FedRolex rule')

    with b.images(path) as runs:
        for attack in ATTACKS:
            for d in r.DATASETS:
                print(f'\nC5 {attack} {d}: points | percent of clean | macro-F1 under attack')
                for a in h.ARMS:
                    x, y, z = h.by_share(runs, d, *a, attack), h.by_share(runs, d, *a, attack, relative=True), scores(runs, d, *a, attack)
                    print(f'  {c.label(*a)}, clean {mean(z[0]):.1f}')
                    for p in h.SHARES:
                        print(f'    {p} %      {r.text(x[p])} | {r.text(y[p])} | {show(mean(z[p]))}: ' + ' '.join(map(show, z[p])) + (' BELOW 15' if mean(z[p]) < t.FLOOR else ''))
                    for name, w in STEPS:
                        print(f'    {name:9} {r.text(h.mix(w, x))} {f.stays(h.mix(w, x)) if None not in h.mix(w, x) else ""} | {r.text(h.mix(w, y))}')
                    print('    first share with 5 / 10 / 20 points: ' + ' | '.join(' '.join(h.first_share(x, q)) for q in (5, 10, 20)))
                    print('    seeds with at least ' + ', '.join(f'{q} points: {reached(x, q)}' for q in LIMITS))
        jumps = [h.mix((1, -2, 1), h.by_share(runs, d, *a, attack)) for attack in ATTACKS for d in r.DATASETS for a in h.ARMS]
        n, clear, luck, _ = r.luck(jumps)
        print(f'\nJumps in points: {clear} of {n} complete ones are clear. Luck gives {luck:.1f}')
        for d in reversed(r.DATASETS):
            print(f'\nSign flip 10 %, {d}, HSM - HS for every seed and size')
            for m in r.MIXED:
                for relative in (False, True):
                    x = grid(runs, d, m, 'sign_flip-10', relative)
                    print(f'  {m:14}{"percent" if relative else "points":8} positive {carried(x)[0]} of {carried(x)[1]}, sizes clearly more: {carried(x)[2]} of 3, smallest {min(v for q in x.values() for v in q):.1f}')
                    for z, v in x.items():
                        print(f'    {z:8}', r.text(v), f.stays(v))
                    for z, v in without_size(runs, d, m, 'sign_flip-10', relative).items():
                        print(f'    without {z:8}', r.text(v), f.stays(v))
        if len(argv) > 2:
            with open(argv[2], 'w', newline='', encoding='utf-8') as out:
                w = csv.writer(out)
                w.writerow(['dataset', 'attack', 'attackers_pct', 'condition', 'method', 'seed', 'size', 'clean_f1', 'attacked_f1', 'damage_points', 'damage_pct_of_clean'])
                w.writerows(models(runs))
    return 0


if __name__ == '__main__':
    sys.exit(main())
