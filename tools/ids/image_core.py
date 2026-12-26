"""Images, Block 3, the core: C2 (H1, main), C1, C3, C4, and why Gaussian noise hits ClusterFedAvg harder.

  python image_core.py [img-results.zip] [ids-clients.zip]      default: MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS in the user folder

Definitions, written and pushed before this tool was run. Known before: every damage contrast in points (registered summary, Block 1) and the
clean costs (Block 2). Not known: everything per size, the noise check, the clean score in C4, message 3 in percent on IDS.

For every contrast: damage in points (registered main measure), damage in percent of the clean macro-F1 (registered beside it), the same difference
of the clean scores, and both scores under attack. Counts and ranges are given apart for the two measures (owner, 26 December):
   macro-F1               random flip, sign flip, Gaussian noise
   source-to-target rate  targeted flip. Its macro-F1 stands beside it
C2  HM - HOM, three methods. Main: four attacks at 30 %. Registered secondary: random and sign flip at 10 and 20 %.
    Sizes: runs in which the damage of the best and the worst size differ by 20 points or more (IDS limit) are counted. There the mean is not
    reported alone: worst and best size, each per run.
C1  HS - HOM, FedAvg. C3  HSM - HS, three methods. Collapsed runs low and high as registered.
Message 3 (owner, 26 December): always four things for all four datasets, ClusterFedAvg HSM against FedAvg HS, sign flip: the gap without attack,
    the extra damage in points (main), the extra damage in percent of the clean score, both scores under attack. IDS from ids-clients.zip with the
    frozen code. The percent values for IDS are new and change no frozen number. On 5G-NIDD the version without UDPFlood and Benign is in 5G_PAIR_CHECK.md.
C4  (HSM - HS) - (HM - HOM), for the clean score, the damage and the score under attack. Score = clean - damage, so the three belong together.
    No room: the damage of HS plus the extra damage of HM over HOM is larger than the clean score of the HSM model. Then the two cannot add up,
    whatever the attack does, and "less than the sum" says nothing. Counted per seed.
FedRolex rule: 65-96 and 33-96, a claim only if clear in the same direction in both.

Gaussian noise as arithmetic. An attacker adds noise with standard deviation sigma = 64 x reference of its width to every parameter
(IMG-SIGMA-PER-WIDTH-v1). The average over n clients with m attackers then holds noise with variance m sigma^2 / n^2 per parameter:
   HOM FedAvg      m = 9, n = 30: 0.01 sigma^2         ClusterFedAvg   m = 3, n = 10: 0.03 sigma^2, three times the variance
   HeteroFL        parameters that all sizes hold: 9 attackers with three different sigmas over 30 clients; Medium and Large only: 6 over 20; Large only: 3 over 10
   A sign flip or a label flip pushes in the same direction for every attacker, so its weight in the average is m / n = 30 % in all of them.
 Test 1, does the noise arrive as calculated? Attacked and clean run are identical until the first average. So the squared length of the model that
   clients receive in round 2, attacked minus clean, must be about (number of parameters) x (variance). Ratio measured / calculated, near 1.
 Test 2, does the damage follow it? Order fixed here, before the damage per size was seen, from the calculated noise relative to HOM of the same size:
   ClusterFedAvg 3.0 in every size, so more damage than HOM in every size. HeteroFL Small about 0.5, so less than HOM; Medium about 1.1, no prediction;
   Large about 3.0, so more than HOM and like ClusterFedAvg. Counted over 2 datasets x 5 seeds. Refuted if a predicted order fails in most seeds.
 Test 3, does the noise pile up? Squared length attacked minus clean in rounds 65-96, ClusterFedAvg over HOM. 3 would mean that training removes the
   same share of it in both.
 FedRolex moves its window every round, so only its Large model has the noise of HeteroFL Large. No prediction for its other sizes.
Added after the first run (exploratory): both scales. For every clear macro-F1 contrast in points, the verdict of the same contrast in percent of the
   clean score. "Less" in points and "more" in percent means that the direction depends on the scale: then no direction is claimed.
All of the noise part is exploratory. It supports a cause and does not prove it: what would test it is FedAvg with 30 clients and noise times sqrt(3).
"""
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import ids_full as f
import ids_rounds as r
import ids_score as s
import image_analysis as a
import image_base as b
import image_clean as c
import image_trust as t

