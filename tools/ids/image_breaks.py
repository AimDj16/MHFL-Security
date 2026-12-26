"""Image Block 10: where runs break (H1), which size breaks first (H2), the prediction of 24 December (H3), low and high values (H4), and why FedDF and DC-FL break more often.

  python image_breaks.py [img-results.zip ids-clients.zip]      default: MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS in the user folder

A run has collapsed as registered (IMAGE192_POLICY_v1.1). The prediction is read from configs/studies/images/IMG-COLLAPSE-PREDICTION-v1.json and not retyped.
Known before this tool: the 15 collapsed runs, their rounds and stop messages, and the first size of each (first reading, 26 December). So H1, H2 and H3 are no new results.
Fixed before the run:
Growth of a size model: length of the model that clients receive, divided by its length in the clean run of the same method, seed and round. Attack rounds 1-96 only.
   A size explodes from the first round after which its growth stays above 10 (checks 5 and 30) until the stop, or until round 96 in a finished run. 10 is the limit of the first reading.
H2 First size: the size that explodes first. Spread: the other sizes that also explode before the stop, and how many rounds later. ClusterFedAvg is the yardstick, because its sizes never exchange anything.
H3 Net push = (rows of attackers - rows of honest clients) of a class / all rows of the group, largest class, computed again from img-rows.csv.
   Real test: a statement about runs that had not started when it was written (seeds 509 and 701). Everything else is marked as known or not blind.
   Rival rule, to judge how much a hit is worth: "Large always explodes first".
   Wider check: net push of all 15 groups against the growth of the ClusterFedAvg model of the group at the last round that all five seeds have (rank correlation, and hits inside a seed; luck 1.7 of 5).
   Both image datasets use the same splits: 15 groups measured twice, not 30. Seeds with several collapsed runs are one test each, not several.
H4 For a missing round, low = last score carried forward, high = macro-F1 zero (registered). A contrast takes its smallest and its largest value. "Undecided" if the sign of the mean changes between them.
   For impact (65-96) and what is left (161-192), points and percent, the mean of the sizes and every size, and every contrast of Blocks 3 to 9 that misses a run.
Why: ClusterFedAvg, FedDF and DC-FL are compared pairwise in the same dataset and seed.
   (a) Does the model grow faster? Growth (log10, largest of the three sizes) at the last round up to 96 that both runs have, server method minus ClusterFedAvg. Clear only by the usual rule (five seeds, interval).
   (b) Does it stop at a smaller model? Length of the largest received model in the last round before the stop, against the largest length that a finished run of ClusterFedAvg lived through in rounds 1-96.
   The stop message says which check ended the run.
Added after the first run (exploratory):
   The splits of all four datasets: which part of a class each client holds, compared by class position between two datasets (mean correlation over the classes), with the same seed and, as a yardstick, with another seed.
   How often Large has the largest growth, next to the hits of the net push. Stop lengths against ClusterFedAvg of the same dataset and seed.
   Growth at round 96 against what is left in rounds 161-192, for every size model under sign flip 10 to 30 % (limits 5, 10 and 30 as above).
"""
import csv
import io
import json
import math
import statistics as st
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import ids_lost as lost
import ids_recovery as q
import ids_rounds as r
import image_analysis as raw
import image_base as b
import image_core as k
import image_share as h
import image_time as late
import image_trust as t

CELL = 'sign_flip-30'
METHODS = ('HeteroFL', 'FedRolex', 'ClusterFedAvg', 'FedDF', 'DCFL-S4')
SEPARATE = ('ClusterFedAvg', 'FedDF', 'DCFL-S4')
LIMITS = (10, 5, 30)
END = 96
WINDOWS = {'65-96': r.IMPACT, '161-192': b.RESIDUAL}
PREDICTION = raw.CONFIG / 'IMG-COLLAPSE-PREDICTION-v1.json'
CONTRASTS = [('HSM HeteroFL - HS (H1)', {('HSM', 'HeteroFL'): 1, ('HS', 'FedAvg'): -1}), ('HSM ClusterFedAvg - HS (H1, separation)', {('HSM', 'ClusterFedAvg'): 1, ('HS', 'FedAvg'): -1}),
             ('HSM HeteroFL - ClusterFedAvg', {('HSM', 'HeteroFL'): 1, ('HSM', 'ClusterFedAvg'): -1}), ('HSM FedRolex - ClusterFedAvg', {('HSM', 'FedRolex'): 1, ('HSM', 'ClusterFedAvg'): -1}),
             ('HSM FedDF - ClusterFedAvg (H2)', {('HSM', 'FedDF'): 1, ('HSM', 'ClusterFedAvg'): -1}), ('HSM DC-FL - ClusterFedAvg (H2)', {('HSM', 'DCFL-S4'): 1, ('HSM', 'ClusterFedAvg'): -1}),
             ('both kinds together, HeteroFL (C4)', k.BOTH['HeteroFL']), ('both kinds together, ClusterFedAvg (C4)', k.BOTH['ClusterFedAvg'])]


