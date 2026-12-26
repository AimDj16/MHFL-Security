"""Images, Block 6: which attack works where (D1), what the targeted flip moves (D2), and the attackers' share of the source class (D4). Exploratory.

  python image_attacks.py [img-results.zip]              default: MHFL-IMAGE-ANALYSIS in the user folder

Definitions, written and pushed before this tool was run on the results.
Known before: the damage of every arm as a mean (Block 2), all contrasts between conditions and methods, also of the source-to-target rate (Blocks 1, 3 and 5),
   and the seven unstable clean models (Block 2). Not known: which damage is clear against the own clean run, the recall of the source class, where its lost
   images go, quiet runs, every value without the unstable models, and everything about the attackers' share of the source class.
D3 (boosted flip) stays open until the new file is there. Nothing here reads a boosted run.

D1. Damage = attacked run against its own clean run, rounds 65-96. An attack "works" in an arm (condition and method) if the damage is clear: above zero in all
   five seeds and the interval excludes zero. FedRolex: also in rounds 33-96. Otherwise "no clear direction", never "no effect". An arm with a collapsed run
   gets no verdict and is counted apart. Counted per condition over both datasets: HOM and HS one arm each, HM and HSM five.
   Strongest attack: per run the largest macro-F1 damage among random flip, sign flip and Gaussian noise at 30 %. A collapsed run counts as the largest loss.
   The targeted flip is not in this comparison, because its measure is another one. Below 15 % macro-F1 under attack the score is shown.
D2. Targeted flip, 30 %. Per run and size, then mean of the sizes: rise of the source-to-target rate (registered measure), fall of the source recall, macro-F1 damage.
   Where do the lost source images go? Sum of the rises over the sum of the falls in recall, over the seeds. Only where the mean fall is at least 5 points.
   Macro-F1 damage in two parts, from recall and precision per class (32 rounds taken together): source and target class, and the other eight.
   Quiet run: IDS asked for a rise of at least 10 points, macro-F1 damage below 5 and false alarms below 5. Images have no false alarms, so only the first two
   are left. This is a weaker condition, and the counts are not comparable with IDS. The other IDS limits are shown too: 5 / 5, 20 / 5, 10 / 10.
   No detector was tested. "Quiet" only means little change in macro-F1.
Second value without the seven unstable clean models (source called target in at least half of the cases without attack; there the rate can hardly rise).
   The size model is left out in that seed, in both arms of a contrast, so that the same sizes are compared. Five seeds stay. The first value always stays.
   Also shown: the remaining seeds when the whole seed is left out. No interval then, because it needs five.
D4. Attackers' share = rows of the source class that the attackers hold, of all rows of this class. HS and the shared methods: all 30 clients.
   ClusterFedAvg: the ten clients of each size, because only they train that model. That gives 15 groups per dataset.
   Shown: share and rise per seed (FedAvg in HS), share and rise per group, rank correlation (as in ids_score), and in how many of five seeds the group with
   the largest share also has the largest rise, and the smallest share the smallest rise. No verdict from a correlation, and no significance test.
   A group whose attackers hold no source row must have a rise of exactly 0 (Block 1). This is arithmetic, not a result.
   IDS measured this for the boosted flip only.
Added after the first run (exploratory):
   Does the flip reach a size without a flipped source label of its own? The groups whose attackers hold no source row are the same under every method. Attacked
   and clean run differ only in these labels. So any rise in such a size came to it through the shared parts or the server. ClusterFedAvg is the check: exactly 0.
   The targeted flip changes labels of the source class only, so an attacker without a source row sends an honest update.
   Shares below 1 % are shown with one decimal, because 0.4 % is not 0. The lowest and the highest size per run for the targeted flip,
   with and without unstable models. The rank correlation without the groups that are 0 by arithmetic.
Added after Block 6 was read (owner, 26 December, after seeing the result of the six groups):
   Drift. Two runs that share information drift apart by chance, so a rise alone does not show that the attack's aim arrived. For every group and method the rise is
   compared with the largest absolute change of recall among the eight classes that the attack does not touch (same size model, same run, rounds 65-96).
   "Stands out" = the rise is larger than that. This is a comparison with one number per group, not a test.
   Same split. CIFAR-10 and Fashion-MNIST by class position: size and attacker level of every client, and the part of each class that every client holds.
"""
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import ids_full as f
import ids_rounds as r
import ids_score as s
import image_base as b
import image_clean as c
import image_core as k
import image_share as h
import image_trust as t