CONFIG = Path(__file__).resolve().parents[2] / 'configs/studies/images'
PARAMETERS = dict(small=17326, medium=68050, large=269722)                 # experiments/benign/night_maps.py
WIDTH = dict(small='4', medium='8', large='16')
H1 = {k: {m: {(k, m): 1, (base, 'FedAvg'): -1} for m in r.MIXED} for k, base in (('HM', 'HOMO'), ('HSM', 'HS'))}
DATA = {('HS', 'FedAvg'): 1, ('HOMO', 'FedAvg'): -1}
BOTH = {m: {('HSM', m): 1, ('HS', 'FedAvg'): -1, ('HM', m): -1, ('HOMO', 'FedAvg'): 1} for m in r.MIXED}
WIDE = 20.


def macro(cell):
    return not b.targeted(cell)


def damage(runs, d, cell, terms, relative=False, window=r.IMPACT, sizes=r.SIZES, fill=None):
    """Difference of the damage, one value per seed. fill: None, 'low' (smallest difference) or 'high' (largest)."""
    other, out = dict(low='high', high='low').get(fill), []
    for q in r.SEEDS:
        x = [runs.damage(d, q, k, m, cell, window, sizes, fill if w > 0 else other, relative) for (k, m), w in terms.items()]
        out.append(None if None in x else sum(w * v for w, v in zip(terms.values(), x)))
    return out


def score(runs, d, cell, terms, window=r.IMPACT):
    """Difference of macro-F1 under attack."""
    x = [[s.score(runs, d, q, k, m, cell, 'sign_flip', window) for q in r.SEEDS] for k, m in terms]
    return [None if None in q else sum(w * v for w, v in zip(terms.values(), q)) for q in zip(*x)]


def level(runs, d, k, m, cell):
    """Macro-F1 under attack, mean of the finished seeds."""
    x = [v for q in r.SEEDS if (v := s.score(runs, d, q, k, m, cell, 'sign_flip')) is not None]
    return st.fmean(x) if x else None


def by_size(runs, d, k, m, cell):
    """Per finished seed the damage of Small, Medium and Large."""
    x = [[runs.damage(d, q, k, m, cell, sizes=(z,)) for z in r.SIZES] for q in r.SEEDS]
    return [q for q in x if None not in q]


def wide(runs, d, k, m, cell):
    """(runs whose sizes differ by 20 points or more, finished runs, worst size, best size), worst and best per run."""
    x = by_size(runs, d, k, m, cell)
    return sum(max(q) - min(q) >= WIDE for q in x), len(x), st.fmean(map(max, x)), st.fmean(map(min, x))


def grade(x, whole=None):
    """Verdict with strength. FedRolex: whole is the value over a whole rotation, and 'no claim' is added where the rule says so."""
    if None in x:
        return 'collapsed runs'
    word = {'MORE': 'more, ', 'LESS': 'less, '}.get(r.verdict(x), 'no clear direction') + t.grade(x)
    return word + (', no claim' if whole is not None and r.verdict(x) in f.CLEAR and not c.carries(x, whole) else '')


def four(runs, d, m, cell, fill=None):
    """Message 3: (clean gap, extra damage in points, extra damage in percent of the clean score, gap under attack, score HSM, score HS)."""
    terms = H1['HSM'][m]
    left = [level(runs, d, *k, cell) for k in terms]
    return c.cost(runs, d, terms), damage(runs, d, cell, terms, fill=fill), damage(runs, d, cell, terms, relative=True, fill=fill), score(runs, d, cell, terms), *left


def together(runs, d, m, cell):
    """C4: (clean, damage, score under attack) of (HSM - HS) - (HM - HOM)."""
    return c.cost(runs, d, BOTH[m]), damage(runs, d, cell, BOTH[m]), score(runs, d, cell, BOTH[m])