def label(m):
    return m.replace('DCFL-S4', 'DC-FL')


# ---------------------------------------------------------------- growth of the models

def stopped(data):
    return sorted(key for key, v in data.runs.items() if v['collapse_round'])


def growth(data, key, size):
    """[growth in rounds 1, 2, ...] until the stop or round 96"""
    one, two = data.v[(*key, size)], data.v[(*key[:4], 'clean', size)]
    return [one['norm'][i] / two['norm'][i] for i in range(1, min(one['last'], END) + 1)]


def since(x, limit):
    """First round (from 1) after which x stays above the limit until its end. None: it does not end above it."""
    if not x or x[-1] <= limit:
        return None
    low = [i for i, v in enumerate(x) if v <= limit]
    return (low[-1] + 1 if low else 0) + 1


def explode(data, key, limit=10):
    """{size: first round}, only the sizes that end above the limit"""
    out = {z: since(growth(data, key, z), limit) for z in r.SIZES if (*key, z) in data.v}
    return {z: v for z, v in out.items() if v}


def first(found):
    """Sizes that explode in the earliest round"""
    return [z for z in r.SIZES if found.get(z) == min(found.values())] if found else []


def largest(data, key, i=None):
    """Growth of the size that has grown most, at round i or at the end"""
    return max(growth(data, key, z)[(i or 0) - 1] for z in r.SIZES)


def final(data, key):
    """Length of the longest of the three models in the last round before the stop"""
    return max(data.v[(*key, z)]['norm'][data.v[(*key, z)]['last']] for z in r.SIZES)


def lived(data, key):
    """Largest length of any size in rounds 1-96"""
    return max(v for z in r.SIZES for v in data.v[(*key, z)]['norm'][1:min(data.v[(*key, z)]['last'], END) + 1])


def faster(data, d, m):
    """log10 growth of m minus ClusterFedAvg per seed, at the last round both have: ([difference], [round], [rounds until 10 is passed: m, ClusterFedAvg])"""
    out, at, when = [], [], []
    for s in r.SEEDS:
        one, two = ((d, s, 'HSM', v, CELL) for v in (m, 'ClusterFedAvg'))
        i = min(END, *(data.v[(*v, 'small')]['last'] for v in (one, two)))
        out.append(math.log10(largest(data, one, i)) - math.log10(largest(data, two, i)))
        at.append(i)
        when.append(tuple(min(explode(data, v).values(), default=None) for v in (one, two)))
    return out, at, when


# ---------------------------------------------------------------- the prediction

def push(rows, d, seed, size, percent=30):
    """(net push, class, attackers' part of this class in %) of a group. SIZE None: all 30 clients"""
    x = [v for v in rows[d, seed, 'non-IID'] if size in (None, v[1])]
    total, out = sum(v[4] for v in x), []
    for c in {v[3] for v in x}:
        bad, all_ = sum(v[4] for v in x if v[3] == c and v[2] <= percent), sum(v[4] for v in x if v[3] == c)
        out.append((100 * (2 * bad - all_) / total, c, 100 * bad / all_ if all_ else 0.))
    return max(out)


def wider(data, rows, d, cell=CELL):
    """[(seed, size, net push, log10 growth of the ClusterFedAvg model)] at the last common round of the five seeds, and that round"""
    keys = [(d, s, 'HSM', 'ClusterFedAvg', cell) for s in r.SEEDS]
    i = min(END, *(data.v[(*v, 'small')]['last'] for v in keys))
    return [(v[1], z, push(rows, d, v[1], z, int(cell[10:]))[0], math.log10(growth(data, v, z)[i - 1])) for v in keys for z in r.SIZES], i


