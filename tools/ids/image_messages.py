"""Image Block 12 (I2): the five main messages on all four datasets, with the same definitions, and what else holds where.

  python image_messages.py [img-results.zip ids-clients.zip ids-deep.zip]      default: the MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS folders

Nothing is averaged over datasets. No new measure, window or limit. Every contrast is a registered or an earlier one, only put side by side.
Points = damage (clean run minus attacked run, same seed, rounds 65-96), mean of the sizes, then a difference between two arms. Percent = the same in percent of the clean score.
Claim (rule 6): clear in the same direction in points and in percent. FedRolex on the images also over rounds 33-96 (rule 1). The rule was made for the images. The 33-96 check is not used on IDS.
Left = the same damage in the registered late rounds: 225-256 on IDS, 161-192 on the images. The late rounds and the learning rate differ, so sizes of "left" are not compared between IDS and images.
5G-NIDD without the pair = macro-F1 without UDPFlood and Benign, computed as in ids_pair.py. It exists for rounds 65-96 only.
Collapsed run: no interval. The smallest and largest value are given where the files allow it. Scores then are those of the finished seeds.
"""
import contextlib
import csv
import io
import statistics as st
import sys
from pathlib import Path
from zipfile import ZipFile

import ids_pair as pair
import ids_rounds as r
import image_base as b
import image_clean as c
import image_core as k
import image_sharing as g
import image_time as late
import image_trust as t

ORDER = ('5g-nidd', 'ton-iot', *b.DATASETS)
NAMES = {'5g-nidd': '5G-NIDD', 'ton-iot': 'ToN-IoT', **b.NAMES}
OLD, NEW = range(225, 257), b.RESIDUAL
FLIPS = ('label_random-30', 'sign_flip-30')
SHARED = ('sign_flip-30', 'sign_flip-20', 'sign_flip-10', 'label_random-30', 'label_random-20', 'label_random-10', 'gaussian-30')     # macro-F1 on all four datasets
SIGN = SHARED[:3]
HS = {('HS', 'FedAvg'): 1, ('HOMO', 'FedAvg'): -1}
H1 = {m: {('HM', m): 1, ('HOMO', 'FedAvg'): -1} for m in r.MIXED}
H1S = {m: {('HSM', m): 1, ('HS', 'FedAvg'): -1} for m in r.MIXED}
SERVER = ('FedDF', 'DCFL-S4')
H2 = {m: {('HM', m): 1, ('HM', 'ClusterFedAvg'): -1} for m in SERVER}
H2S = {m: {('HSM', m): 1, ('HSM', 'ClusterFedAvg'): -1} for m in SERVER}
BOTH = {m: {('HSM', m): 1, ('HS', 'FedAvg'): -1, ('HM', m): -1, ('HOMO', 'FedAvg'): 1} for m in r.MIXED}
label = lambda m: m.replace('DCFL-S4', 'DC-FL')