def no_room(runs, d, m, cell):
    """(seeds in which HS damage + (HM - HOM) exceeds the clean score of the HSM model, seeds, mean of the sum, mean clean score)"""
    total, clean = [], []
    for q in r.SEEDS:
        x = [runs.damage(d, q, *k, cell) for k in (('HS', 'FedAvg'), ('HM', m), ('HOMO', 'FedAvg'))]
        if None not in x:
            total.append(x[0] + x[1] - x[2])
            clean.append(s.score(runs, d, q, 'HSM', m, 'clean', 'sign_flip'))
    return sum(p > q for p, q in zip(total, clean)), len(total), st.fmean(total), st.fmean(clean)


def scales(runs):
    """[(comparison, method, dataset, cell, points, percent)] of every macro-F1 contrast that is clear in points."""
    out = []
    for name, group in (('C2 HM - HOM', H1['HM']), ('C1 HS - HOM', {'FedAvg': DATA}), ('C3 HSM - HS', H1['HSM']), ('C4 combined', BOTH)):
        for m, terms in group.items():
            for d in r.DATASETS:
                for cell in filter(macro, b.CELLS):
                    x = damage(runs, d, cell, terms)
                    if None not in x and r.verdict(x) in f.CLEAR:
                        out.append((name, m, d, cell, x, damage(runs, d, cell, terms, relative=True)))
    return out


# ---------------------------------------------------------------- Gaussian noise

def sigmas(d):
    grid = json.loads((CONFIG / 'IMG-GRID-v1.json').read_text(encoding='utf8'))['gaussian_multiplier']
    ref = json.loads((CONFIG / 'IMG-SIGMA-PER-WIDTH-v1.json').read_text(encoding='utf8'))['reference_by_dataset_and_width'][d]
    return {z: grid * ref[w] for z, w in WIDTH.items()}


def noise(d):
    """{(method, size): expected squared length of the noise that one average adds to the model of that size}. HeteroFL: the sizes are nested."""
    v = {z: q * q for z, q in sigmas(d).items()}
    p, own = PARAMETERS, dict(small=PARAMETERS['small'], medium=PARAMETERS['medium'] - PARAMETERS['small'], large=PARAMETERS['large'] - PARAMETERS['medium'])
    part = dict(small=3 * (v['small'] + v['medium'] + v['large']) / 30 ** 2, medium=3 * (v['medium'] + v['large']) / 20 ** 2, large=3 * v['large'] / 10 ** 2)
    out, total = {}, 0.
    for z in r.SIZES:
        total += own[z] * part[z]
        out['HeteroFL', z] = total
        out['FedAvg', z], out['ClusterFedAvg', z] = p[z] * 9 * v[z] / 30 ** 2, p[z] * 3 * v[z] / 10 ** 2
    out['FedRolex', 'large'] = out['HeteroFL', 'large']
    return out


def length(got, d, q, k, m, z, rounds):
    """Squared length of the received model, Gaussian minus clean, mean of the rounds."""
    x, y = (got.v[d, q, k, f'FedAvg-{z.title()}' if m == 'FedAvg' else m, cell, z]['norm'] for cell in ('gaussian-30', 'clean'))
    return st.fmean(x[n] ** 2 - y[n] ** 2 for n in rounds)


ORDER = [('ClusterFedAvg', 'more', 'FedAvg', z) for z in r.SIZES] + [('HeteroFL', 'less', 'FedAvg', 'small'), ('HeteroFL', 'more', 'FedAvg', 'large'),
                                                                   ('ClusterFedAvg', 'more', 'HeteroFL', 'small'), ('ClusterFedAvg', 'more', 'HeteroFL', 'medium')]