FLIP = 'label_targeted-30'
THREE = ('label_random-30', 'sign_flip-30', 'gaussian-30')
ARMS = s.CONFIGS
LIMITS = ((10, 5), (5, 5), (20, 5), (10, 10))                              # rise at least, macro-F1 damage below. IDS limits without the false alarms
TARGET = {'cifar10': 'truck', 'fashion-mnist': 'Coat'}
WHERE = {'HOMO': 'IID', 'HM': 'IID', 'HS': 'non-IID', 'HSM': 'non-IID'}
CLASSES = {'cifar10': ('airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck'),
           'fashion-mnist': ('T-shirt/top', 'Trouser', 'Pullover', 'Dress', 'Coat', 'Sandal', 'Shirt', 'Sneaker', 'Bag', 'Ankle boot')}
NAMES = ('rate before', 'rate', 'rise', 'recall before', 'fall', 'damage', 'two classes', 'other eight')


def label(arm):
    return c.label(*arm).replace('DCFL-S4', 'DC-FL')


# ---------------------------------------------------------------- D1

def works(runs, d, arm, cell, macro=False):
    """(five damages, over 33-96 for FedRolex, word). macro: macro-F1 also for the targeted flip."""
    def damage(window):
        if not macro:
            return [runs.damage(d, q, *arm, cell, window) for q in r.SEEDS]
        x = [[runs.level(d, q, *arm, w, z, window, by_evasion=False) for z in r.SIZES] for q in r.SEEDS for w in ('clean', cell)]
        return [None if None in x[2 * i] + x[2 * i + 1] else st.fmean(x[2 * i]) - st.fmean(x[2 * i + 1]) for i in range(5)]
    x, whole = damage(r.IMPACT), damage(c.WHOLE) if arm[1] == 'FedRolex' else None
    if None in x:
        return x, whole, 'collapsed runs'
    if r.verdict(x) not in f.CLEAR or (whole and not c.carries(x, whole)):
        return x, whole, 'no clear direction'
    return x, whole, 'works' if r.verdict(x) == 'MORE' else 'clearly better than clean'


def tally(runs, cell, macro=False):
    """{condition: Counter of the words}, both datasets"""
    out = {}
    for arm in ARMS:
        for d in r.DATASETS:
            out.setdefault(arm[0], Counter())[works(runs, d, arm, cell, macro)[2]] += 1
    return out


def strongest(runs, condition, d):
    """Counter: which of the three macro-F1 attacks at 30 % costs a run most."""
    n = Counter()
    for arm in (q for q in ARMS if q[0] == condition):
        for q in r.SEEDS:
            x = [runs.damage(d, q, *arm, cell) for cell in THREE]
            x = [float('inf') if v is None else v for v in x]
            n[THREE[x.index(max(x))]] += 1
    return n


# ---------------------------------------------------------------- D2

def f1(tables, d, q, arm, cell, z):
    """{class: F1} from recall and precision, rounds 65-96 taken together"""
    got = tables.classes[d, q, arm[0], f'FedAvg-{z.title()}' if arm[1] == 'FedAvg' else arm[1], cell, z, 'impact']
    return {name: 2 * a * p / (a + p) if a + p else 0. for name, (a, p) in got.items()}


def model(runs, tables, d, q, arm, z, cell=FLIP):
    """The eight values NAMES of one size model."""
    rate, before = (runs.level(d, q, *arm, w, z, by_evasion=True) for w in (cell, 'clean'))
    recall, had = (t.own_level(tables, d, q, *arm, w, z, column='sr') for w in (cell, 'clean'))
    score, start = (runs.level(d, q, *arm, w, z, by_evasion=False) for w in (cell, 'clean'))
    x, y = f1(tables, d, q, arm, 'clean', z), f1(tables, d, q, arm, cell, z)
    pair = (t.SOURCE[d], TARGET[d])
    return before, rate, rate - before, had, had - recall, start - score, sum(x[n] - y[n] for n in pair) / len(x), sum(x[n] - y[n] for n in x if n not in pair) / len(x)


def kept(unstable, d, q, arms):
    """Sizes that are stable in every arm of this seed."""
    return tuple(z for z in r.SIZES if not any((d, q, *arm, z) in unstable for arm in arms))


def arm_values(runs, tables, d, arm, unstable=()):
    """{name: five values, mean of the (stable) sizes}"""
    rows = []
    for q in r.SEEDS:
        x = [model(runs, tables, d, q, arm, z) for z in kept(unstable, d, q, [arm])]
        rows.append([st.fmean(v) for v in zip(*x)])
    return dict(zip(NAMES, map(list, zip(*rows))))


