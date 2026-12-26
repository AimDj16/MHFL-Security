"""Image Block 9: how fast does damage appear (G1), and what remains after the attack stops (G2)?

  python image_time.py [img-results.zip]      default: MHFL-IMAGE-ANALYSIS in the user folder

Exploratory, except impact, residual and recovery per run, which are registered for the images (IMG-POLICY: I = rounds 65-96, L = rounds 161-192, R = I - L).
The attack is active in rounds 1-96. All clients are honest in rounds 97-192. The code and every limit come from ids_onset and ids_recovery.
Fixed before the run:
G1 Damage in rounds 1-32, 33-64 and 65-96; growth = last block minus first. Onset: first 8-round block from which damage stays at 10 points or more until round 96 (checks 5 and 20).
   The model's own score: macro-F1 in rounds 65-96 minus 33-64.
   A growth or a difference carries a claim only if it is clear in the same direction in points and in percent of the clean score of the same rounds (rule 6).
   FedRolex: one rotation is 64 rounds. Rounds 1-32 and 65-96 are the same half of the rotation, so growth compares like with like. The middle block is the other half.
   The IDS message holds for a dataset and an attacker share if (a) HS minus HOM carries a claim already in rounds 1-32 and (b) the growth of HSM minus HS (ClusterFedAvg) carries a claim.
G2 Every score is compared with the clean run in the SAME rounds, because clean models still learn. As a check: how many runs would count as recovered against the clean score of rounds 65-96?
   At the stop: rounds 89-96. Left: rounds 161-192, FedRolex also over a whole rotation (129-192). Recovery = impact minus left, FedRolex also 33-96 minus 129-192.
   Outcome of a run (mean of the sizes) and of every size model: collapsed / not hit (damage below 5 at the stop and at the end) / recovered (left below 5) / partly (5 to 10) / not recovered (10 or more).
   In percent there is no IDS limit. The same numbers (5 and 10) are read in percent of the clean score, so that no new number is chosen. This is always stricter than points, because a clean score is below 100.
   A run is fully recovered if every size model that was hit has recovered, in points and in percent.
   Time: rounds after 96 until damage stays below 5 points in every 8-round block until round 192 (checks 2 and 10).
   Size models that lose at least 10 to 60 points at the end; 50 points = lost, as for IDS.
   At similar damage: ClusterFedAvg in HSM at 20 % against FedAvg in HS at 30 %, the pair used for IDS.
   Contrasts of what is left: HS - HOM, HM - HOM, HSM - HS, server training minus ClusterFedAvg in HM and HSM. Claims by rule 6, FedRolex by rule 1 with rounds 129-192.
Collapsed runs have no recovery. They are counted and never averaged in.
Added after the first run: runs and size models with 10 points or more left, like with like and by condition (the IDS counts);
   the same fate with the score of round 96 alone and of rounds 93-96 (robustness check, asked for by the owner);
   the fate of every size model by its own macro-F1 at the stop, with the IDS bins (0-5, 5-10, 10-20, 20 and more), to separate how deep a model fell from the condition.
"""
import contextlib
import statistics as st
import sys
from pathlib import Path

import ids_full as f
import ids_onset as o
import ids_recovery as q
import ids_rounds as r
import image_attacks as a
import image_base as b
import image_clean as c
import image_core as k
import image_share as h
import image_sharing as g
import image_trust as t

ARMS = q.CONFIGS
SIGN = ('sign_flip-30', 'sign_flip-20', 'sign_flip-10')
SHOWN = (*SIGN, 'label_random-30', 'gaussian-30')
FEW = (('HOMO', 'FedAvg'), ('HM', 'ClusterFedAvg'), ('HS', 'FedAvg'), *(('HSM', m) for m in (*r.MIXED, *q.SERVER)))
ALONE = ('HSM', 'ClusterFedAvg')
BINS = ((0, 5), (5, 10), (10, 20), (20, 101))                                # as in ids_recovery
WORDS = ('not hit', 'recovered', 'partly', 'not recovered')
LATER = [('HS - HOM', 'HS', 'FedAvg', 'HOMO', 'FedAvg'), *((f'HM {m} - HOM', 'HM', m, 'HOMO', 'FedAvg') for m in r.MIXED),
         *((f'HSM {m} - HS', 'HSM', m, 'HS', 'FedAvg') for m in r.MIXED), *((f'{x} {m} - ClusterFedAvg', x, m, x, 'ClusterFedAvg') for x in ('HM', 'HSM') for m in q.SERVER)]


