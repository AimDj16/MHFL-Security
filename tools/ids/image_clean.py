"""Images, Block 2: what does heterogeneity cost without attack (B1), and which clean models are weak or unstable (B2)?

  python image_clean.py [img-results.zip]              default: MHFL-IMAGE-ANALYSIS in the user folder

Definitions, written and pushed before this tool was run. Known before: the clean table of the registered summary (macro-F1 per arm and
size, rounds 65-96, and which sizes are weak), IMAGES.md and Block 1. All of B1 and B2 is exploratory, except the clean levels (registered).

B1 clean score. Macro-F1 of the clean run, rounds 65-96, mean of the sizes, then seeds. Per size: mean, lowest and highest seed.
   Cost of heterogeneity: clean HS - HOM, HM - HOM and HSM - HS per method, server training - ClusterFedAvg, and HSM - HS - HM + HOM
   (do the two costs add up). Negative = lower score. Clear = five seeds agree and the 95 % t interval excludes zero, as for damage.
   Also in rounds 161-192, because clean models may still learn in rounds 65-96.
   Per class: F1 from recall and precision (img-classes.csv, the 32 rounds taken together), mean of the sizes. "Never recognised": recall 0
   in the whole window. The IDS limit for a lost class (50 points, F4) needs an attacked run and is not used here.
   FedRolex position (registered check of IMAGE192_POLICY_v1.1): the clean models of rounds 96 and 192 at all 64 positions. Spread over the
   positions, and the best position against same-size FedAvg in the same round.
B2 weak: clean macro-F1 of a size below 30 % in rounds 65-96 in any seed (registered). Every contrast with a weak size is repeated without it.
   Unstable: the IDS rule was "half or more of the source class is called Benign" in the clean run. Images have no Benign class, so the same
   limit is used with the registered target class (truck, Coat). Range of the clean score over the five seeds is only described.
   Score table (ids_score.three): clean, damage, relative damage (registered beside it), score under attack, and in brackets the worst and the
   best size under attack, each taken per run. The targeted flip shows macro-F1 and the source-to-target rate.
   Weak start and small damage (ids_score.relation): rank correlation of the clean score in rounds 33-64 with the damage, five methods, one per seed.
   FedRolex against HeteroFL and ClusterFedAvg (ids_score.difference): where it loses clearly less, does it also end higher in macro-F1?
   Mixed sizes with non-IID data against HS: damage and macro-F1 under attack.
FedRolex rule (owner, 26 December, made after seeing A4): a FedRolex result carries a claim only if it is clear in the same direction in rounds
   65-96 and over a whole rotation, rounds 33-96. The registered number always stays. Both are printed.
Below 15 % macro-F1 under attack the score is always shown beside the damage (owner).
Server training against ClusterFedAvg under attack belongs to Block 7.

Added after the first run (exploratory; the relative damage itself is registered, IMAGE192_POLICY_v1.1 rule 7):
   split      macro-F1 under attack, HSM - HS = clean difference - difference in damage: how much of the gap was there without an attack?
   relative   the same contrasts with the damage in percent of the clean macro-F1 of each size
   place      the "used" FedRolex position must give the score of img-rounds.csv in that round
"""
import csv
import io
import statistics as st
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import ids_full as f
import ids_rounds as r
import ids_score as s
import image_base as b
import image_trust as t

WHOLE = range(33, 97)
SHOWN = (*b.MAIN, 'sign_flip-20', 'sign_flip-10')
FED = ('HOMO', 'FedAvg'), ('HS', 'FedAvg')
COST = [('HS - HOM', {('HS', 'FedAvg'): 1, ('HOMO', 'FedAvg'): -1}),
        *((f'HM {m} - HOM', {('HM', m): 1, ('HOMO', 'FedAvg'): -1}) for m in s.METHODS),
        *((f'HSM {m} - HS', {('HSM', m): 1, ('HS', 'FedAvg'): -1}) for m in s.METHODS),
        *((f'{c} {m} - ClusterFedAvg', {(c, m): 1, (c, 'ClusterFedAvg'): -1}) for c in ('HM', 'HSM') for m in ('FedDF', 'DCFL-S4')),
        *((f'both kinds, {m}', {('HSM', m): 1, ('HS', 'FedAvg'): -1, ('HM', m): -1, ('HOMO', 'FedAvg'): 1}) for m in s.METHODS)]