def orders(runs):
    """[(method, more or less, other, size, dataset, five differences of the damage, seeds in which the order holds)]"""
    out = []
    for m, way, other, z in ORDER:
        for d in r.DATASETS:
            x = [runs.damage(d, q, 'HM', m, 'gaussian-30', sizes=(z,)) - runs.damage(d, q, 'HOMO' if other == 'FedAvg' else 'HM', other, 'gaussian-30', sizes=(z,)) for q in r.SEEDS]
            out.append((m, way, other, z, d, x, sum((v > 0) == (way == 'more') for v in x)))
    return out


# ---------------------------------------------------------------- report

def line(runs, d, cell, terms, method):
    """One printed contrast with everything that belongs to it."""
    x, whole = damage(runs, d, cell, terms), damage(runs, d, cell, terms, window=c.WHOLE) if method == 'FedRolex' else None
    left = [level(runs, d, *k, cell) for k in terms]
    more = f' | 33-96 {r.text(whole)}' if whole else ''
    if None in x:
        more += ' | smallest ' + r.text(damage(runs, d, cell, terms, fill='low')) + ' | largest ' + r.text(damage(runs, d, cell, terms, fill='high'))
    beside = damage(runs, d, cell, terms, relative=True) if macro(cell) else [None if v is None else u - v for u, v in zip(c.cost(runs, d, terms), score(runs, d, cell, terms))]
    return (f"  {d:14}{cell:18}{method:14} {r.text(x)} {grade(x, whole)} | {'percent' if macro(cell) else 'macro-F1'} {r.text(beside)} | under attack "
            + ' and '.join(f'{v:.1f}' for v in left) + (' BELOW 15' if min(left) < t.FLOOR else '') + more)


def tally(runs, contrasts, cells):
    """Counts and range apart for the two measures: {measure: (complete, more, less, without a claim, lowest mean, highest mean)}"""
    out = {}
    for name, test in (('macro-F1', macro), ('rate', b.targeted)):
        rows = []
        for method, terms in contrasts.items():
            for d in r.DATASETS:
                for cell in filter(test, cells):
                    x = damage(runs, d, cell, terms)
                    if None not in x:
                        rows.append((x, method == 'FedRolex' and r.verdict(x) in f.CLEAR and not c.carries(x, damage(runs, d, cell, terms, window=c.WHOLE))))
        if rows:
            word = Counter(r.verdict(x) for x, _ in rows)
            out[name] = len(rows), word['MORE'], word['LESS'], sum(q for _, q in rows), min(st.fmean(x) for x, _ in rows), max(st.fmean(x) for x, _ in rows)
    return out


def cellof(x, whole=None):
    """Markdown: mean, interval, strength. Collapsed runs: the finished seeds."""
    if None in x:
        return f"finished seeds: {', '.join(f'{v:+.1f}' for v in x if v is not None)}"
    _, low, high = r.interval(x)
    word = t.grade(x) + (', no claim' if whole is not None and r.verdict(x) in f.CLEAR and not c.carries(x, whole) else '')
    return f'{c.bold(x)} [{low:.1f}, {high:.1f}]' + (f' {word}' if word else '') + (f'; 33-96: {c.bold(whole)}' if whole is not None else '')


def seeds(x):
    return ' '.join('-' if v is None else f'{v:+.1f}' for v in x)