def goes(x):
    """Percent of the lost source images that are called the target. None: the recall falls by less than 5 points."""
    return 100 * sum(x['rise']) / sum(x['fall']) if st.fmean(x['fall']) >= 5 else None


def quiet(x, limits=LIMITS[0]):
    return sum(u >= limits[0] and v < limits[1] for u, v in zip(x['rise'], x['damage']))


def contrast(runs, d, terms, unstable=(), window=r.IMPACT):
    """Rise of the rate, five differences. The same sizes in every arm."""
    out = []
    for q in r.SEEDS:
        z = kept(unstable, d, q, terms)
        out.append(sum(w * runs.damage(d, q, *arm, FLIP, window, z) for arm, w in terms.items()))
    return out


def touched(unstable, d, terms):
    """Seeds in which an arm has an unstable model."""
    return [q for q in r.SEEDS if kept(unstable, d, q, terms) != r.SIZES]


# ---------------------------------------------------------------- D4

def share(tables, d, q, condition, size=None):
    """Percent of the source rows that the attackers hold, of all 30 clients or of the ten of one size."""
    own, every = t.owned(tables, d, q, WHERE[condition], 30, size, t.SOURCE[d])
    return 100 * own / every if every else 0.


def correlation(x, y):
    return st.correlation(s.ranks(x), s.ranks(y)) if len(set(x)) > 1 and len(set(y)) > 1 else None


def empty(tables, d):
    """[(seed, size)] of the groups in HSM whose attackers hold no row of the source class"""
    return [(q, z) for q in r.SEEDS for z in r.SIZES if t.owned(tables, d, q, 'non-IID', 30, z, t.SOURCE[d])[0] == 0]


def drift(runs, tables, d, q, arm, z):
    """(rise of the rate, largest absolute change of recall among the eight untouched classes, that class)"""
    x, y = (tables.classes[d, q, *arm, cell, z, 'impact'] for cell in ('clean', FLIP))
    change = {n: abs(y[n][0] - x[n][0]) for n in x if n not in (t.SOURCE[d], TARGET[d])}
    most = max(change, key=change.get)
    return runs.damage(d, q, *arm, FLIP, sizes=(z,)), change[most], most


def same_split(tables):
    """Largest difference between the two datasets, by class position: (clients with another size or attacker level, points of a class held by a client,
    points of a client's rows in a class, points of a class held by the attackers of a size)"""
    other, held, inside, attackers = 0, 0., 0., 0.
    for q in r.SEEDS:
        for split in ('IID', 'non-IID'):
            tab = []
            for d in b.DATASETS:
                rows, names = tables.held[d, q, split], CLASSES[d]
                n = {(i, names.index(c)): v for i, _, _, c, v in rows}
                tab.append((n, {i: (z, level) for i, z, level, _, _ in rows}))
            other += sum(tab[0][1][i] != tab[1][1][i] for i in tab[0][1])
            total = [[sum(v for (_, k), v in n.items() if k == j) for j in range(10)] for n, _ in tab]
            size = [{i: sum(v for (k, _), v in n.items() if k == i) for i in who} for n, who in tab]
            for key in tab[0][0]:
                held = max(held, abs(100 * tab[0][0][key] / total[0][key[1]] - 100 * tab[1][0][key] / total[1][key[1]]))
                inside = max(inside, abs(100 * tab[0][0][key] / size[0][key[0]] - 100 * tab[1][0][key] / size[1][key[0]]))
            for z in r.SIZES:
                for j in range(10):
                    x = [100 * sum(v for (i, k), v in n.items() if k == j and who[i][0] == z and who[i][1] <= 30) / total[m][j] for m, (n, who) in enumerate(tab)]
                    attackers = max(attackers, abs(x[0] - x[1]))
    return other, held, inside, attackers


def part_of(v):
    return f'{v:.1f} %' if 0 < v < 1 else f'{v:.0f} %'


def signed(v):
    return '-' if v is None else f'{v:+.2f}'


def groups(runs, tables, d, unstable=()):
    """[(seed, size, share in the group, rise, rate without attack)] of ClusterFedAvg in HSM"""
    arm = ('HSM', 'ClusterFedAvg')
    return [(q, z, share(tables, d, q, 'HSM', z), runs.damage(d, q, *arm, FLIP, sizes=(z,)), runs.level(d, q, *arm, 'clean', z, by_evasion=True))
            for q in r.SEEDS for z in r.SIZES if (d, q, *arm, z) not in unstable]


