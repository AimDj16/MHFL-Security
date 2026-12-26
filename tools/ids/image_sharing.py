"""Images, Block 5: separating or sharing (C6), best and worst size, and the gap between the sizes. Exploratory, as for IDS.

  python image_sharing.py [img-results.zip] [ids-clients.zip]      default: MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS in the user folder

Definitions, written and pushed before this tool was run on the results.
Known before: separation of the mean (it is H1 of ClusterFedAvg, Block 3), every size under sign flip in HS and HSM as a mean over the seeds, the gap of
   macro-F1 under attack per seed there (Block 4), and message 4a of the first reading (gap in points at 20 %).
Not known: every sharing contrast, best and worst size per run, the gap in points at 10 and 30 %, every gap in percent, everything in HM, what is left per part.

Same as for IDS (ids_sharing.py):
   Separation   ClusterFedAvg minus FedAvg of the same size: ten clients per model instead of 30, nothing shared
   Sharing      HeteroFL or FedRolex minus ClusterFedAvg: the same clients and sizes, but parts of the model are shared
   The two add up to H1 of HeteroFL and FedRolex. The methods differ in more than sharing.
   Best and worst size: chosen per run by the damage in rounds 65-96. Gap = worst minus best, above zero by construction. 20 points is a strong difference.
What is different, and why, fixed before the run:
   Left after the attack: rounds 161-192 (registered for images), not 225-256.
   The gap in points cannot be read alone here. If every size falls to the bottom, each size loses what it had, and the gap in points is only the gap of the
      clean scores. Block 4 showed that this is so for most runs in HSM at 20 and 30 %. The rule of the two scales settles it: in percent of its own clean score
      every size then loses about the same. So a gap carries a claim only if it is clear in points and in percent. On each scale best and worst are chosen again.
      Beside it: the gap of the clean score, the gap of macro-F1 under attack, and the runs in which all three sizes are below 15 %.
   Shares: 30, 20 and 10 % are all shown. No share is chosen because its result looks better.
   Collapsed runs: the finished seeds, and for the mean of the sizes also the smallest and largest value as registered.
   Macro-F1 and source-to-target rate are counted apart. Rates have one scale. FedRolex: 65-96 and 33-96.
Which size? (owner, 26 December: never name a size without the method and the dataset.) Per run three answers that can differ:
   loses least and most in points, loses least and most in percent of its clean score, keeps the highest and the lowest macro-F1. Counted over the finished seeds.
Is the second scale a test? (correction to Block 4) Percent is the mean over the sizes of damage / clean. It is forced by the points only if, in every seed
   and for every size, the arm has more damage and no higher clean score. A lower mean clean score alone is not enough. Counted again with this strict condition.
Added after the first run: what is left with FedRolex over a whole rotation, rounds 129-192 (asked for in the brief and forgotten here); macro-F1 under
   attack of every single size against ClusterFedAvg; the IDS values for best and worst size and for the two methods with server training.
Added after Block 5 (owner): the gap on all four datasets at 10, 20 and 30 %, and the best and worst size of ClusterFedAvg per seed.
"""
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import ids_full as f
import ids_rounds as r
import ids_sharing as c6
import image_base as b
import image_clean as c
import image_core as k
import image_share as h
import image_trust as t

SHARING = c6.SHARING
METHODS = c6.METHODS
PARTS = ('separation', *SHARING)
MEASURES = ('mean', 'best size', 'worst size', 'gap', 'macro-F1 under attack', 'gap of macro-F1 under attack', 'left 161-192')
SCALED = MEASURES[:4] + MEASURES[6:]
SIGN = tuple(f'sign_flip-{p}' for p in (30, 20, 10))
ROTATION = range(129, 193)                                                 # one FedRolex rotation at the end, as the brief asks


def terms(condition, part):
    """The two arms of a part: {(condition, method): +1 or -1}"""
    if part == 'separation':
        return {(condition, 'ClusterFedAvg'): 1, (c6.PAIRS[condition], 'FedAvg'): -1}
    return {(condition, part): 1, (condition, 'ClusterFedAvg'): -1}