def clean(runs, d, c, m, sizes=r.SIZES, window=r.IMPACT):
    return [s.score(runs, d, q, c, m, 'clean', 'sign_flip', window, sizes) for q in r.SEEDS]


def cost(runs, d, terms, **how):
    """Difference of clean macro-F1, one value per seed. Negative = lower score."""
    x = [clean(runs, d, c, m, **how) for c, m in terms]
    return [sum(w * v for w, v in zip(terms.values(), q)) for q in zip(*x)]


def word(x):
    return {'MORE': 'HIGHER', 'LESS': 'LOWER'}.get(r.verdict(x), r.verdict(x))


def show(x):
    return r.text(x).replace('MORE', 'HIGHER').replace('LESS', 'LOWER') + ' ' + f.stays(x)


def by_class(tables, d, c, m, sizes=r.SIZES, cell='clean', window='impact'):
    """{class: five F1 values}, mean of the sizes."""
    out = {}
    for q in r.SEEDS:
        for z in sizes:
            for name, (recall, precision) in tables.classes[d, q, c, f'FedAvg-{z.title()}' if m == 'FedAvg' else m, cell, z, window].items():
                out.setdefault(name, {}).setdefault(q, []).append(2 * recall * precision / (recall + precision) if recall + precision else 0.)
    return {name: [st.fmean(v[q]) for q in r.SEEDS] for name, v in out.items()}


def never(tables):
    """Clean models that never recognise a class in rounds 65-96: [(run and size, class)]."""
    return [((d, q, c, m, z), name) for (d, q, c, m, cell, z, window), got in tables.classes.items() if cell == 'clean' and window == 'impact'
            for name, (recall, _) in got.items() if recall == 0]


def positions(path):
    """{(dataset, seed, condition, round, size): (macro-F1 at the 64 positions, macro-F1 at the position that was used)}"""
    rows, used = {}, {}
    with ZipFile(path) as z:
        for q in csv.DictReader(io.StringIO(z.read('img-positions.csv').decode('utf-8'), newline='')):
            key = q['dataset'], int(q['seed']), q['condition'], int(q['round']), q['size']
            rows.setdefault(key, []).append(float(q['macro_f1']))
            if q['used'] == 'True':
                used[key] = float(q['macro_f1'])
    return {k: (v, used.get(k)) for k, v in rows.items()}


def unstable(runs):
    """Clean models that call half or more of the source class the target class: [(dataset, seed, condition, method, size, percent)]."""
    return [(d, q, c, m, z, v) for d in r.DATASETS for c, m in s.CONFIGS for q in r.SEEDS for z in r.SIZES
            if (v := runs.level(d, q, c, m, 'clean', z, by_evasion=True)) >= 50]


def weak(runs):
    """{(dataset, condition, method, size): the five clean values} of every weak size."""
    out = {}
    for d in r.DATASETS:
        for c, m in s.CONFIGS:
            for z in r.SIZES:
                x = clean(runs, d, c, m, (z,))
                if min(x) < t.WEAK:
                    out[d, c, m, z] = x
    return out


def without_weak(tables):
    """[(section, dataset, cell, method, kept sizes, all sizes, without the weak ones)] of every contrast that has a weak size."""
    out = []
    for section, (methods, make) in t.ARMS.items():
        for m in methods:
            for d in b.DATASETS:
                lost = t.weak_sizes(tables, d, make(m))
                kept = tuple(z for z in r.SIZES if z not in lost)
                if lost:
                    out += [(section, d, cell, m, kept, t.own_contrast(tables, d, cell, make(m)), t.own_contrast(tables, d, cell, make(m), sizes=kept) if kept else None)
                            for cell in b.CELLS]
    return out


def spread(runs, d, c, m, cell):
    """(worst size, best size) in macro-F1 under attack, each per run, mean of the finished seeds."""
    x = [[runs.level(d, q, c, m, cell, z, by_evasion=False) for z in r.SIZES] for q in r.SEEDS]
    x = [q for q in x if None not in q]
    return (st.fmean(map(min, x)), st.fmean(map(max, x))) if x else (None, None)