def ids_rows(path):
    """ids-rows.csv in the form of Tables.held"""
    out = {}
    with ZipFile(path) as z:
        for v in csv.DictReader(io.StringIO(z.read('ids-rows.csv').decode('utf-8'), newline='')):
            out.setdefault((v['dataset'], int(v['seed']), v['split']), []).append((int(v['client']), v['size'], int(v['attacks_from'] or 99), v['class'], int(v['rows'])))
    return out


def held(rows, d, seed):
    """[per class in file order: rows of every client]"""
    x = rows[d, seed, 'non-IID']
    names = list(dict.fromkeys(v[3] for v in x))
    out = [[0] * 30 for _ in names]
    for v in x:
        out[names.index(v[3])][v[0]] += v[4]
    return out


def alike(one, two, s, u):
    """Mean correlation over the class positions: who holds the class in dataset one (seed s) and in dataset two (seed u)"""
    return st.fmean(st.correlation(x, y) for x, y in zip(held(*one, s), held(*two, u)) if len(set(x)) > 1 and len(set(y)) > 1)


def marks(rows, d, seed):
    """{client: (size, attacker level)}"""
    return {v[0]: (v[1], v[2]) for v in rows[d, seed, 'non-IID']}


def bins(data, runs, d, arms):
    """{growth at round 96: [points left]} of every finished size model under sign flip. Call inside image_time.windows()"""
    out = {v: [] for v in ('below 5', '5 to 10', '10 to 30', '30 and more')}
    for cell in late.SIGN:
        for c, m in arms:
            for s in r.SEEDS:
                for z in r.SIZES:
                    x = q.size_model(runs, d, s, c, m, cell, z)
                    if x:
                        v = growth(data, (d, s, c, f'FedAvg-{z.title()}' if m == 'FedAvg' else m, cell), z)[-1]
                        out['below 5' if v < 5 else '5 to 10' if v < 10 else '10 to 30' if v < 30 else '30 and more'].append(x[2])
    return out


# ---------------------------------------------------------------- Markdown

def head(first_, columns, right=True):
    return late.head(first_, columns, right)


def thin(v):
    return f'{v:.1f}' if v < 1000 else f'{v:.1e}'.replace('e+0', 'e').replace('e+', 'e')


def both(x):
    """Smallest and largest, with the verdict"""
    word = 'undecided' if (st.fmean(x[0]) > 0) != (st.fmean(x[1]) > 0) else ''
    return f'{k.cellof(x[0])} to {k.cellof(x[1])}' + (f'; {word}' if word else '')