def sizes(runs, d, q, condition, method, cell, measure='mean', relative=False, window=r.IMPACT):
    """Small, Medium, Large of one run. None: collapsed."""
    if measure.startswith('left') and window == r.IMPACT:
        window = b.RESIDUAL
    if 'macro-F1' in measure:
        x = [runs.level(d, q, condition, method, cell, z, window, by_evasion=False) for z in r.SIZES]
    else:
        x = [runs.damage(d, q, condition, method, cell, window, sizes=(z,), relative=relative) for z in r.SIZES]
    return None if None in x else x


def value(runs, d, q, condition, method, cell, measure, relative=False, window=r.IMPACT):
    x = sizes(runs, d, q, condition, method, cell, measure, relative, window)
    if x is None:
        return None
    return min(x) if measure == 'best size' else max(x) if measure == 'worst size' else max(x) - min(x) if measure.startswith('gap') else st.fmean(x)


def values(runs, d, condition, method, cell, measure, **how):
    return [value(runs, d, q, condition, method, cell, measure, **how) for q in r.SEEDS]


def part(runs, d, condition, name, cell, measure, **how):
    """Five differences of one part, one per seed."""
    x = [[w * v if v is not None else None for v in values(runs, d, *arm, cell, measure, **how)] for arm, w in terms(condition, name).items()]
    return [None if None in q else sum(q) for q in zip(*x)]


def claim(points, percent=None, whole=None):
    """'yes', '-' (not clear in points), or the reason why a clear result carries no claim. percent None: one scale. whole None: not FedRolex."""
    if None in points:
        return 'collapsed runs'
    if r.verdict(points) not in f.CLEAR:
        return '-'
    why = (['percent'] if percent is not None and not h.holds(points, percent) else []) + (['rotation'] if whole is not None and not c.carries(points, whole) else [])
    return 'no: ' + ' and '.join(why) if why else 'yes'


def full(runs, d, condition, name, cell, measure):
    """(points, percent or None, whole rotation or None, claim). No percent for a rate and for macro-F1 itself. Rotation: 33-96, for what is left 129-192."""
    x = part(runs, d, condition, name, cell, measure)
    y = part(runs, d, condition, name, cell, measure, relative=True) if measure in SCALED and not b.targeted(cell) else None
    z = part(runs, d, condition, name, cell, measure, window=ROTATION if measure.startswith('left') else c.WHOLE) if name == 'FedRolex' else None
    return x, y, z, claim(x, y, z)


def tally(runs, condition, cells, measure='mean'):
    """{part: (complete, more, less, more with a claim, less with a claim)}"""
    out = {}
    for name in PARTS:
        rows = [full(runs, d, condition, name, cell, measure) for d in r.DATASETS for cell in cells]
        rows = [q for q in rows if None not in q[0]]
        n = Counter((r.verdict(q[0]), q[3] == 'yes') for q in rows)
        out[name] = len(rows), n['MORE', True] + n['MORE', False], n['LESS', True] + n['LESS', False], n['MORE', True], n['LESS', True]
    return out


def bottom(runs, d, condition, method, cell):
    """(runs in which all three sizes are below 15 % macro-F1 under attack, finished runs)"""
    x = [v for q in r.SEEDS if (v := sizes(runs, d, q, condition, method, cell, 'macro-F1 under attack'))]
    return sum(max(v) < t.FLOOR for v in x), len(x)


def who(runs, d, condition, method, cell, measure, relative=False, most=False):
    """How often Small, Medium and Large have the lowest (most: the highest) value, over the finished seeds."""
    n = Counter()
    for q in r.SEEDS:
        x = sizes(runs, d, q, condition, method, cell, measure, relative)
        if x:
            n[x.index((max if most else min)(x))] += 1
    return tuple(n[i] for i in range(3))


# ---------------------------------------------------------------- is the second scale a test? (Block 4, corrected)

ARMS = {'HS - HOM': lambda m: (('HS', 'FedAvg'), ('HOMO', 'FedAvg')), 'H1 HM - HOM': lambda m: (('HM', m), ('HOMO', 'FedAvg')), 'H1 HSM - HS': lambda m: (('HSM', m), ('HS', 'FedAvg')),
        'H2 HM': lambda m: (('HM', m), ('HM', 'ClusterFedAvg')), 'H2 HSM': lambda m: (('HSM', m), ('HSM', 'ClusterFedAvg'))}