def order(rows):
    """(seeds in which the largest share has the largest rise, seeds in which the smallest share has the smallest rise)"""
    big = small = 0
    for q in r.SEEDS:
        x = [v for v in rows if v[0] == q]
        big += max(x, key=lambda v: v[2])[3] == max(v[3] for v in x)
        small += min(x, key=lambda v: v[2])[3] == min(v[3] for v in x)
    return big, small


# ---------------------------------------------------------------- Markdown

def five(x, digits=1):
    return ' '.join('-' if v is None else f'{v:+.{digits}f}' for v in x)


def page(runs, tables):
    """Tables for docs/results/IMAGES.md: {name: lines}"""
    unstable = {q[:5] for q in c.unstable(runs)}
    out = {}
    lines = ['| Attack | Dataset | ' + ' | '.join(map(label, ARMS)) + ' |', '|---|---|' + '---:|' * len(ARMS)]
    for cell, macro, name in [(q, False, t.named(q)) for q in b.CELLS if q != FLIP] + [(FLIP, False, 'Targeted flip 30 %, rate'), (FLIP, True, 'Targeted flip 30 %, macro-F1')]:
        for d in r.DATASETS:
            row = f'| {name} | {b.NAMES[d]} |'
            for arm in ARMS:
                x, _, word = works(runs, d, arm, cell, macro)
                got, left = [v for v in x if v is not None], k.level(runs, d, *arm, cell)
                row += (f' **{st.fmean(x):+.1f}** {t.grade(x)}' if word in ('works', 'clearly better than clean') else f' {st.fmean(got):+.1f}' + (f' (n = {len(got)})' if len(got) < 5 else '')) + (f', leaves **{left:.1f}**' if left < t.FLOOR else '') + ' |'
            lines.append(row)
    out['works'] = lines
    lines = ['| Attack | HOM, 2 arms | HM, 10 arms | HS, 2 arms | HSM, 10 arms |', '|---|---:|---:|---:|---:|']
    for cell, macro, name in [(q, False, t.named(q)) for q in b.CELLS if q != FLIP] + [(FLIP, False, 'Targeted flip 30 %, rate'), (FLIP, True, 'Targeted flip 30 %, macro-F1')]:
        n = tally(runs, cell, macro)
        lines.append(f'| {name} | ' + ' | '.join(f"{n[w]['works']}" + (f", {n[w]['collapsed runs']} with collapsed runs" if n[w]['collapsed runs'] else '') + (f", {n[w]['clearly better than clean']} better than clean" if n[w]['clearly better than clean'] else '')
                                                 for w in ('HOMO', 'HM', 'HS', 'HSM')) + ' |')
    out['tally'] = lines
    lines = ['| Dataset | Condition | Runs | Random flip | Sign flip | Gaussian noise |', '|---|---|---:|---:|---:|---:|']
    for d in r.DATASETS:
        for condition in ('HOMO', 'HM', 'HS', 'HSM'):
            n = strongest(runs, condition, d)
            lines.append(f"| {b.NAMES[d]} | {'HOM' if condition == 'HOMO' else condition} | {sum(n.values())} | " + ' | '.join(str(n[q]) for q in THREE) + ' |')
    out['strongest'] = lines
    lines = ['| Dataset | Condition, method | Rate without attack | Rate under attack | Rise of the rate | Without unstable models | Fall of the source recall | Of the lost source images, called target | Macro-F1 damage | From source and target / from the other eight | Quiet runs |',
             '|---|---|---:|---:|---|---|---|---:|---|---:|---:|']
    for d in r.DATASETS:
        for arm in ARMS:
            x = arm_values(runs, tables, d, arm)
            y = arm_values(runs, tables, d, arm, unstable) if touched(unstable, d, [arm]) else None
            whole = works(runs, d, arm, FLIP)[1]
            to = goes(x)
            lines.append(f"| {b.NAMES[d]} | {label(arm)} | {st.fmean(x['rate before']):.1f} | {st.fmean(x['rate']):.1f} | {k.cellof(x['rise'], whole)}<br>{five(x['rise'])} | "
                         + (f"{k.cellof(y['rise'])}<br>{five(y['rise'])}" if y else '-') + f" | {k.cellof(x['fall'])} | " + ('-' if to is None else f'{to:.0f} %')
                         + f" | {k.cellof(x['damage'])}<br>{five(x['damage'])} | {st.fmean(x['two classes']):+.1f} / {st.fmean(x['other eight']):+.1f} | {quiet(x)} of 5 |")
    out['targeted'] = lines
    lines = ['| Quiet: rise at least / macro-F1 damage below | ' + ' | '.join(f'{b.NAMES[d]}, {w}' for d in r.DATASETS for w in ('HOM, 5 runs', 'HM, 25', 'HS, 5', 'HSM, 25')) + ' |', '|---|' + '---:|' * 8]
    for q in LIMITS:
        lines.append(f'| {q[0]} / {q[1]} | ' + ' | '.join(str(sum(quiet(arm_values(runs, tables, d, arm), q) for arm in ARMS if arm[0] == w)) for d in r.DATASETS for w in ('HOMO', 'HM', 'HS', 'HSM')) + ' |')
    out['quiet'] = lines
    lines = ['| Contrast, rise of the rate | Method | Dataset | Registered, all models | Without the unstable models, five seeds | Whole seed left out |', '|---|---|---|---|---|---|']
    for name, methods, make in f.CONTRASTS:
        for m in methods:
            for d in r.DATASETS:
                terms = make(m)
                seeds = touched(unstable, d, terms)
                x = contrast(runs, d, terms)
                first = k.cellof(x, contrast(runs, d, terms, window=c.WHOLE) if m == 'FedRolex' else None) + f'<br>{five(x)}'
                second, third = '-', '-'
                if seeds:
                    y = contrast(runs, d, terms, unstable)
                    second = k.cellof(y, contrast(runs, d, terms, unstable, c.WHOLE) if m == 'FedRolex' else None) + f'<br>{five(y)}'
                    third = f"{st.fmean(v for q, v in zip(r.SEEDS, x) if q not in seeds):+.1f}, without {' and '.join(map(str, seeds))}"
                lines.append(f"| {name.replace('HOMO', 'HOM').replace('combined', 'Both kinds minus their sum').replace('H2 HM', 'H2 HM, minus ClusterFedAvg').replace('H2 HSM', 'H2 HSM, minus ClusterFedAvg')} | {m.replace('DCFL-S4', 'DC-FL')} | {b.NAMES[d]} | {first} | {second} | {third} |")
    out['contrasts'] = lines
    lines = ['| Dataset | Seed | Share of the attackers, all clients | ' + ' | '.join(label(q) for q in ARMS if WHERE[q[0]] == 'non-IID') + ' |', '|---|---:|---:|' + '---:|' * 6]
    for d in r.DATASETS:
        for i in sorted(range(5), key=lambda i: share(tables, d, r.SEEDS[i], 'HS')):
            q = r.SEEDS[i]
            lines.append(f"| {b.NAMES[d]} | {q} | {share(tables, d, q, 'HS'):.0f} % | " + ' | '.join(f'{runs.damage(d, q, *arm, FLIP):+.1f}' for arm in ARMS if WHERE[arm[0]] == 'non-IID') + ' |')
    out['share per seed'] = lines
    lines = ['| Dataset | Seed | Small: share, rise | Medium: share, rise | Large: share, rise |', '|---|---:|---:|---:|---:|']
    for d in r.DATASETS:
        rows = groups(runs, tables, d)
        for q in r.SEEDS:
            lines.append(f'| {b.NAMES[d]} | {q} | ' + ' | '.join(f"{part_of(v[2])}, {v[3]:+.1f}{' (unstable)' if (d, q, 'HSM', 'ClusterFedAvg', v[1]) in unstable else ''}" for v in rows if v[0] == q) + ' |')
    out['share per group'] = lines
    lines = ['| Rank correlation of share and rise | CIFAR-10 | Fashion-MNIST |', '|---|---:|---:|']
    for arm in (q for q in ARMS if WHERE[q[0]] == 'non-IID'):
        lines.append(f'| {label(arm)}, five seeds, share of all clients | ' + ' | '.join(signed(correlation([share(tables, d, q, arm[0]) for q in r.SEEDS], [runs.damage(d, q, *arm, FLIP) for q in r.SEEDS])) for d in r.DATASETS) + ' |')
    for name, skip in (('15 groups', ()), ('without unstable models', unstable)):
        row = []
        for d in r.DATASETS:
            x = groups(runs, tables, d, skip)
            row.append(f'{signed(correlation([v[2] for v in x], [v[3] for v in x]))} (n = {len(x)})')
        lines.append(f'| ClusterFedAvg in HSM, {name}, share in the group | ' + ' | '.join(row) + ' |')
    row = []
    for d in r.DATASETS:
        x = [v for v in groups(runs, tables, d) if v[2]]
        row.append(f'{signed(correlation([v[2] for v in x], [v[3] for v in x]))} (n = {len(x)})')
    lines.append('| ClusterFedAvg in HSM, only groups with a share above 0 | ' + ' | '.join(row) + ' |')
    for i, name in enumerate(('largest share has the largest rise', 'smallest share has the smallest rise')):
        lines.append(f'| ClusterFedAvg in HSM, seeds in which the {name} | ' + ' | '.join(f'{order(groups(runs, tables, d))[i]} of 5' for d in r.DATASETS) + ' |')
    lines.append('| Groups whose attackers hold no source row, and their rises | ' + ' | '.join(f"{len(x)}: {sorted({v[3] for v in x})}" for d in r.DATASETS for x in [[v for v in groups(runs, tables, d) if v[2] == 0]]) + ' |')
    lines.append('| For comparison, IID (HOM): share, rise, mean of five seeds | ' + ' | '.join(f"{st.fmean(share(tables, d, q, 'HOMO') for q in r.SEEDS):.0f} %, {st.fmean(runs.damage(d, q, 'HOMO', 'FedAvg', FLIP) for q in r.SEEDS):+.1f}" for d in r.DATASETS) + ' |')
    out['correlation'] = lines
    shared = [('HSM', m) for m in ('ClusterFedAvg', 'HeteroFL', 'FedRolex', 'FedDF', 'DCFL-S4')]
    lines = ['| Dataset | Seed, size | Share of the attackers in all clients | ' + ' | '.join(label(q)[4:] for q in shared) + ' |', '|---|---|---:|' + '---:|' * 5]
    for d in r.DATASETS:
        for q, z in empty(tables, d):
            lines.append(f"| {b.NAMES[d]} | {q}, {z.title()} | {part_of(share(tables, d, q, 'HSM'))} | " + ' | '.join(
                f"{runs.damage(d, q, *arm, FLIP, sizes=(z,)):+.1f} (from {runs.level(d, q, *arm, 'clean', z, by_evasion=True):.0f}{', unstable' if (d, q, *arm, z) in unstable else ''})" for arm in shared) + ' |')
    out['empty groups'] = lines
    lines = ['| Dataset | Seed, size | ' + ' | '.join(f'{label(q)[4:]}: rise / drift' for q in shared[1:]) + ' |', '|---|---|' + '---:|' * 4]
    count = Counter()
    for d in r.DATASETS:
        for q, z in empty(tables, d):
            row = f'| {b.NAMES[d]} | {q}, {z.title()} |'
            for arm in shared[1:]:
                rise, most, name = drift(runs, tables, d, q, arm, z)
                count[arm] += rise > most
                row += f" {'**' if rise > most else ''}{rise:+.1f}{'**' if rise > most else ''} / {most:.1f} ({name}) |"
            lines.append(row)
    lines.append('| Rise larger than the drift | |' + ''.join(f' {count[q]} of {len(lines) - 2} |' for q in shared[1:]))
    out['drift'] = lines
    lines = ['| Rise of the size with the lowest / the highest rise, mean over the seeds; runs in which they differ by at least 20 points | CIFAR-10 | CIFAR-10, stable models only | Fashion-MNIST | Fashion-MNIST, stable models only |', '|---|---:|---:|---:|---:|']
    for arm in (q for q in ARMS if WHERE[q[0]] == 'non-IID'):
        row = []
        for d in r.DATASETS:
            for skip in ((), unstable):
                x = [[runs.damage(d, q, *arm, FLIP, sizes=(z,)) for z in kept(skip, d, q, [arm])] for q in r.SEEDS]
                row.append(f'{st.fmean(map(min, x)):+.1f} / {st.fmean(map(max, x)):+.1f}; {sum(max(v) - min(v) >= k.WIDE for v in x)} of 5')
        lines.append(f'| {label(arm)} | ' + ' | '.join(row) + ' |')
    out['gap'] = lines
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip'
    tables = t.Tables(path)
    with b.images(path) as runs:
        print('Unstable clean models:', *(f'{d} {q} {arm} {m} {z} {v:.1f} %' for d, q, arm, m, z, v in c.unstable(runs)), sep='\n  ')
        print('\nSame split on both datasets, by class position: clients with another size or attacker level, largest difference in points of', same_split(tables), '(class held by a client, client rows in a class, class held by the attackers of a size)')
        for name, lines in page(runs, tables).items():
            print(f'\n## {name}')
            print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