def page(data, runs, tables, other):
    """Tables for docs/results/IMAGES.md: {name: lines}. Call inside image_base.images(). OTHER: ids_rows"""
    out, gone = {}, stopped(data)
    main = [v for v in data.runs if v[4] == 'clean' or v[4] in b.CELLS]
    lines = head(('Condition', 'Attack'), ('Runs', 'Collapsed'))
    for c in ('HOMO', 'HM', 'HS', 'HSM'):
        for name, cells in (('no attack', ('clean',)), ('sign flip 30 %', (CELL,)), ('sign flip 10 and 20 %', ('sign_flip-10', 'sign_flip-20')), ('all other attacks', [v for v in b.CELLS if not v.startswith('sign')])):
            x = [v for v in main if v[2] == c and v[4] in cells]
            lines.append(f"| {c.replace('HOMO', 'HOM')} | {name} | {len(x)} | {sum(v in gone for v in x)} |")
    out['where'] = lines
    lines = head(('Sign flip 30 %, HSM: round of the stop', 'Dataset'), (*(f'Seed {s}' for s in r.SEEDS), 'Collapsed'))
    for m in METHODS:
        for d in r.DATASETS:
            x = [data.runs[d, s, 'HSM', m, CELL]['collapse_round'] for s in r.SEEDS]
            lines.append(f"| {label(m)} | {b.NAMES[d]} | " + ' | '.join(v or '-' for v in x) + f' | {sum(map(bool, x))} of 5 |')
    out['rounds'] = lines
    lines = head(('Finished runs with a size that has grown more than 10 times at round 96 (checks 5, 30)', 'Condition'), (b.NAMES[d] for d in r.DATASETS))
    for cell in b.CELLS:
        for c in ('HOMO', 'HM', 'HS', 'HSM'):
            row = []
            for d in r.DATASETS:
                x = [v for v in main if v[0] == d and v[2] == c and v[4] == cell and v not in gone]
                row.append(f"{sum(bool(explode(data, v)) for v in x)} of {len(x)} ({', '.join(str(sum(bool(explode(data, v, limit)) for v in x)) for limit in LIMITS[1:])})")
            lines.append(f"| {late.name(cell)} | {c.replace('HOMO', 'HOM')} | " + ' | '.join(row) + ' |')
    out['grown'] = lines

    lines = head(('Seed', 'Dataset', 'Method', 'Stop'), ('First (limit 10)', 'Limit 5', 'Limit 30', 'All sizes, from round', 'Growth in the last round: Small / Medium / Large', 'Macro-F1 in the last round', 'Stop message'), False)
    for key in sorted(gone, key=lambda v: (v[1], v[3], v[0])):
        found = {v: explode(data, key, v) for v in LIMITS}
        name = lambda x: ' and '.join(z.title() for z in first(x)) or '-'
        lines.append(f"| {key[1]} | {b.NAMES[key[0]]} | {label(key[3])} | {data.runs[key]['collapse_round']} | " + ' | '.join(name(found[v]) for v in LIMITS) + ' | '
                     + ', '.join(f'{z.title()} {v}' for z, v in sorted(found[10].items(), key=lambda v: v[1])) + ' | ' + ' / '.join(thin(growth(data, key, z)[-1]) for z in r.SIZES)
                     + ' | ' + ' / '.join(f"{data.v[(*key, z)]['f1'][data.v[(*key, z)]['last']]:.1f}" for z in r.SIZES) + f" | {data.runs[key].get('collapse_reason') or '-'} |")
    out['first'] = lines
    lines = head(('Sign flip 30 %, HSM, separate models', 'Dataset'), ('One size above 10', 'Two', 'All three', 'Rounds from the first to the second size, per run'))
    for m in SEPARATE:
        for d in r.DATASETS:
            x = [sorted(explode(data, (d, s, 'HSM', m, CELL)).values()) for s in r.SEEDS]
            n = Counter(map(len, x))
            lines.append(f"| {label(m)} | {b.NAMES[d]} | {n[1]} | {n[2]} | {n[3]} | " + ' '.join(str(v[1] - v[0]) if len(v) > 1 else '-' for v in x) + ' |')
    out['spread'] = lines

    said, rows = json.loads(PREDICTION.read_text(encoding='utf-8')), tables.held
    out['prediction'] = ['```json', PREDICTION.read_text(encoding='utf-8').strip(), '```']
    lines = head(('Seed',), (*(z.title() for z in r.SIZES), 'All 30 clients', 'Written on 24 December', 'Class of the largest value: CIFAR-10 / Fashion-MNIST, attackers\' part'))
    for s in r.SEEDS:
        x = {z: [push(rows, d, s, z) for d in r.DATASETS] for z in (*r.SIZES, None)}
        old = said['largest_net_push_at_30_percent'][str(s)]
        top = max(r.SIZES, key=lambda z: x[z][0][0])
        lines.append(f'| {s} | ' + ' | '.join(' / '.join(f'{v[0]:.1f}' for v in x[z]) for z in (*r.SIZES, None)) + ' | ' + ', '.join(f'{v}' for v in old.values())
                     + f" | {top.title()}: {' / '.join(v[1] for v in x[top])}, {x[top][0][2]:.0f} % |")
    out['push'] = lines
    lines = head(('Seed', 'Largest net push, group'), ('Collapsed of ten runs', 'First size in the collapsed runs', 'Largest group explodes first?', '"Large always first"?'))
    for s in r.SEEDS:
        x = {z: push(rows, 'cifar10', s, z)[0] for z in r.SIZES}
        top, mine = max(x, key=x.get), [v for v in gone if v[1] == s]
        n = Counter(' and '.join(first(explode(data, v))) for v in mine)
        yes = lambda z: '-' if not mine else 'yes' if set(n) == {z} else 'no'
        lines.append(f"| {s} | {x[top]:.1f}, {top.title()} | {len(mine)} | " + (', '.join(f'{z.title()} {v}' for z, v in n.items()) or '-') + f" | {yes(top)} | {yes('large')} |")
    out['outcome'] = lines
    lines = head(('Net push of the 15 groups against the growth of their ClusterFedAvg model', 'Dataset'), ('Round', 'Rank correlation, 15 groups', 'Largest push = largest growth, seeds of 5', 'Large has the largest growth', 'Groups above 10 among the three largest pushes', 'among the other 12'))
    for cell in ('sign_flip-30', 'sign_flip-20', 'sign_flip-10'):
        for d in r.DATASETS:
            x, i = wider(data, rows, d, cell)
            hit = sum(max((v for v in x if v[0] == s), key=lambda v: v[2])[1] == max((v for v in x if v[0] == s), key=lambda v: v[3])[1] for s in r.SEEDS)
            big = sum(max((v for v in x if v[0] == s), key=lambda v: v[3])[1] == 'large' for s in r.SEEDS)
            order = sorted(x, key=lambda v: -v[2])
            lines.append(f'| {t.named(cell)} | {b.NAMES[d]} | {i} | {'-' if (rho := lost.rank([v[2] for v in x], [v[3] for v in x])) is None else f'{rho:+.2f}'} | {hit} | {big} | {sum(v[3] > 1 for v in order[:3])} of 3 | {sum(v[3] > 1 for v in order[3:])} of 12 |')
    out['wider'] = lines
    for d in r.DATASETS:
        x, i = wider(data, rows, d)
        lines = head((f'{b.NAMES[d]}, sign flip 30 %, round {i}: net push, growth',), (z.title() for z in r.SIZES))
        for s in r.SEEDS:
            lines.append(f'| {s} | ' + ' | '.join(f'{v[2]:.1f}, {thin(10 ** v[3])}' for v in x if v[0] == s) + ' |')
        out[f'groups {d}'] = lines

    arms = [('HSM', m) for m in METHODS]
    lines = head(('Sign flip 30 %, HSM', 'Dataset', 'Rounds'), ('Finished runs only: damage, macro-F1', 'Damage, low to high', 'In % of the clean score, low to high', 'Macro-F1, low to high'), False)
    lack = [(d, arm) for arm in arms for d in r.DATASETS if any(v[0] == d and v[3] == arm[1] for v in gone)]
    for d, arm in lack:
        for name, window in WINDOWS.items():
            x = [k.damage(runs, d, CELL, {arm: 1}, window=window, fill=v) for v in (None, 'low', 'high')]
            y = [k.damage(runs, d, CELL, {arm: 1}, window=window, fill=v, relative=True) for v in ('low', 'high')]
            z = [[st.fmean(runs.level(d, s, *arm, CELL, q, window, fill=v, by_evasion=False) for q in r.SIZES) for s in r.SEEDS] for v in ('low', 'high')]
            got = [v for v in x[0] if v is not None]
            lines.append(f'| {label(arm[1])} | {b.NAMES[d]} | {name} | ' + (f'{st.fmean(got):+.1f}, {h.low(late.scores(runs, d, arm, CELL, window))} (n = {len(got)})' if got else 'none finished') + f' | {both(x[1:])}<br>{k.seeds(x[1])}<br>{k.seeds(x[2])} | {both(y)} | '
                         + ' to '.join(h.low(st.fmean(v)) for v in z) + ' |')
    out['levels low and high'] = lines
    lines = head(('Sign flip 30 %, HSM', 'Dataset', 'Rounds'), (z.title() for z in r.SIZES), False)
    for d, arm in lack:
        for name, window in WINDOWS.items():
            lines.append(f'| {label(arm[1])} | {b.NAMES[d]} | {name} | ' + ' | '.join(both([k.damage(runs, d, CELL, {arm: 1}, window=window, sizes=(z,), fill=v) for v in ('low', 'high')]) for z in r.SIZES) + ' |')
    out['sizes low and high'] = lines
    lines = head(('Contrast, sign flip 30 %', 'Dataset', 'Rounds'), ('Points, smallest to largest', 'In % of the clean score, smallest to largest', 'Claim on both scales, either way?'), False)
    for title, terms in CONTRASTS:
        for d in r.DATASETS:
            if any(v[0] == d and (v[2], v[3]) in terms for v in gone):
                for name, window in WINDOWS.items():
                    x, y = ([k.damage(runs, d, CELL, terms, relative=u, window=window, fill=v) for v in ('low', 'high')] for u in (False, True))
                    words = {(r.verdict(v) if h.holds(v, u) else '-') for v, u in zip(x, y)}
                    lines.append(f"| {title} | {b.NAMES[d]} | {name} | {both(x)}<br>{k.seeds(x[0])}<br>{k.seeds(x[1])} | {both(y)} | {'yes, ' + words.pop().lower() if len(words) == 1 and '-' not in words else 'no'} |")
    out['contrasts low and high'] = lines
    lines = head(('Other averages, sign flip 30 %', 'Dataset', 'Method in HSM'), ('Finished runs only', 'Smallest', 'Largest'), False)
    for d, arm in lack:
        def part(what, fill, back):
            x = {z: [runs.damage(d, s, *arm, CELL, sizes=(z,), fill=fill if z == what[0] else back) for s in r.SEEDS] for z in what}
            return [None if None in v else v[0] - v[1] for v in zip(*x.values())]
        rows_ = [part(('small', 'large'), *v) for v in ((None, None), ('low', 'high'), ('high', 'low'))]
        lines.append(f'| Small minus Large (F1) | {b.NAMES[d]} | {label(arm[1])} | ' + ' | '.join(k.cellof(v) + ('' if None in v else f'<br>{k.seeds(v)}') for v in rows_) + ' |')
        early = k.damage(runs, d, CELL, {arm: 1}, window=late.o.THIRDS[0])
        rows_ = [late.o.minus(k.damage(runs, d, CELL, {arm: 1}, fill=v), early) for v in (None, 'low', 'high')]
        lines.append(f'| Growth, rounds 65-96 minus 1-32 (G1) | {b.NAMES[d]} | {label(arm[1])} | ' + ' | '.join(k.cellof(v) + ('' if None in v else f'<br>{k.seeds(v)}') for v in rows_) + ' |')
        n = [sum(v >= 10 for v in k.damage(runs, d, CELL, {arm: 1}, window=b.RESIDUAL, fill=u)) for u in ('low', 'high')]
        kept = [v for v in k.damage(runs, d, CELL, {arm: 1}, window=b.RESIDUAL) if v is not None]
        lines.append(f'| Runs with 10 points or more left (G2) | {b.NAMES[d]} | {label(arm[1])} | {sum(v >= 10 for v in kept)} of {len(kept)} | {n[0]} of 5 | {n[1]} of 5 |')
    out['others low and high'] = lines

    lines = head(('Same dataset and seed, sign flip 30 %',), ('Both collapsed', 'Only the server method', 'Only ClusterFedAvg', 'Neither'))
    for m in SEPARATE[1:]:
        n = Counter((bool(data.runs[d, s, 'HSM', m, CELL]['collapse_round']), bool(data.runs[d, s, 'HSM', 'ClusterFedAvg', CELL]['collapse_round'])) for d in r.DATASETS for s in r.SEEDS)
        lines.append(f'| {label(m)} against ClusterFedAvg | ' + ' | '.join(str(n[v]) for v in ((True, True), (True, False), (False, True), (False, False))) + ' |')
    out['pairs'] = lines
    lines = head(('Growth at the last common round, log10', 'Dataset'), ('Difference, five seeds', 'Rounds compared', 'Round in which the first size passes 10: server method / ClusterFedAvg'), False)
    for m in SEPARATE[1:]:
        for d in r.DATASETS:
            x, at, when = faster(data, d, m)
            _, low, high = r.interval(x)
            lines.append(f"| {label(m)} minus ClusterFedAvg | {b.NAMES[d]} | {st.fmean(x):+.2f} [{low:.2f}, {high:.2f}], {r.verdict(x).lower()}<br>{' '.join(f'{v:+.2f}' for v in x)} | {' '.join(map(str, at))} | "
                         + ', '.join(' / '.join(str(v or '-') for v in q) for q in when) + ' |')
    out['faster'] = lines
    lines = head(('Sign flip 30 %, HSM: length of the largest received model', 'Dataset'), (f'Seed {s}' for s in r.SEEDS), False)
    for m in METHODS:
        for d in r.DATASETS:
            row = []
            for s in r.SEEDS:
                key = d, s, 'HSM', m, CELL
                row.append(f'**stop at {thin(final(data, key))}**' if key in gone else thin(lived(data, key)))
            lines.append(f'| {label(m)} | {b.NAMES[d]} | ' + ' | '.join(row) + ' |')
    out['length'] = lines
    survived = {m: max(lived(data, (d, s, 'HSM', m, CELL)) for d in r.DATASETS for s in r.SEEDS if (d, s, 'HSM', m, CELL) not in gone) for m in METHODS}
    lines = head(('Method',), ('Longest model of a finished run, rounds 1-96', 'Collapsed runs that stopped with a shorter model than the longest one ClusterFedAvg lived through'))
    for m in METHODS:
        x = [final(data, v) for v in gone if v[3] == m]
        lines.append(f"| {label(m)} | {thin(survived[m])} | {f'{sum(v < survived[SEPARATE[0]] for v in x)} of {len(x)}' if x else '-'} |")
    out['survived'] = lines
    lines = head(('Collapsed run stopped with a shorter model than ClusterFedAvg of the same dataset and seed reached',), ('Runs',))
    for m in SEPARATE[1:]:
        x = [final(data, v) < lived(data, (*v[:3], 'ClusterFedAvg', CELL)) for v in gone if v[3] == m]
        lines.append(f'| {label(m)} | {sum(x)} of {len(x)} |')
    out['stop length'] = lines
    lines = head(('Same random draws? Who holds each class, by class position',), ('Clients with the same size and attacker level, of 150', *(f'Seed {s}' for s in r.SEEDS), 'Different seeds (yardstick)'))
    sets = [(rows, 'cifar10', 'CIFAR-10'), (rows, 'fashion-mnist', 'Fashion-MNIST'), (other, 'ton-iot', 'ToN-IoT'), (other, '5g-nidd', '5G-NIDD')]
    for i, one in enumerate(sets):
        for two in sets[i + 1:]:
            same = sum(marks(*one[:2], s)[n] == marks(*two[:2], s)[n] for s in r.SEEDS for n in range(30))
            lines.append(f'| {one[2]}, {two[2]} | {same} | ' + ' | '.join(f'{alike(one[:2], two[:2], s, s):.2f}' for s in r.SEEDS) + f' | {st.fmean(alike(one[:2], two[:2], s, u) for s in r.SEEDS for u in r.SEEDS if s != u):.2f} |')
    out['splits'] = lines
    lines = head(('Largest net push at 30 % of each group: Small / Medium / Large',), (v[2] for v in sets))
    for s in r.SEEDS:
        lines.append(f'| {s} | ' + ' | '.join(' / '.join(f'{push(v[0], v[1], s, z)[0]:.1f}' for z in r.SIZES) for v in sets) + ' |')
    out['push of four'] = lines
    lines = head(('Growth at round 96: size models with less than 5 points left / 10 or more left, of all', 'Dataset'), ('below 5', '5 to 10', '10 to 30', '30 and more'))
    with late.windows():
        for title, chosen in (('HS FedAvg', (('HS', 'FedAvg'),)), ('HSM ClusterFedAvg', (late.ALONE,)), ('HSM, other four methods', tuple(('HSM', m) for m in METHODS if m != 'ClusterFedAvg'))):
            for d in r.DATASETS:
                lines.append(f'| {title} | {b.NAMES[d]} | ' + ' | '.join(f'{sum(u < 5 for u in v)} / {sum(u >= 10 for u in v)} of {len(v)}' if v else '-' for v in bins(data, runs, d, chosen).values()) + ' |')
    out['growth and recovery'] = lines
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path, clients = [Path(v) for v in argv] if argv else (Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip', Path.home() / 'MHFL-IDS-ANALYSIS/ids-clients.zip')
    data, tables, other = raw.Runs(path), t.Tables(path), ids_rows(clients)
    with b.images(path) as runs:
        for title, lines in page(data, runs, tables, other).items():
            print(f'\n## {title}')
            print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