def forced(runs, name, m, d, cell, x):
    """(lower mean clean score in every seed, strictly forced) for a result that is clear in points. 'Lower' is meant for the arm that loses more."""
    up, down = ARMS[name](m) if r.verdict(x) == 'MORE' else ARMS[name](m)[::-1]
    loose = strict = True
    for q in r.SEEDS:
        a, z = (sizes(runs, d, q, *arm, 'clean', 'macro-F1 under attack') for arm in (up, down))
        u, v = (sizes(runs, d, q, *arm, cell) for arm in (up, down))
        loose &= st.fmean(a) <= st.fmean(z)
        strict &= all(p <= o for p, o in zip(a, z)) and all(p > o for p, o in zip(u, v))
    return loose, strict


# ---------------------------------------------------------------- Markdown

def name_of(m):
    return m.replace('DCFL-S4', 'DC-FL')


def bounds(runs, d, condition, name, cell, measure):
    """Mean of the sizes with collapsed runs filled in as registered: ' smallest ..., largest ...'. Empty where nothing collapsed or for other measures."""
    if measure != 'mean' or None not in part(runs, d, condition, name, cell, measure):
        return ''
    return '<br>' + ', '.join(f'{w} {k.cellof(k.damage(runs, d, cell, terms(condition, name), fill=q))}' for w, q in (('smallest', 'low'), ('largest', 'high')))


def cell_text(x, y, z, word, rounds='33-96'):
    """points, strength<br>seeds<br>percent and claim"""
    if None in x:
        got = [v for v in x if v is not None]
        return (f'{st.fmean(got):+.1f} (n = {len(got)})' if got else '-') + f'<br>{k.seeds(x)}'
    out = k.cellof(x) + (f'; {rounds}: {c.bold(z)}' if z is not None else '') + f'<br>{k.seeds(x)}'
    if y is not None:
        out += f'<br>{c.bold(y)} in %'
    return out + (f'; claim {word}' if word != '-' else '')


def trio(n):
    return ' / '.join(map(str, n))