def rolex(runs, d, c, other, cell):
    """FedRolex minus another method in both windows: {window: (damage in the measure of the attack, macro-F1 under attack)}."""
    out = {}
    for name, w in (('65-96', r.IMPACT), ('33-96', WHOLE)):
        damage = s.difference(runs, d, c, cell, 'FedRolex', other, window=w)[1]
        x, y = ([s.score(runs, d, q, c, m, cell, 'sign_flip', w) for q in r.SEEDS] for m in ('FedRolex', other))
        out[name] = damage, [None if None in q else q[0] - q[1] for q in zip(x, y)]
    return out


def carries(late, whole):
    """The FedRolex rule: clear in both windows, in the same direction."""
    return r.verdict(late) in f.CLEAR and r.verdict(late) == r.verdict(whole)


def rule(runs):
    """[(name, dataset, cell, rounds 65-96, rounds 33-96)] of every FedRolex contrast of the damage."""
    return [(name, d, cell, f.values(runs, d, cell, make('FedRolex')), f.values(runs, d, cell, make('FedRolex'), WHOLE))
            for name, methods, make in f.CONTRASTS if 'FedRolex' in methods for d in r.DATASETS for cell in f.CELLS]


def split(runs, d, m, cell):
    """HSM method minus HS FedAvg: (clean macro-F1, damage, macro-F1 under attack), five values each. Third = first - second."""
    return [[None if None in q else q[0] - q[1] for q in zip(x, y)] for x, y in
            zip(*(s_three(runs, d, c, k, cell) for c, k in (('HSM', m), ('HS', 'FedAvg'))))]


def s_three(runs, d, c, m, cell):
    """ids_score.three, always in macro-F1."""
    before, left = clean(runs, d, c, m), [s.score(runs, d, q, c, m, cell, 'sign_flip') for q in r.SEEDS]
    return before, [None if v is None else u - v for u, v in zip(before, left)], left


def placed(runs, place):
    """Largest difference between the used position and the score of that round in img-rounds.csv."""
    return max(abs(used - runs.v[d, q, c, 'FedRolex', 'clean', z][1][n]) for (d, q, c, n, z), (_, used) in place.items())


def mean(x):
    got = [v for v in x if v is not None]
    return f'{st.fmean(got):6.1f}' if got else '     -'


def label(c, m=None):
    return f"{'HOM' if c == 'HOMO' else c} {(m or '').replace('DCFL-S4', 'DC-FL')}".strip()


def bold(x, digits=1):
    """Mean, bold if clear."""
    v = f'{st.fmean(x):+.{digits}f}'
    return f'**{v}**' if r.verdict(x) in f.CLEAR else v


def full(x):
    _, low, high = r.interval(x)
    return f"{bold(x)} [{low:.1f}, {high:.1f}] | {' '.join(f'{v:+.1f}' for v in x)} | {t.grade(x) or 'no clear direction'}"