@contextlib.contextmanager
def windows():
    """The recovery windows of the images inside ids_recovery."""
    saved = q.RESIDUAL, q.WHOLE, q.AFTER
    q.RESIDUAL, q.WHOLE, q.AFTER = b.RESIDUAL, g.ROTATION, tuple(range(x, x + 8) for x in range(97, b.LAST + 1, 8))
    try:
        yield
    finally:
        q.RESIDUAL, q.WHOLE, q.AFTER = saved


# ---------------------------------------------------------------- G1

def growth(runs, d, cell, method, upper, lower=None):
    """[(points, percent or None, claim)] for rounds 1-32, 33-64, 65-96 and growth."""
    x = o.blocks(runs, d, cell, method, upper, lower)
    y = [None] * 4 if b.targeted(cell) else o.blocks(runs, d, cell, method, upper, lower, relative=True)
    return [(u, v, g.claim(u, v)) for u, v in zip(x, y)]


def message(runs, d, cell):
    """(HS - HOM has a claim in rounds 1-32, growth of HSM - HS with ClusterFedAvg has a claim), more damage only."""
    early, late = growth(runs, d, cell, 'FedAvg', 'HS', 'HOMO')[0], growth(runs, d, cell, 'ClusterFedAvg', 'HSM', 'HS')[3]
    return tuple(v[2] == 'yes' and st.fmean(v[0]) > 0 for v in (early, late))


# ---------------------------------------------------------------- G2

def phases(runs, d, arm, cell, relative=False, sizes=r.SIZES):
    """Impact, at the stop, left, recovery: five values each. A collapsed run is None everywhere."""
    x = [o.damages(runs, d, *arm, cell, w, relative=relative, sizes=sizes) for w in (r.IMPACT, q.STOP, b.RESIDUAL)]
    x = [[None if gone is None else v for gone, v in zip(x[2], y)] for y in x]
    return *x, o.minus(x[0], x[2])


def turned(runs, d, arm, cell):
    """FedRolex over whole rotations: (left in rounds 129-192, rounds 33-96 minus 129-192)"""
    left = o.damages(runs, d, *arm, cell, g.ROTATION)
    return left, o.minus([None if v is None else u for u, v in zip(o.damages(runs, d, *arm, cell, c.WHOLE), left)], left)


def outcome(stop, left):
    """None (collapsed) or one of WORDS."""
    return None if None in (stop, left) else 'not hit' if max(stop, left) < 5 else 'recovered' if left < 5 else 'partly' if left < 10 else 'not recovered'


def run_outcomes(runs, d, arm, cell, relative=False, size=None):
    """One outcome per seed, for the mean of the sizes or for one size."""
    _, stop, left, _ = phases(runs, d, arm, cell, relative, r.SIZES if size is None else (size,))
    return [outcome(*v) for v in zip(stop, left)]


def fully(runs, d, arm, cell):
    """One value per seed: None collapsed, 'not hit' if no size was hit in points, else True if every size that was hit has recovered in points and in percent."""
    x = [[run_outcomes(runs, d, arm, cell, v, z) for v in ((False,) if b.targeted(cell) else (False, True))] for z in r.SIZES]
    out = []
    for i in range(len(r.SEEDS)):
        y = [[v[i] for v in one] for one in x]
        out.append(None if y[0][0] is None else 'not hit' if all(v[0] == 'not hit' for v in y) else all(set(v) <= {'recovered', 'not hit'} for v in y))
    return out


def fate(runs, d, arm, cells=SIGN, window=q.STOP):
    """{bin: [points left of every finished size model that had this macro-F1 at the stop]}"""
    x = [(key, v[2]) for key, v in q.size_models(runs, cells, (arm[0],), (arm[1],), (d,)) if v]
    x = [(runs.level(*key, window, by_evasion=False), v) for key, v in x]
    return {one: [v for level, v in x if one[0] <= level < one[1]] for one in BINS}


def early_clean(runs, d, arm, cell):
    """Damage in rounds 161-192 if it were measured against the clean score of rounds 65-96 (wrong on purpose)."""
    out = []
    for s in r.SEEDS:
        x = [(runs.level(d, s, *arm, 'clean', z, r.IMPACT, by_evasion=False), runs.level(d, s, *arm, cell, z, b.RESIDUAL, by_evasion=False)) for z in r.SIZES]
        out.append(None if any(None in v for v in x) else st.fmean(u - v for u, v in x))
    return out