def page(runs):
    """Tables for docs/results/IMAGES.md: {name: lines}"""
    out, head = {}, '| Separation: ClusterFedAvg minus FedAvg | Sharing: HeteroFL minus ClusterFedAvg | Sharing: FedRolex minus ClusterFedAvg |'
    lines = ['| | Separation | Sharing, HeteroFL | Sharing, FedRolex |', '|---|---:|---:|---:|']
    for condition in c6.PAIRS:
        for label, cells in (('macro-F1', [q for q in b.CELLS if not b.targeted(q)]), ('source-to-target rate', [q for q in b.CELLS if b.targeted(q)])):
            row = tally(runs, condition, cells)
            lines.append(f'| {condition}, {label} | ' + ' | '.join(f'{q[1]} / {q[2]} of {q[0]} ({q[3]} / {q[4]})' for q in row.values()) + ' |')
    out['counts'] = lines
    lines = ['| Sign flip, HSM | Dataset | Measure ' + head, '|---|---|---|---|---|---|']
    for cell in SIGN:
        for d in r.DATASETS:
            for m in MEASURES:
                lines.append(f"| {cell[10:]} % | {b.NAMES[d]} | {m} | " + ' | '.join(cell_text(*full(runs, d, 'HSM', q, cell, m), '129-192' if m.startswith('left') else '33-96') + bounds(runs, d, 'HSM', q, cell, m) for q in PARTS) + ' |')
    out['sign HSM'] = lines
    lines = ['| Condition | Attack | Dataset ' + head, '|---|---|---|---|---|---|']
    for condition in c6.PAIRS:
        for cell in b.CELLS:
            if condition == 'HM' or cell not in SIGN:
                for d in r.DATASETS:
                    lines.append(f'| {condition} | {t.named(cell)} | {b.NAMES[d]} | ' + ' | '.join(cell_text(*full(runs, d, condition, q, cell, 'mean')) + bounds(runs, d, condition, q, cell, 'mean') for q in PARTS) + ' |')
    out['others'] = lines
    lines = ['| Sign flip | Dataset | Condition, method | Damage: best / worst / gap | Gap in % of the clean score | Gap of the clean score | Gap of macro-F1 under attack | Runs with all sizes below 15 % | Gap minus ClusterFedAvg, points | the same in % | Claim |',
             '|---|---|---|---:|---:|---:|---:|---:|---|---|---|']
    for cell in SIGN[::-1]:
        for d in r.DATASETS:
            for condition, m in (('HS', 'FedAvg'), *(('HSM', q) for q in METHODS)):
                mean = lambda measure, **how: h.mean(values(runs, d, condition, m, cell, measure, **how))
                clean = st.fmean(max(x) - min(x) for q in r.SEEDS if (x := sizes(runs, d, q, condition, m, 'clean', 'macro-F1 under attack')))
                low, n = bottom(runs, d, condition, m, cell)
                row = f"| {cell[10:]} % | {b.NAMES[d]} | {condition} {name_of(m)} | {mean('best size'):.1f} / {mean('worst size'):.1f} / {mean('gap'):.1f} | {mean('gap', relative=True):.1f} | {clean:.1f} | {mean('gap of macro-F1 under attack'):.1f} | {low} of {n} | "
                if m in ('FedAvg', 'ClusterFedAvg'):
                    lines.append(row + '- | - | - |')
                else:
                    x, y, z, word = full(runs, d, 'HSM', m, cell, 'gap')
                    lines.append(row + f'{k.cellof(x)}{f"; 33-96: {c.bold(z)}" if z and None not in x else ""} | {k.cellof(y)} | {word} |')
    out['gaps'] = lines
    lines = ['| Sign flip | Dataset | Condition, method | Loses least, points | Loses most, points | Loses least, % | Loses most, % | Keeps most | Keeps least |', '|---|---|---|---:|---:|---:|---:|---:|---:|']
    for cell in SIGN[::-1]:
        for d in r.DATASETS:
            for condition, m in (('HS', 'FedAvg'), *(('HSM', q) for q in METHODS)):
                parts = [who(runs, d, condition, m, cell, 'mean', rel, most) for rel in (False, True) for most in (False, True)] + [who(runs, d, condition, m, cell, 'macro-F1 under attack', most=q) for q in (True, False)]
                lines.append(f'| {cell[10:]} % | {b.NAMES[d]} | {condition} {name_of(m)} | ' + ' | '.join(map(trio, parts)) + ' |')
    out['who'] = lines
    lines = ['| Sign flip, HSM | Dataset | Size | HeteroFL minus ClusterFedAvg | in % of the clean score | FedRolex minus ClusterFedAvg | in % of the clean score |', '|---|---|---|---|---|---|---|']
    for cell in SIGN[::-1]:
        for d in r.DATASETS:
            for z in r.SIZES:
                row = f'| {cell[10:]} % | {b.NAMES[d]} | {z.title()} |'
                for m in SHARING:
                    x, y = (k.damage(runs, d, cell, terms('HSM', m), relative=q, sizes=(z,)) for q in (False, True))
                    whole = k.damage(runs, d, cell, terms('HSM', m), window=c.WHOLE, sizes=(z,)) if m == 'FedRolex' else None
                    row += f' {k.cellof(x, None if None in x else whole)}<br>{k.seeds(x)} | {k.cellof(y)} |'
                lines.append(row)
    out['sharing per size'] = lines
    arms = (('HOMO', 'FedAvg'), *(('HM', m) for m in METHODS), ('HS', 'FedAvg'), *(('HSM', m) for m in METHODS))
    lines = ['| Attack | ' + ' | '.join(name_of(c.label(*q)) for q in arms) + ' |', '|---|' + '---:|' * len(arms)]
    for cell in b.CELLS:
        row = []
        for q in arms:
            x = [v for d in r.DATASETS for v in values(runs, d, *q, cell, 'gap') if v is not None]
            row.append(f'{sum(v >= k.WIDE for v in x)} of {len(x)}')
        lines.append(f'| {t.named(cell)} | ' + ' | '.join(row) + ' |')
    out['wide'] = lines
    return out


WITHOUT_PAIR = {30: '+33.0, not clear', 20: '**+46.6** strong', 10: '**+31.5** [15.9, 47.1] strong'}       # 5G_PAIR_CHECK.md, 5G-NIDD without UDPFlood and Benign