def page(runs):
    """Markdown tables for docs/results/IMAGES.md: {name: lines}."""
    out, name = {}, lambda m: m.replace('DCFL-S4', 'DC-FL')
    order = (*b.MAIN, *(k for k in b.CELLS if k not in b.MAIN))
    pair = lambda v: ' and '.join(f'**{q:.1f}**' if q < t.FLOOR else f'{q:.1f}' for q in v)
    for title, group, cells in (('C2', H1['HM'], b.MAIN), ('C2 low', H1['HM'], order[4:]), ('C1', {'FedAvg': DATA}, order), ('C3', H1['HSM'], order)):
        for kind, test, beside in (('macro-F1', macro, 'In % of the clean score'), ('rate', b.targeted, 'Macro-F1 damage')):
            if not any(map(test, cells)):
                continue
            lines = [f'| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | {beside} | Macro-F1 under attack |', '|---|---|---|---|---|---:|---:|']
            for cell in filter(test, cells):
                for d in r.DATASETS:
                    for m, terms in group.items():
                        x = damage(runs, d, cell, terms)
                        whole = damage(runs, d, cell, terms, window=c.WHOLE) if m == 'FedRolex' else None
                        y = damage(runs, d, cell, terms, relative=True) if macro(cell) else [None if v is None else u - v for u, v in zip(c.cost(runs, d, terms), score(runs, d, cell, terms))]
                        text = cellof(x, whole)
                        if None in x:
                            text += ''.join(f'; {word} {c.bold(damage(runs, d, cell, terms, fill=fill))}' for fill, word in (('low', 'smallest'), ('high', 'largest')))
                        lines.append(f"| {t.named(cell)} | {b.NAMES[d]} | {name(m)} | {text} | {seeds(x)} | {c.bold(y) if None not in y else '-'} | {pair(level(runs, d, *k, cell) for k in terms)} |")
            out[f'{title} {kind}'] = lines
    lines = ['| Attack | Dataset | Method | Clean score | Damage | Damage in % of clean | Macro-F1 under attack | No room |', '|---|---|---|---:|---|---:|---:|---:|']
    for cell in filter(macro, order):
        for d in r.DATASETS:
            for m in r.MIXED:
                x, y, z = together(runs, d, m, cell)
                share = damage(runs, d, cell, BOTH[m], relative=True)
                n, of, *_ = no_room(runs, d, m, cell)
                lines.append(f"| {t.named(cell)} | {b.NAMES[d]} | {name(m)} | {c.bold(x)} | {cellof(y, damage(runs, d, cell, BOTH[m], window=c.WHOLE) if m == 'FedRolex' else None)} | "
                             f"{c.bold(share) if None not in share else '-'} | {c.bold(z) if None not in z else '-'} | {f'{n} of {of}' if n else ''} |")
    out['C4 macro-F1'] = lines
    lines = ['| Dataset | Method | Clean score | Source-to-target rate | Macro-F1 under attack |', '|---|---|---:|---|---:|']
    for d in r.DATASETS:
        for m in r.MIXED:
            x, y, z = together(runs, d, m, 'label_targeted-30')
            lines.append(f"| {b.NAMES[d]} | {name(m)} | {c.bold(x)} | {cellof(y, damage(runs, d, 'label_targeted-30', BOTH[m], window=c.WHOLE) if m == 'FedRolex' else None)} | {c.bold(z)} |")
    out['C4 rate'] = lines
    return out