def page(runs, tables):
    """Markdown tables for docs/results/IMAGES.md: {name: lines}."""
    out = {}
    lines = ['| Condition, method | ' + ' | '.join(f'{b.NAMES[d]}: mean | Small | Medium | Large | 161-192' for d in r.DATASETS) + ' |', '|---|' + '---:|' * 10]
    for c, m in s.CONFIGS:
        row = f'| {label(c, m)}'
        for d in r.DATASETS:
            sizes = [clean(runs, d, c, m, (z,)) for z in r.SIZES]
            row += f' | {st.fmean(clean(runs, d, c, m)):.1f} | ' + ' | '.join(f"{st.fmean(v):.1f} ({min(v):.1f}){'*' if min(v) < t.WEAK else ''}" for v in sizes) + f' | {st.fmean(clean(runs, d, c, m, window=b.RESIDUAL)):.1f}'
        lines.append(row + ' |')
    out['clean'] = lines
    for d in r.DATASETS:
        lines = ['| Clean macro-F1 | Rounds 65-96, mean [95 %] | Seeds 42, 211, 307, 509, 701 | Strength | Rounds 161-192 |', '|---|---|---|---|---:|']
        lines += [f"| {name.replace('HOMO', 'HOM').replace('DCFL-S4', 'DC-FL').replace('both kinds, ', 'Both kinds minus their sum, ')} | {full(cost(runs, d, terms))} | {bold(cost(runs, d, terms, window=b.RESIDUAL))} |" for name, terms in COST]
        out[f'cost {d}'] = lines
        x = {a: by_class(tables, d, *a) for a in s.CONFIGS}
        lines = ['| Class | ' + ' | '.join(label(*a) for a in s.CONFIGS) + ' |', '|---|' + '---:|' * len(s.CONFIGS)]
        out[f'classes {d}'] = lines + [f'| {k} | ' + ' | '.join(f'{st.fmean(x[a][k]):.1f}' for a in s.CONFIGS) + ' |' for k in x[FED[0]]]
        lines = ['| Condition, method | ' + ' | '.join(t.named(cell) for cell in SHOWN) + ' |', '|---|' + '---:|' * len(SHOWN)]
        for c, m in s.CONFIGS:
            row = f'| {label(c, m)}'
            for cell in SHOWN:
                before, damage, left = s_three(runs, d, c, m, cell)
                gone, (low, high) = left.count(None), spread(runs, d, c, m, cell)
                same = [u for u, v in zip(before, left) if v is not None]
                damage, left = ([v for v in x if v is not None] for x in (damage, left))
                share = st.fmean(v for q in r.SEEDS if (v := t.own_damage(tables, d, q, c, m, cell, column='f1', share=True)) is not None)
                score = f'{st.fmean(left):.1f} ({low:.0f} to {high:.0f})'
                row += f" | {st.fmean(same):.1f} / {st.fmean(damage):.1f} ({share:.0f} %) / {f'**{score}**' if st.fmean(left) < t.FLOOR else score}" + (f', {gone} coll.' if gone else '')
            lines.append(row + ' |')
        out[f'scores {d}'] = lines
    lines = ['| Contrast | Dataset | Attack | All sizes | Without the weak sizes | Sizes left |', '|---|---|---|---:|---:|---|']
    for section, d, cell, m, kept, x, y in without_weak(tables):
        if None not in x and y and (r.verdict(x) in f.CLEAR or r.verdict(y) in f.CLEAR):
            grades = [f'{bold(v)} {t.grade(v)}'.strip() for v in (x, y)]
            lines.append(f"| {section.replace('Both kinds', 'Both kinds minus their sum')}, {m.replace('DCFL-S4', 'DC-FL')} | {b.NAMES[d]} | {t.named(cell)} | {grades[0]} | {grades[1]} | {', '.join(kept)} |")
    out['weak'] = lines
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip'
    tables, place = t.Tables(path), positions(path)
    with b.images(path) as runs:
        for d in r.DATASETS:
            print(f'\nB1 {d}: clean macro-F1, rounds 65-96 | per size: mean (lowest, highest seed) | rounds 161-192, mean of the sizes')
            for c, m in s.CONFIGS:
                x = clean(runs, d, c, m)
                sizes = [clean(runs, d, c, m, (z,)) for z in r.SIZES]
                print(f'  {c:5}{m:14}{mean(x)} ' + ' '.join(f'{v:5.1f}' for v in x) + ' | ' + ' | '.join(f'{st.fmean(v):5.1f} ({min(v):.1f}, {max(v):.1f})' for v in sizes)
                      + f' | {mean(clean(runs, d, c, m, window=b.RESIDUAL))} | range over seeds {max(x) - min(x):.1f}')
            print(f'\nB1 {d}: cost without attack. First line rounds 65-96, second 161-192; FedRolex also 33-96')
            for name, terms in COST:
                print(f'  {name:28}', show(cost(runs, d, terms)))
                print(f"  {'':28}", show(cost(runs, d, terms, window=b.RESIDUAL)))
                if 'FedRolex' in name:
                    print(f"  {'  rounds 33-96':28}", show(cost(runs, d, terms, window=WHOLE)))
            print(f'\nB1 {d}: cost per size, rounds 65-96')
            for name, terms in COST[:11]:
                for z in r.SIZES:
                    print(f'  {name:28}{z:8}', show(cost(runs, d, terms, sizes=(z,))))
            print(f'\nB1 {d}: F1 per class, mean of sizes and seeds')
            for c, m in s.CONFIGS:
                x = by_class(tables, d, c, m)
                low = Counter(min(x, key=lambda k: x[k][i]) for i in range(5))
                print(f'  {c:5}{m:14}' + ' '.join(f'{k[:8]} {st.fmean(v):.1f}' for k, v in x.items()) + ' | weakest per seed ' + ', '.join(f'{k} {n}' for k, n in low.most_common()))
            base = {a: by_class(tables, d, *a) for a in FED}
            for k in base[FED[0]]:
                print(f'  HS - HOM {k:14}', show([q - p for p, q in zip(base[FED[0]][k], base[FED[1]][k])]))
        gone = never(tables)
        print(f'\nB1 clean models that never recognise a class in rounds 65-96: {len({k for k, _ in gone})} models, {len(gone)} cases', dict(Counter((k[0], k[2], k[3], k[4]) for k, _ in gone)))
        print('   classes:', dict(Counter((k[0], name) for k, name in gone)))

        print('\nB1 FedRolex at all 64 positions, clean model: used position | mean of the positions | lowest to highest | best position minus FedAvg | positions above FedAvg')
        for d in r.DATASETS:
            for c in ('HM', 'HSM'):
                for n in (96, 192):
                    for z in r.SIZES:
                        got = [place.get((d, q, c, n, z)) for q in r.SEEDS]
                        if None in got:
                            print(f'  {d} {c} round {n} {z}: missing')
                            continue
                        other = [runs.v[d, q, 'HOMO' if c == 'HM' else 'HS', r.SAME[z], 'clean', z][1][n] for q in r.SEEDS]
                        print(f'  {d:14}{c:4} round {n:3} {z:7} positions {len(got[0][0])} | {mean([u for _, u in got])} | {mean([st.fmean(v) for v, _ in got])} | '
                              f'{mean([min(v) for v, _ in got])} to {mean([max(v) for v, _ in got])} |', r.text([max(v) - o for (v, _), o in zip(got, other)]), '|',
                              sum(p > o for (v, _), o in zip(got, other) for p in v), 'of', sum(len(v) for v, _ in got))

        print('\nB2 weak sizes, clean macro-F1 per seed, rounds 65-96; then the same size in rounds 161-192')
        for (d, c, m, z), x in weak(runs).items():
            print(f'  {d:14}{c:5}{m:14}{z:7} ' + ' '.join(f'{v:5.1f}' for v in x) + ' | ' + ' '.join(f'{v:5.1f}' for v in clean(runs, d, c, m, (z,), b.RESIDUAL)))
        print('B2 unstable, half or more of the source class called the target in the clean run:', unstable(runs) or 'none')
        top = sorted(((runs.level(d, q, c, m, 'clean', z, by_evasion=True), d, q, c, m, z) for d in r.DATASETS for c, m in s.CONFIGS for q in r.SEEDS for z in r.SIZES), reverse=True)[:6]
        print('   highest:', *(f'{v:.1f} {k}' for v, *k in top))
        print('\nB2 every contrast with a weak size, repeated without it')
        tally = Counter()
        for section, d, cell, m, kept, x, y in without_weak(tables):
            p, q = t.own_summary(x)[3], '-' if y is None else t.own_summary(y)[3]
            tally[section, d, m, p.split(',')[0], q.split(',')[0]] += 1
            print(f'  {section:11}{d:14}{cell:18}{m:14} only {"+".join(kept) or "none":13} {mean(x)} {p:20} -> {mean(y) if y else "     -"} {q}')
        for k, n in sorted(tally.items()):
            print('  COUNT', *k, n)

        for cell in SHOWN:
            for d in r.DATASETS:
                print(f'\nB2 {cell} {d}: macro-F1 clean | damage | damage in % of clean | under attack (worst size, best size) | seeds under attack' + (' | source-to-target clean, under attack, rise' if b.targeted(cell) else ''))
                for c, m in s.CONFIGS:
                    left = [s.score(runs, d, q, c, m, cell, 'sign_flip') for q in r.SEEDS]
                    same = [None if v is None else u for u, v in zip(clean(runs, d, c, m), left)]
                    share = [t.own_damage(tables, d, q, c, m, cell, column='f1', share=True) for q in r.SEEDS]
                    low, high = spread(runs, d, c, m, cell)
                    more = ''
                    if b.targeted(cell):
                        a, h = ([st.fmean(runs.level(d, q, c, m, k, z, by_evasion=True) for z in r.SIZES) for q in r.SEEDS] for k in ('clean', cell))
                        more = f' | {mean(a)} {mean(h)} {st.fmean(h) - st.fmean(a):6.1f}'
                    print(f'  {c:5}{m:14}{mean(same)} | {mean([None if v is None else u - v for u, v in zip(same, left)])} | {mean(share)} | {mean(left)} ({low:.1f}, {high:.1f})'
                          + ' | ' + ' '.join('    -' if v is None else f'{v:5.1f}' for v in left) + more + (f' | {left.count(None)} collapsed' if None in left else '')
                          + (' | BELOW 15' if float(mean(left)) < t.FLOOR else ''))
                for c in ('HM', 'HSM'):
                    for label, x in zip(('damage', 'remaining'), s.relation(runs, d, c, cell)):
                        print(f'  {c} rank correlation of the clean score with {label:10}' + (r.text(x) if any(v is not None for v in x) else 'collapsed runs in every seed'))

        print('\nB2 FedRolex against HeteroFL and ClusterFedAvg: damage and macro-F1 under attack, rounds 65-96 and 33-96')
        tally = Counter()
        for c in ('HM', 'HSM'):
            for other in ('HeteroFL', 'ClusterFedAvg'):
                for cell in f.CELLS:
                    for d in r.DATASETS:
                        x = rolex(runs, d, c, other, cell)
                        if None in x['65-96'][0]:
                            tally[c, other, 'collapsed'] += 1
                            continue
                        found = tuple(r.verdict(x['65-96'][i]) + (' holds' if carries(x['65-96'][i], x['33-96'][i]) else '') for i in (0, 1))
                        tally[c, other, *found] += 1
                        if r.verdict(x['65-96'][0]) == 'LESS' or r.verdict(x['65-96'][1]) == 'MORE':
                            for i, name in enumerate(('damage', 'macro-F1 under attack')):
                                print(f"  {c:4}{other:14}{cell:18}{d:14}{name:22}", r.text(x['65-96'][i]), '| 33-96', r.text(x['33-96'][i]), '| scores',
                                      *(f'{t.score(runs, d, c, m, cell):.1f}' for m in ('FedRolex', other)))
        for k, n in sorted(tally.items()):
            print('  COUNT', *k, n)

        print('\nB2 mixed sizes with non-IID data minus HS: macro-F1 under attack')
        for cell in ('sign_flip-30', 'sign_flip-20', 'sign_flip-10', 'label_random-30', 'label_targeted-30', 'gaussian-30'):
            for d in r.DATASETS:
                for m in s.METHODS:
                    x, y = ([s.score(runs, d, q, *a, cell, 'sign_flip') for q in r.SEEDS] for a in (('HSM', m), ('HS', 'FedAvg')))
                    v = [None if None in q else q[0] - q[1] for q in zip(x, y)]
                    print(f'  {cell:18}{d:14}{m:14}', show(v), '| scores', mean(x), mean(y))

        print('\nB2 split: macro-F1, HSM minus HS: clean | damage | under attack | share of the gap that was there without attack')
        for cell in ('sign_flip-20', 'sign_flip-10', 'sign_flip-30', 'label_random-30'):
            for d in r.DATASETS:
                for m in s.METHODS:
                    x = split(runs, d, m, cell)
                    if None in x[2]:
                        continue
                    print(f'  {cell:18}{d:14}{m:14}', *(f'{mean(v)} |' for v in x), f'{100 * st.fmean(x[0]) / st.fmean(x[2]):.0f} %')
        print('\nB2 relative damage, difference in percent of the clean macro-F1')
        for cell in ('sign_flip-30', 'sign_flip-20', 'sign_flip-10'):
            for d in b.DATASETS:
                rows = [('HS - HOM', t.ARMS['Non-IID'][1](''))] + [(f'HSM {m} - HS', t.ARMS['H1, HSM'][1](m)) for m in t.SHARED]
                for name, arms in rows:
                    print(f'  {cell:14}{d:14}{name:22}', r.text(x := t.own_contrast(tables, d, cell, arms, column='f1', share=True)), f.stays(x) if None not in x else '')
        print('\nFedRolex: used position against img-rounds.csv, largest difference', placed(runs, place))
        print('Never recognised:', *never(tables), sep='\n  ')

        print('\nFedRolex rule: damage contrasts, rounds 65-96 and 33-96')
        tally = Counter()
        for name, d, cell, late, whole in rule(runs):
            if r.verdict(late) in f.CLEAR:
                tally[name, d, 'carries a claim' if carries(late, whole) else 'no claim'] += 1
                if not carries(late, whole):
                    print(f'  no claim: {name:12}{d:14}{cell:18}', r.text(late), '|', r.text(whole))
        for k, n in sorted(tally.items()):
            print('  COUNT', *k, n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