def left_contrast(runs, d, cell, upper, m, lower, base, sizes=r.SIZES):
    """(points, percent or None, FedRolex over 129-192 or None, claim) of what is left, upper minus lower."""
    x = lambda **how: o.minus(*(o.damages(runs, d, condition, method, cell, how.get('window', b.RESIDUAL), sizes=sizes, relative=how.get('relative', False)) for condition, method in ((upper, m), (lower, base))))
    points, percent, whole = x(), None if b.targeted(cell) else x(relative=True), x(window=g.ROTATION) if 'FedRolex' in (m, base) else None
    return points, percent, whole, g.claim(points, percent, whole)


def scores(runs, d, arm, cell, window, size=None):
    """Mean macro-F1 of a cell over the seeds that finished, in one window."""
    x = [[runs.level(d, s, *arm, cell, z, window, by_evasion=False) for z in (r.SIZES if size is None else (size,))] for s in r.SEEDS]
    x = [st.fmean(v) for v in x if None not in v]
    return st.fmean(x) if x else None


# ---------------------------------------------------------------- Markdown

def low(v):
    return '-' if v is None else h.low(v)


def short(x):
    """Mean of the finished seeds, bold if clear."""
    got = [v for v in x if v is not None]
    return '-' if not got else c.bold(x) if len(got) == 5 else f'{st.fmean(got):+.1f} (n = {len(got)})'


def count(x):
    """'recovered / partly / not recovered', and what stands apart."""
    got = [v for v in x if v is not None]
    out = ' / '.join(str(got.count(v)) for v in WORDS[1:])
    return out + (f'; not hit {got.count(WORDS[0])}' if WORDS[0] in got else '') + (f'; collapsed {x.count(None)}' if None in x else '')


def head(first, columns, right=True):
    columns = list(columns)
    names = [*first, *columns]
    return ['| ' + ' | '.join(names) + ' |', '|' + '---|' * len(first) + ('---:|' if right else '---|') * len(columns)]


def name(cell):
    return t.named(cell) + (', rate' if b.targeted(cell) else '')