class Four:
    def __init__(self, img, ids, deep):
        with b.images(img) as images:
            self.img = images
        self.ids = r.Runs(ids)
        with ZipFile(deep) as z:
            self.seven = pair.scores(csv.DictReader(io.StringIO(z.read('ids-classes.csv').decode('utf-8'))), pair.PAIR)
        self.path = img

    def at(self, d):
        """(runs, context) for a dataset, so that names, measures and late rounds are its own."""
        return (self.img, b.images(None)) if d in b.DATASETS else (self.ids, contextlib.nullcontext())

    def window(self, d, when):
        return r.IMPACT if when == 'impact' else NEW if d in b.DATASETS else OLD

    def values(self, d, cell, terms, when='impact', what='mean'):
        """(points, percent, rotation or None). what: mean, or gap (worst minus best size)."""
        runs, inside = self.at(d)
        with inside:
            w = self.window(d, when)
            def one(relative, window=w):
                if what == 'mean':
                    return k.damage(runs, d, cell, terms, relative=relative, window=window)
                x = [[None if v is None else q * v for v in g.values(runs, d, *arm, cell, 'gap', relative=relative, window=window)] for arm, q in terms.items()]
                return [None if None in v else sum(v) for v in zip(*x)]
            rotate = d in b.DATASETS and any(m == 'FedRolex' for _, m in terms)
            return one(False), one(True), one(False, c.WHOLE if when == 'impact' else g.ROTATION) if rotate else None

    def bounds(self, d, cell, terms):
        runs, inside = self.at(d)
        with inside:
            return [k.damage(runs, d, cell, terms, fill=v) for v in ('low', 'high')]

    def score(self, d, cell, arm, when='impact'):
        """Mean macro-F1 of the finished seeds, and how many there are."""
        runs, inside = self.at(d)
        with inside:
            x = [[runs.level(d, q, *arm, cell, z, self.window(d, when), by_evasion=False) for z in r.SIZES] for q in r.SEEDS]
        x = [st.fmean(v) for v in x if None not in v]
        return (st.fmean(x) if x else None), len(x)

    def without(self, cell, terms, what='mean'):
        """(points, percent, None) on 5G-NIDD without UDPFlood and Benign."""
        def model(seed, arm, relative):
            x = []
            for z in r.SIZES:
                loss = pair.loss(self.seven, seed, *arm, cell, (z,))
                if loss is None:
                    return None
                had = self.seven[seed, arm[0], r.SAME[z] if arm[1] == 'FedAvg' else arm[1], 'clean', z]
                x.append(100 * loss / had if relative else loss)
            return st.fmean(x) if what == 'mean' else max(x) - min(x)
        def one(relative):
            x = [[(model(q, arm, relative), w) for arm, w in terms.items()] for q in r.SEEDS]
            return [None if any(v is None for v, _ in y) else sum(v * w for v, w in y) for y in x]
        return one(False), one(True), None

    def left(self, d, arm, cell):
        """(runs with 10 points or more left, finished runs)"""
        x = [v for v in self.values(d, cell, {arm: 1}, 'left')[0] if v is not None]
        return sum(v >= 10 for v in x), len(x)

    def collapsed(self, d, arm, cell):
        return sum(v is None for v in self.values(d, cell, {arm: 1}, 'left')[0])


def number(x, whole=None):
    return '-' if x is None else k.cellof(x, whole)


def low(v):
    return '-' if v[0] is None else (f'**{v[0]:.1f}**' if v[0] < t.FLOOR else f'{v[0]:.1f}') + (f' (n = {v[1]})' if v[1] < 5 else '')


def line(all_, name, d, cell, terms, when='impact', what='mean', show=True):
    """One table row; for 5G-NIDD in rounds 65-96 a second one without the pair."""
    x, y, z = all_.values(d, cell, terms, when, what)
    first = number(x, z)
    if None in x and what == 'mean' and when == 'impact':
        lo, hi = all_.bounds(d, cell, terms)
        if None not in lo + hi:
            first = f'no interval; smallest {k.cellof(lo)}, largest {k.cellof(hi)}'
    pick = list(terms)
    score = ' and '.join(low(all_.score(d, cell, arm, when)) for arm in pick[:2]) if len(pick) == 2 else '-'
    out = [f"| {name} | {NAMES[d]} | {first} | {k.seeds(x)} | {number(y)} | {g.claim(x, y, z).replace('-', 'not clear')} | {score} |"]
    if d == '5g-nidd' and when == 'impact' and show:
        x, y, _ = all_.without(cell, terms, what)
        out.append(f"| {name} | 5G-NIDD, without the pair | {number(x)} | {k.seeds(x)} | {number(y)} | {g.claim(x, y).replace('-', 'not clear')} | - |")
    return out


HEAD = ['| | Dataset | Points, strength | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Claim | Macro-F1 under attack |', '|---|---|---|---|---|---|---:|']


def short(all_, d, cell, terms, when='impact', what='mean'):
    x, y, z = all_.values(d, cell, terms, when, what)
    if None in x:
        return f'{x.count(None)} seeds collapsed'
    word = g.claim(x, y, z)
    return c.bold(x) + ('' if word == '-' else f' {t.grade(x)}' + ('' if word == 'yes' else ', no claim'))