def message(sources):
    """Markdown: message 3 for every dataset. sources: [(runs, {dataset: name})]"""
    lines = ['| Sign flip | Dataset | Gap without attack | Extra damage in points (main) | Seeds | Extra damage in % of the clean score | Gap under attack | Under attack: HSM and HS |', '|---|---|---:|---|---|---|---:|---:|']
    for cell in ('sign_flip-30', 'sign_flip-20', 'sign_flip-10'):
        for runs, names in sources:
            for d, shown in names.items():
                gap, points, percent, left, *both = four(runs, d, 'ClusterFedAvg', cell)
                p, q = cellof(points), cellof(percent)
                if None in points:
                    low, high = (four(runs, d, 'ClusterFedAvg', cell, k) for k in ('low', 'high'))
                    p, q = (f'smallest {cellof(low[i])}; largest {cellof(high[i])}' for i in (1, 2))
                lines.append(f"| {cell[-2:]} % | {shown} | {c.bold(gap)} | {p} | {seeds(points)} | {q} | {c.bold(left) if None not in left else '-'} | "
                             + ' and '.join(f'**{v:.1f}**' if v < t.FLOOR else f'{v:.1f}' for v in both) + ' |')
    return lines


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip'
    ids = Path(argv[1]) if len(argv) > 1 else Path.home() / 'MHFL-IDS-ANALYSIS/ids-clients.zip'
    lower = [k for k in b.CELLS if k not in b.MAIN]
    with b.images(path) as runs:
        for name, contrasts, cells in (('C2 HM - HOM, MAIN', H1['HM'], b.MAIN), ('C2 HM - HOM, 10 and 20 %', H1['HM'], lower), ('C1 HS - HOM', {'FedAvg': DATA}, (*b.MAIN, *lower)),
                                       ('C3 HSM - HS, 30 %', H1['HSM'], b.MAIN), ('C3 HSM - HS, 10 and 20 %', H1['HSM'], lower)):
            print(f'\n{name}: damage | percent of clean, or macro-F1 damage for the targeted flip | macro-F1 under attack, both arms')
            for method, terms in contrasts.items():
                for cell in cells:
                    for d in r.DATASETS:
                        print(line(runs, d, cell, terms, method))
            for k, v in tally(runs, contrasts, cells).items():
                print(f'  COUNT {k}: {v[0]} complete, {v[1]} more, {v[2]} less, {v[3]} of these without a claim, means {v[4]:+.1f} to {v[5]:+.1f}')
                for m in contrasts:
                    print(f'     {m}: {tally(runs, {m: contrasts[m]}, cells)[k]}')
        print('\nSizes: runs with 20 points or more between the worst and the best size | damage of the worst size | of the best size | Small, Medium, Large')
        for k, m in (('HOMO', 'FedAvg'), *(('HM', m) for m in r.MIXED), ('HS', 'FedAvg'), *(('HSM', m) for m in r.MIXED)):
            for cell in b.CELLS:
                for d in r.DATASETS:
                    n, of, worst, best = wide(runs, d, k, m, cell)
                    if n:
                        print(f'  {k:5}{m:14}{cell:18}{d:14} {n} of {of} | {worst:5.1f} | {best:5.1f} | ' + ' '.join(f'{st.fmean(v):5.1f}' for v in zip(*by_size(runs, d, k, m, cell))))
        print('\nC2 per size where the sizes differ that much: damage HM - HOM')
        for m, terms in H1['HM'].items():
            for cell in b.MAIN:
                for d in r.DATASETS:
                    if wide(runs, d, 'HM', m, cell)[0] or wide(runs, d, 'HOMO', 'FedAvg', cell)[0]:
                        for z in r.SIZES:
                            x, whole = (damage(runs, d, cell, terms, sizes=(z,), window=w) for w in (r.IMPACT, c.WHOLE))
                            print(f'  {m:14}{cell:18}{d:14}{z:8}', r.text(x), grade(x, whole if m == 'FedRolex' else None))

        print('\nC4 (HSM - HS) - (HM - HOM): clean | damage | under attack | damage in percent | no room')
        for m in r.MIXED:
            for cell in b.CELLS:
                for d in r.DATASETS:
                    x = together(runs, d, m, cell)
                    whole = damage(runs, d, cell, BOTH[m], window=c.WHOLE) if m == 'FedRolex' else None
                    n, of, total, clean = no_room(runs, d, m, cell)
                    print(f'  {m:14}{cell:18}{d:14}', ' | '.join(r.text(v) for v in x), '|', grade(x[1], whole), '|', r.text(damage(runs, d, cell, BOTH[m], relative=True)) if macro(cell) else 'rate',
                          f'| no room in {n} of {of}: {total:.1f} against {clean:.1f}' if macro(cell) else '')
                    if None in x[1]:
                        for fill in ('low', 'high'):
                            print(f"  {'':46}{fill:5}", r.text(damage(runs, d, cell, BOTH[m], fill=fill)))
        print('\nC4 clean score alone, both kinds minus their sum')
        for m in r.MIXED:
            for d in r.DATASETS:
                print(f'  {m:14}{d:14}', c.show(c.cost(runs, d, BOTH[m])), '| 161-192', c.show(c.cost(runs, d, BOTH[m], window=b.RESIDUAL)))

        for cells, word in ((b.MAIN, '30 %'), (lower, '10 and 20 %')):
            for q, v in tally(runs, BOTH, cells).items():
                print(f'  C4 COUNT {word} {q}: {v[0]} complete, {v[1]} more, {v[2]} less, {v[3]} without a claim, means {v[4]:+.1f} to {v[5]:+.1f}')
        print('\nBoth scales (added): macro-F1 contrasts that are clear in points, and their verdict in percent of the clean score')
        rows = scales(runs)
        for key, n in sorted(Counter((q[0], r.verdict(q[4]), r.verdict(q[5])) for q in rows).items()):
            print('  COUNT', *key, n)
        for name, m, d, cell, x, y in rows:
            if r.verdict(x) != r.verdict(y):
                print(f'  {name:12}{m:14}{d:14}{cell:18}', r.text(x), '| percent', r.text(y))

        got = a.Runs(path)
        print('\nGaussian, test 1: noise of one average, squared length. Calculated | relative to HOM | measured in round 2 / calculated, five seeds')
        for d in r.DATASETS:
            n = noise(d)
            for m in ('FedAvg', *r.MIXED):
                for z in r.SIZES:
                    if (m, z) in n:
                        x = [length(got, d, q, 'HOMO' if m == 'FedAvg' else 'HM', m, z, (2,)) / n[m, z] for q in r.SEEDS]
                        print(f'  {d:14}{m:14}{z:7} {n[m, z]:8.1f} | {n[m, z] / n["FedAvg", z]:4.2f} | ' + ' '.join(f'{v:5.2f}' for v in x) + f' | mean {st.fmean(x):.2f}')
        print('\nGaussian, test 2: the order of the damage per size that the noise predicts')
        for m, way, other, z, d, x, n in orders(runs):
            print(f'  {m} {way} than {other}, {z}, {d}: {n} of 5 |', r.text(x))
        print('  damage per size, Small Medium Large:')
        for d in r.DATASETS:
            for k, m in (('HOMO', 'FedAvg'), *(('HM', m) for m in s.METHODS)):
                print(f'    {d:14}{k:5}{m:14}' + ' '.join(f'{st.fmean(v):5.1f}' for v in zip(*by_size(runs, d, k, m, 'gaussian-30'))))
        print('\nGaussian, test 3: squared length of the received model above the clean run, ClusterFedAvg over HOM; HeteroFL over HOM')
        for d in r.DATASETS:
            for m in ('ClusterFedAvg', 'HeteroFL'):
                for z in r.SIZES:
                    for label, rounds in (('round 2', (2,)), ('rounds 33-64', range(33, 65)), ('rounds 65-96', r.IMPACT)):
                        x = [length(got, d, q, 'HM', m, z, rounds) / length(got, d, q, 'HOMO', 'FedAvg', z, rounds) for q in r.SEEDS]
                        print(f'  {d:14}{m:14}{z:7} {label:13} ' + ' '.join(f'{v:5.2f}' for v in x) + f' | mean {st.fmean(x):.2f}')
    print('\nMessage 3, ClusterFedAvg in HSM minus FedAvg in HS, sign flip: gap without attack | extra damage | in percent of clean | gap under attack | scores')
    show(r.Runs(ids), ('5g-nidd', 'ton-iot'))
    with b.images(path) as runs:
        show(runs, b.DATASETS)
    return 0


def show(runs, datasets):
    for cell in ('sign_flip-30', 'sign_flip-20', 'sign_flip-10'):
        for d in datasets:
            gap, points, percent, left, *scores = four(runs, d, 'ClusterFedAvg', cell)
            print(f'  {cell:14}{d:14}', ' | '.join(f'{r.text(v)} {grade(v)}' for v in (gap, points, percent, left)), '|', ' and '.join(f'{v:.1f}' for v in scores))
            if None in points:
                for fill, word in (('low', 'smallest'), ('high', 'largest')):
                    x = four(runs, d, 'ClusterFedAvg', cell, fill)
                    print(f"  {'':28}{word}:", r.text(x[1]), grade(x[1]), '| percent', r.text(x[2]), grade(x[2]))


if __name__ == '__main__':
    sys.exit(main())