def four(images, ids):
    """Message 4: the gap of ClusterFedAvg minus the gap of FedAvg, sign flip, all shares and all four datasets. Added after Block 5 (owner)."""
    lines = ['| Sign flip | Dataset | Gap, points | Seeds 42, 211, 307, 509, 701 | in % of the clean score | Clear on both scales | Gap of macro-F1 under attack | 5G-NIDD without the pair, points |', '|---|---|---|---|---|---|---|---|']
    for cell in SIGN:
        for d, name, runs in [(q, b.NAMES[q], images) for q in b.DATASETS] + [('5g-nidd', '5G-NIDD', ids), ('ton-iot', 'ToN-IoT', ids)]:
            x, y = (part(runs, d, 'HSM', 'separation', cell, 'gap', relative=q) for q in (False, True))
            z = part(runs, d, 'HSM', 'separation', cell, 'gap of macro-F1 under attack')
            word = 'collapsed runs' if None in x else 'yes' if h.holds(x, y) else 'no'
            lines.append(f"| {cell[10:]} % | {name} | {k.cellof(x)} | {k.seeds(x)} | {k.cellof(y)} | {word} | {k.cellof(z)} | {WITHOUT_PAIR[int(cell[10:])] if d == '5g-nidd' else '-'} |")
    return lines


def per_size(runs, d, method, cell, z):
    """Macro-F1 under attack of one size, method minus ClusterFedAvg in HSM, five seeds."""
    x = [[runs.level(d, q, 'HSM', m, cell, z, by_evasion=False) for q in r.SEEDS] for m in (method, 'ClusterFedAvg')]
    return [None if None in q else q[0] - q[1] for q in zip(*x)]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip'
    ids = Path(argv[1]) if len(argv) > 1 else Path.home() / 'MHFL-IDS-ANALYSIS/ids-clients.zip'
    with b.images(path) as runs:
        rows = [q for q in h.both_scales(runs, b.CELLS) if q[0] != 'combined']
        n = Counter((r.verdict(q[4]), *forced(runs, *q[:5]), h.holds(q[4], q[5])) for q in rows)
        print('Second scale: (direction in points, lower mean clean score in every seed, strictly forced, passes): count')
        for q, v in sorted(n.items()):
            print('  ', *q, v)
        for condition in c6.PAIRS:
            for label, cells in (('macro-F1', [q for q in b.CELLS if not b.targeted(q)]), ('rate', [q for q in b.CELLS if b.targeted(q)])):
                for measure in ('mean', 'gap'):
                    print(f'{condition} {label} {measure}: (complete, more, less, more with claim, less with claim)', tally(runs, condition, cells, measure))
        print('\nMacro-F1 under attack of every size, minus ClusterFedAvg, HSM, sign flip')
        for cell in SIGN[::-1]:
            for d in r.DATASETS:
                for m in METHODS[1:]:
                    for z in r.SIZES:
                        print(f'  {cell:14}{d:14}{m:10}{z:7}', r.text(per_size(runs, d, m, cell, z)))
        for name, lines in page(runs).items():
            print(f'\n## {name}')
            print('\n'.join(lines))
        print('\n## message 4 on four datasets')
        print('\n'.join(four(runs, r.Runs(ids))))
        print('\nClusterFedAvg, sign flip 10 %: best and worst size per seed (by damage)')
        for d, got in [(q, runs) for q in b.DATASETS] + [(q, r.Runs(ids)) for q in ('5g-nidd', 'ton-iot')]:
            x = [sizes(got, d, q, 'HSM', 'ClusterFedAvg', 'sign_flip-10') for q in r.SEEDS]
            print(f'  {d:14} best', *(r.SIZES[v.index(min(v))] for v in x), '| worst', *(r.SIZES[v.index(max(v))] for v in x))
    got = r.Runs(ids)
    print('\nIDS, for the comparison only (points are the frozen numbers, percent is new and changes none): HSM, sign flip')
    for cell in SIGN:
        for d in r.DATASETS:
            for name in ('separation', *METHODS[1:]):
                for measure in ('mean', 'best size', 'worst size', 'gap'):
                    x, y = (part(got, d, 'HSM', name, cell, measure, relative=q) for q in (False, True))
                    print(f'  {cell:14}{d:9}{name:12}{measure:6}', r.text(x), '| percent', r.text(y), '|', claim(x, y))
    return 0


if __name__ == '__main__':
    sys.exit(main())