def matrix(all_, rows, when='impact', what='mean'):
    """rows: [(name, cell, terms)]"""
    return ['| | ' + ' | '.join(NAMES[d] for d in ORDER) + ' |', '|---|---|---|---|---|',
            *(f'| {name} | ' + ' | '.join(short(all_, d, cell, terms, when, what) for d in ORDER) + ' |' for name, cell, terms in rows)]


def tally(all_, rows, datasets):
    """(judged, clear, with a claim, clear and more, smallest, largest mean) of macro-F1 contrasts"""
    x = [all_.values(d, cell, terms) for cell, terms in rows for d in datasets]
    full = [v for v in x if None not in v[0]]
    clear = [v for v in full if r.verdict(v[0]) in ('MORE', 'LESS')]
    means = [st.fmean(v[0]) for v in full]
    return len(full), len(clear), sum(g.claim(*v) == 'yes' for v in full), sum(r.verdict(v[0]) == 'MORE' for v in full), min(means), max(means)


def cost(all_, terms):
    out = []
    for d in ORDER:
        runs, inside = all_.at(d)
        with inside:
            x = c.cost(runs, d, terms)
        out.append(c.bold(x) + (f' {t.grade(x)}' if t.grade(x) else ''))
    return ' | '.join(out)


def growth(all_, cell):
    out = []
    for d in ORDER:
        runs, inside = all_.at(d)
        with inside:
            x, y, word = late.growth(runs, d, cell, 'ClusterFedAvg', 'HSM', 'HS')[3]
        out.append(f'{x.count(None)} seeds collapsed' if None in x else c.bold(x) + ('' if word == '-' else f' {t.grade(x)}' + ('' if word == 'yes' else ', no claim')))
    return ' | '.join(out)