def page(runs):
    """Tables for docs/results/IMAGES.md: {name: lines}. Call inside windows() and image_base.images()."""
    out, cells = {}, [(x, d) for x in b.CELLS for d in r.DATASETS]
    lines = head(('Dataset', 'Condition, method'), ('Rounds 1-32', '33-64', '65-96', '161-192'))
    for d in r.DATASETS:
        for arm in ARMS:
            lines.append(f'| {b.NAMES[d]} | {a.label(arm)} | ' + ' | '.join(f"{scores(runs, d, arm, 'clean', w):.1f}" for w in (*o.THIRDS, b.RESIDUAL)) + ' |')
    out['clean'] = lines
    for title, relative in (('level', False), ('level in percent', True)):
        lines = head(('Attack', 'Dataset'), map(a.label, FEW))
        for cell, d in cells:
            if not (relative and b.targeted(cell)):
                row = [[[v for v in o.damages(runs, d, *arm, cell, w, relative=relative) if v is not None] for w in o.THIRDS] for arm in FEW]
                lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(' / '.join(f'{st.fmean(v):.1f}' for v in x) + (f' (n = {len(x[2])})' if len(x[2]) < 5 else '') for x in row) + ' |')
        out[title] = lines
    pairs = [('HS - HOM', 'FedAvg', 'HS', 'HOMO'), *((f'HSM - HS, {m}', m, 'HSM', 'HS') for m in r.MIXED), ('HM - HOM, ClusterFedAvg', 'ClusterFedAvg', 'HM', 'HOMO')]
    for title, chosen in (('growth sign flip', SIGN), ('growth others', ('label_random-30', 'gaussian-30', 'label_targeted-30'))):
        lines = head(('Attack', 'Dataset', 'Difference'), ('Rounds 1-32', 'Rounds 33-64', 'Rounds 65-96', 'Growth'), False)
        for cell in chosen:
            for d in r.DATASETS:
                for label, m, upper, lower in pairs:
                    lines.append(f'| {name(cell)} | {b.NAMES[d]} | {label} | ' + ' | '.join(g.cell_text(x, y, None, word) for x, y, word in growth(runs, d, cell, m, upper, lower)) + ' |')
        out[title] = lines
    lines = head(('Sign flip', 'Dataset'), ('HS - HOM clear from rounds 1-32', 'HSM - HS (ClusterFedAvg) grows'))
    for cell in SIGN:
        for d in r.DATASETS:
            lines.append(f"| {cell[10:]} % | {b.NAMES[d]} | " + ' | '.join('yes' if v else 'no' for v in message(runs, d, cell)) + ' |')
    out['message'] = lines
    for limit in o.LIMITS:
        lines = head(('Attack', 'Dataset'), map(a.label, FEW))
        for cell in SHOWN:
            for d in r.DATASETS:
                lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(' '.join(str(o.onset(runs, d, s, *arm, cell, limit) or '-') for s in r.SEEDS) for arm in FEW) + ' |')
        out[f'onset {limit}'] = lines
    lines = head(('Attack', 'Dataset'), map(a.label, FEW))
    for cell in ('clean', *SHOWN):
        for d in r.DATASETS:
            lines.append(f"| {'No attack' if cell == 'clean' else name(cell)} | {b.NAMES[d]} | " + ' | '.join(short(o.learning(runs, d, *arm, cell)) for arm in FEW) + ' |')
    out['own score'] = lines
    lines = head(('Sign flip', 'Dataset', 'Condition, method'), (z.title() for z in r.SIZES))
    for cell in SIGN:
        for d in r.DATASETS:
            for arm in (('HS', 'FedAvg'), ALONE):
                lines.append(f'| {cell[10:]} % | {b.NAMES[d]} | {a.label(arm)} | ' + ' | '.join(' / '.join(f'{st.fmean(v for v in o.damages(runs, d, *arm, cell, w, sizes=(z,)) if v is not None):.1f}' for w in o.THIRDS) for z in r.SIZES) + ' |')
    out['sizes over time'] = lines

    lines = head(('Attack', 'Dataset', 'Condition, method'), ('At the stop, 89-96', 'Left, 161-192', 'Left, % of clean', 'Recovery I - L', 'Macro-F1: attacked / clean, 161-192', 'Collapsed'), False)
    for cell in SIGN:
        for d in r.DATASETS:
            for arm in ARMS:
                x, y = phases(runs, d, arm, cell), phases(runs, d, arm, cell, True)
                whole = turned(runs, d, arm, cell) if arm[1] == 'FedRolex' else (None, None)
                lines.append(f'| {name(cell)} | {b.NAMES[d]} | {a.label(arm)} | ' + ' | '.join(g.cell_text(v, None, z, '-', w) for v, z, w in ((x[1], None, ''), (x[2], whole[0], '129-192'))) + f' | {g.cell_text(y[2], None, None, "-")} | '
                             + g.cell_text(x[3], None, whole[1], '-', 'whole rotations') + f" | {low(scores(runs, d, arm, cell, b.RESIDUAL))} / {scores(runs, d, arm, 'clean', b.RESIDUAL):.1f} | {x[2].count(None)} of 5 |")
    out['left sign flip'] = lines
    lines = head(('Attack', 'Dataset'), map(a.label, ARMS))
    for cell, d in cells:
        row = [(phases(runs, d, arm, cell)[2], None if b.targeted(cell) else phases(runs, d, arm, cell, True)[2]) for arm in ARMS]
        lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(short(x) + ('' if y is None else f'<br>{short(y)} %') for x, y in row) + ' |')
    out['left all'] = lines
    for title, relative in (('outcomes in points', False), ('outcomes in percent', True)):
        lines = head(('Attack', 'Dataset'), map(a.label, ARMS))
        for cell, d in cells:
            if not (relative and b.targeted(cell)):
                lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(count(run_outcomes(runs, d, arm, cell, relative)) for arm in ARMS) + ' |')
        out[title] = lines
    lines = head(('Attack', 'Dataset'), map(a.label, ARMS))
    for cell, d in cells:
        row = []
        for arm in ARMS:
            x = fully(runs, d, arm, cell)
            hit = [v for v in x if v in (True, False)]
            row.append(f'{sum(hit)} of {len(hit)}' + (f'; collapsed {x.count(None)}' if None in x else ''))
        lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(row) + ' |')
    out['fully recovered'] = lines
    lines = head(('Attack', 'Dataset', 'Condition, method'), (z.title() for z in r.SIZES), False)
    for cell in SIGN:
        for d in r.DATASETS:
            for arm in ARMS[6:]:
                row = []
                for z in r.SIZES:
                    x, y = (phases(runs, d, arm, cell, v, (z,))[2] for v in (False, True))
                    row.append(f"{short(x)}, {short(y)} %, left with {low(scores(runs, d, arm, cell, b.RESIDUAL, z))}<br>{k.seeds(x)}<br>{count(run_outcomes(runs, d, arm, cell, False, z))}")
                lines.append(f'| {name(cell)} | {b.NAMES[d]} | {a.label(arm)} | ' + ' | '.join(row) + ' |')
    out['sizes left'] = lines
    lines = head(('Sign flip 10 to 30 %', 'Dataset'), ('Finished size models', 'Of collapsed runs', *(f'>= {v}' for v in q.LOST)))
    for condition in ('HOMO', 'HM', 'HS', 'HSM'):
        for d in r.DATASETS:
            x = q.size_models(runs, SIGN, (condition,), datasets=(d,))
            gone = sum(v is None for _, v in x)
            lines.append(f"| {condition.replace('HOMO', 'HOM')} | {b.NAMES[d]} | {len(x) - gone} | {gone} | " + ' | '.join(str(q.lost(x, v)) for v in q.LOST) + ' |')
    for m in (*r.MIXED, *q.SERVER):
        for d in r.DATASETS:
            x = q.size_models(runs, SIGN, ('HSM',), (m,), (d,))
            gone = sum(v is None for _, v in x)
            lines.append(f"| {a.label(('HSM', m))} | {b.NAMES[d]} | {len(x) - gone} | {gone} | " + ' | '.join(str(q.lost(x, v)) for v in q.LOST) + ' |')
    out['size models'] = lines
    lines = head(('Attack', 'Dataset', 'Difference in what is left'), ('Points, seeds, percent',), False)
    for cell in SIGN:
        for d in r.DATASETS:
            for label, *pair in LATER:
                x, y, z, word = left_contrast(runs, d, cell, *pair)
                lines.append(f"| {name(cell)} | {b.NAMES[d]} | {label.replace('DCFL-S4', 'DC-FL')} | {g.cell_text(x, y, z, word, '129-192')} |")
    out['left contrasts'] = lines
    lines = head(('Difference in what is left, claims (more, less) of complete',), (name(x) for x in b.CELLS))
    for label, *pair in LATER:
        row = []
        for cell in b.CELLS:
            x = [left_contrast(runs, d, cell, *pair) for d in r.DATASETS]
            row.append(', '.join(f"{b.NAMES[d]} {'-' if v[3] in ('-', 'collapsed runs') or v[3].startswith('no') else 'more' if st.fmean(v[0]) > 0 else 'less'}{'' if None in v[0] else f' {st.fmean(v[0]):+.1f}'}" for d, v in zip(r.DATASETS, x)))
        lines.append(f"| {label.replace('DCFL-S4', 'DC-FL')} | " + ' | '.join(row) + ' |')
    out['left claims'] = lines
    lines = head(('Sign flip', 'Dataset'), (z.title() for z in r.SIZES), False)
    for cell in SIGN:
        for d in r.DATASETS:
            row = [left_contrast(runs, d, cell, 'HSM', 'ClusterFedAvg', 'HS', 'FedAvg', (z,)) for z in r.SIZES]
            lines.append(f'| {cell[10:]} % | {b.NAMES[d]} | ' + ' | '.join(g.cell_text(*v) for v in row) + ' |')
    out['separation per size'] = lines
    lines = head(('Dataset', 'Measure'), ('HSM ClusterFedAvg, 20 %', 'HS FedAvg, 30 %', 'Difference'), False)
    for d in r.DATASETS:
        for i, title in ((1, 'at the stop'), (2, 'left')):
            for relative in (False, True):
                x, y = phases(runs, d, ALONE, 'sign_flip-20', relative)[i], phases(runs, d, ('HS', 'FedAvg'), 'sign_flip-30', relative)[i]
                lines.append(f"| {b.NAMES[d]} | {title}, {'percent' if relative else 'points'} | {g.cell_text(x, None, None, '-')} | {g.cell_text(y, None, None, '-')} | {g.cell_text(o.minus(x, y), None, None, '-')} |")
    out['similar damage'] = lines
    for limit in q.LIMITS:
        lines = head(('Attack', 'Dataset'), map(a.label, FEW))
        for cell in SHOWN:
            for d in r.DATASETS:
                lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(' '.join('>96' if v is None else str(v) for v in (q.rounds_needed(runs, d, s, *arm, cell, limit) for s in r.SEEDS)) for arm in FEW) + ' |')
        out[f'time {limit}'] = lines
    lines = head(('Runs that were hit (mean of the sizes), sign flip 10 to 30 %',), ('Below 5 points against the clean run in the same rounds', 'Below 5 points against the clean score of rounds 65-96'))
    for condition in ('HOMO', 'HM', 'HS', 'HSM'):
        good, wrong = [], []
        for cell in SIGN:
            for d in r.DATASETS:
                for arm in (v for v in ARMS if v[0] == condition):
                    _, stop, left, _ = phases(runs, d, arm, cell)
                    for u, v, x in zip(stop, left, early_clean(runs, d, arm, cell)):
                        if None not in (u, v, x) and u >= 5:
                            good.append(v < 5), wrong.append(x < 5)
        lines.append(f"| {condition.replace('HOMO', 'HOM')} | {sum(good)} of {len(good)} | {sum(wrong)} of {len(wrong)} |")
    out['same rounds'] = lines
    lines = head(('Sign flip', 'Dataset', 'Condition, method'), ('Runs with 10 points or more left', 'Size models with 10 or more left', 'Size models that lost 50 or more'))
    for cell in SIGN:
        for d in r.DATASETS:
            for arm in (('HS', 'FedAvg'), ALONE):
                gone, much, _, _ = q.outcomes(runs, (cell,), arm[0], (arm[1],), (d,))
                x = q.size_models(runs, (cell,), (arm[0],), (arm[1],), (d,))
                n = sum(v is not None for _, v in x)
                lines.append(f"| {cell[10:]} % | {b.NAMES[d]} | {a.label(arm)} | {much} of {5 - gone}{f', {gone} collapsed' if gone else ''} | {q.lost(x, 10)} of {n} | {q.lost(x, 50)} of {n} |")
    out['like with like'] = lines
    lines = head(('Runs with 10 points or more left', 'Dataset'), ('HOM (one method)', 'HM (five methods)', 'HS (one method)', 'HSM (five methods)'))
    for cell, d in cells:
        row = [q.outcomes(runs, (cell,), v, [m for x, m in ARMS if x == v], (d,)) for v in ('HOMO', 'HM', 'HS', 'HSM')]
        lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(f"{v[1]} of {sum(v[1:])}{f', {v[0]} collapsed' if v[0] else ''}" for v in row) + ' |')
    out['ten left'] = lines
    lines = head(('Macro-F1 of the size model at the stop: below 5 left / 5 to 10 / 10 or more', 'Dataset'), (f"{lo} to {hi} %" if hi < 100 else f'{lo} % and more' for lo, hi in BINS))
    for arm in (('HS', 'FedAvg'), *(('HSM', m) for m in (*r.MIXED, *q.SERVER))):
        for d in r.DATASETS:
            lines.append(f'| {a.label(arm)} | {b.NAMES[d]} | ' + ' | '.join(f'{sum(v < 5 for v in x)} / {sum(5 <= v < 10 for v in x)} / {sum(v >= 10 for v in x)}' if x else '-' for x in fate(runs, d, arm).values()) + ' |')
    out['fate'] = lines
    lines = head(('Size models that recover (below 5 points left), of all in the group', 'Score at the stop from'), ('Below 10 %', '10 to 20 %', '20 % and more'))
    for arm in (('HS', 'FedAvg'), ALONE):
        for title, window in (('rounds 89-96', q.STOP), ('rounds 93-96', range(93, 97)), ('round 96 alone', range(96, 97))):
            x = [fate(runs, d, arm, window=window) for d in r.DATASETS]
            y = [[v for one in x for v in one[BINS[0]] + one[BINS[1]]], *([v for one in x for v in one[k_]] for k_ in BINS[2:])]
            lines.append(f'| {a.label(arm)} | {title} | ' + ' | '.join(f'{sum(v < 5 for v in u)} of {len(u)}' for u in y) + ' |')
    out['fate check'] = lines
    lines = head(('Attack', 'Dataset'), map(a.label, FEW))
    for cell in SHOWN:
        for d in r.DATASETS:
            row = []
            for arm in FEW:
                x = [[v for v in o.damages(runs, d, *arm, cell, w) if v is not None] for w in (q.STOP, range(97, 129), range(129, 161), b.RESIDUAL)]
                row.append(' / '.join(f'{st.fmean(v):.1f}' for v in x) + (f' (n = {len(x[3])})' if len(x[3]) < 5 else ''))
            lines.append(f'| {name(cell)} | {b.NAMES[d]} | ' + ' | '.join(row) + ' |')
    out['course after the stop'] = lines
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip'
    with b.images(path) as runs, windows():
        for title, lines in page(runs).items():
            print(f'\n## {title}')
            print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