def page(all_):
    out, sep, alone = {}, {('HSM', 'ClusterFedAvg'): 1, ('HS', 'FedAvg'): -1}, ('HSM', 'ClusterFedAvg')
    many = lambda rows, **how: HEAD + [q for name, cell, terms in rows for d in ORDER for q in line(all_, name, d, cell, terms, **how)]
    out['1'] = many([('Sign flip 30 %', 'sign_flip-30', HS)])
    out['1 elsewhere'] = matrix(all_, [(t.named(q), q, HS) for q in SHARED[1:]])
    out['2'] = many([(f'{t.named(q)}, {m}', q, H1[m]) for q in FLIPS for m in r.MIXED])
    out['2 elsewhere'] = matrix(all_, [(f'{t.named(q)}, {m}', q, H1[m]) for q in SHARED if q not in FLIPS for m in r.MIXED])
    lines = ['| Random and sign flip 30 %, HM minus HOM | Judged | Clear | With a claim | Clear and more damage | Smallest and largest mean |', '|---|---:|---:|---:|---:|---:|']
    for title, methods in (('all three methods', r.MIXED), ('without FedRolex', ('HeteroFL', 'ClusterFedAvg'))):
        for name, ds in (*((NAMES[d], (d,)) for d in ORDER), ('IDS together', ORDER[:2]), ('Images together', ORDER[2:])):
            n = tally(all_, [(q, H1[m]) for q in FLIPS for m in methods], ds)
            lines.append(f'| {name}, {title} | {n[0]} | {n[1]} | {n[2]} | {n[3]} | {n[4]:+.1f} to {n[5]:+.1f} |')
    out['2 counts'] = lines
    out['3'] = many([(t.named(q), q, sep) for q in SIGN])
    out['3 elsewhere'] = matrix(all_, [(f'{t.named(q)}, {m}', q, H1S[m]) for q in SHARED for m in r.MIXED if not (m == 'ClusterFedAvg' and q in SIGN)])
    out['4 gap'] = many([(t.named(q), q, sep) for q in SIGN[::-1]], what='gap')
    out['4 left'] = many([(t.named(q), q, sep) for q in SIGN[::-1]], when='left')
    out['4 left'][0] = out['4 left'][0].replace('Macro-F1 under attack', 'Macro-F1 in the late rounds')
    out['4 runs'] = ['| Runs with 10 points or more left, of the finished runs | ' + ' | '.join(NAMES[d] for d in ORDER) + ' |', '|---|---:|---:|---:|---:|']
    for q in SIGN[::-1]:
        for arm in (('HOMO', 'FedAvg'), ('HM', 'ClusterFedAvg'), ('HS', 'FedAvg'), alone):
            out['4 runs'].append(f"| {t.named(q)}, {arm[0].replace('HOMO', 'HOM')} {arm[1]} | " + ' | '.join('{} of {}'.format(*all_.left(d, arm, q)) for d in ORDER) + ' |')
    out['4 elsewhere'] = matrix(all_, [(f'Gap, {t.named(q)}', q, sep) for q in SHARED[3:]], what='gap') + matrix(all_, [(f'Left, {t.named(q)}', q, sep) for q in SHARED[3:]], when='left')[2:]
    out['5'] = many([(f'Random flip 30 %, {label(m)}', 'label_random-30', H2[m]) for m in SERVER])
    out['5 elsewhere'] = matrix(all_, [(f'HM, {t.named(q)}, {label(m)}', q, H2[m]) for q in SHARED if q != 'label_random-30' for m in SERVER] + [(f'HSM, {t.named(q)}, {label(m)}', q, H2S[m]) for q in SHARED for m in SERVER])
    out['5 left'] = matrix(all_, [(f'Left, HM, random flip 30 %, {label(m)}', 'label_random-30', H2[m]) for m in SERVER], when='left')
    lines = ['| Collapsed runs of five, HSM | ' + ' | '.join(NAMES[d] for d in ORDER) + ' |', '|---|---:|---:|---:|---:|']
    for q in SIGN[:2]:
        for m in ('ClusterFedAvg', 'FedDF', 'DCFL-S4', 'HeteroFL', 'FedRolex'):
            lines.append(f'| {t.named(q)}, {label(m)} | ' + ' | '.join(str(all_.collapsed(d, ('HSM', m), q)) for d in ORDER) + ' |')
    out['5 collapses'] = lines
    own = lambda q: {q: 1}
    out['more'] = matrix(all_, [(f'Damage itself, HOM FedAvg, {t.named(q)}', q, own(('HOMO', 'FedAvg'))) for q in ('sign_flip-30', 'label_random-30', 'gaussian-30')]
                         + [(f'Both kinds minus their sum, {t.named(q)}, ClusterFedAvg', q, BOTH['ClusterFedAvg']) for q in SIGN]) + [
        f'| Growth of the extra damage of ClusterFedAvg, {t.named(q)} | {growth(all_, q)} |' for q in SIGN] + matrix(all_, [
            (f'Gap in HSM, {t.named(q)}, {label(m)} minus ClusterFedAvg', q, {('HSM', m): 1, alone: -1}) for q in ('sign_flip-20', 'sign_flip-10') for m in ('HeteroFL', *SERVER)], what='gap')[2:]
    out['clean'] = ['| Clean macro-F1, no attack | ' + ' | '.join(NAMES[d] for d in ORDER) + ' |', '|---|---|---|---|---|',
                    f'| HS minus HOM, FedAvg | {cost(all_, HS)} |', *(f'| HM {m} minus HOM | {cost(all_, H1[m])} |' for m in r.MIXED), *(f'| HSM {m} minus HS | {cost(all_, H1S[m])} |' for m in r.MIXED),
                    *(f'| HM {label(m)} minus ClusterFedAvg | {cost(all_, H2[m])} |' for m in SERVER)]
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ids = Path.home() / 'MHFL-IDS-ANALYSIS'
    paths = [Path(v) for v in argv] or [Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip', ids / 'ids-clients.zip', ids / 'ids-deep.zip']
    for name, lines in page(Four(*paths)).items():
        print(f'\n## {name}\n' + '\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
