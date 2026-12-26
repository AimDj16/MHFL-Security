"""Images, Block 7: server training against ClusterFedAvg (E1, hypothesis H2), why it helps here and hurts on 5G-NIDD (E2), and the balance of the methods (E4).
DC-FL (DCFL-S4 in the files) is our own method.

  python image_methods.py [img-results.zip] [ids-clients.zip] [ids-deep.zip]      default: MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS in the user folder

Definitions, written and pushed before this tool was run on the results.
Known before: every H2 contrast in points (registered, Block 1) and on both scales (Block 4), clean scores and mean damage of every arm (Block 2), IDS section 9.
Not known: whether the scores under attack differ clearly, the sizes in these contrasts, every class result on the images, the decisions of the DC-FL server,
   the counts of E4, and the split into rare and common classes on IDS.

E1. H2 = damage of FedDF or DC-FL minus damage of ClusterFedAvg. HM is the main condition, HSM is secondary; they are never counted together.
   For every contrast: points (registered), percent of the clean score, macro-F1 under attack of both, the difference of these two scores with its own verdict, and
   the difference without attack. A claim needs both scales (rule of the two scales). The rate of the targeted flip has one scale.
   Damage and score can disagree: a method that starts higher can lose more and still end higher. Four readings, counted for macro-F1 results with a claim:
   less damage and ends higher; less damage only; more damage only; more damage and ends lower. A fifth column holds the cases in which the two point in
   opposite directions. Collapsed runs: smallest and largest, as registered.
   Sizes: Small, Medium and Large under attack beside each other, because the mean can hide them.
E2. On 5G-NIDD random flip in HM costs more with server training, and IDS found that distillation erases the rarest class there. Images have no rare class
   (every class has 10 %). This gives a prediction for random flip at 30 % in HM that the data can refute:
   P1  images: neither FedDF nor DC-FL loses a class. Lost = IDS limit, recall falls by at least 50 points and was at least 50 before.
   P2  5G-NIDD: the extra damage of server training lies in the five rare classes (below 2 % of the rows). In the common classes it is not clearly more.
       Refuted if the common classes together show clearly more damage than with ClusterFedAvg.
   P3  images and ToN-IoT: the smaller damage is spread. At least half of the classes have a clearly smaller fall of F1, and none a clearly larger one.
   Measure: F1 per class from recall and precision, rounds 65-96 taken together, mean of the sizes. The parts of all classes add up to the macro-F1 damage by this
   route, which differs a little from the registered one. On 5G-NIDD UDPFlood and Benign are shown apart, because they can hardly be told apart there.
   These IDS values are new and change no frozen number. Even if all three hold, this shows where the difference lies and not why it is there.
   DC-FL server, rounds 65-96: share of rounds in which Large is the teacher, and in which Large teaches and every model is accepted (IDS: 9 to 59 % under attack).
E4. Clean score, damage and score under attack of every method stand side by side in Block 2. Here, as for IDS: in how many comparisons with the other four methods
   a method ends clearly higher or lower in macro-F1 under attack. Four main attacks at 30 %, then all eight settings without FedRolex. Macro-F1 also for the
   targeted flip. Comparisons with FedRolex need the same direction in rounds 33-96. A comparison in which both scores are below 15 % is counted apart: near the
   bottom an order says little. The counts describe the results and are no test. No method is called robust or best.
"""
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import ids_full as f
import ids_lost as lost
import ids_rounds as r
import ids_score as s
import image_attacks as a
import image_base as b
import image_clean as c
import image_core as k
import image_share as h
import image_trust as t

SERVER = ('DCFL-S4', 'FedDF')
METHODS = s.METHODS
RANDOM = 'label_random-30'
ORDER = ('sign_flip-30', 'sign_flip-20', 'sign_flip-10', 'label_random-30', 'label_random-20', 'label_random-10', 'gaussian-30', 'label_targeted-30')
SHOWN = ('ClusterFedAvg', 'HeteroFL', 'FedRolex', 'FedDF', 'DCFL-S4')
PAIR = ('UDPFlood', 'Benign')
READINGS = {('LESS', 'MORE'): 'less damage and ends higher', ('LESS', '-'): 'less damage only', ('MORE', '-'): 'more damage only', ('MORE', 'LESS'): 'more damage and ends lower'}


def name(m):
    return m.replace('DCFL-S4', 'DC-FL')


def h2(condition, m):
    return {(condition, m): 1, (condition, 'ClusterFedAvg'): -1}


# ---------------------------------------------------------------- E1

def contrast(runs, d, condition, m, cell):
    """dict: points, percent (None for a rate), left = difference of macro-F1 under attack, before = difference without attack, claim"""
    terms = h2(condition, m)
    x = k.damage(runs, d, cell, terms)
    y = None if b.targeted(cell) else k.damage(runs, d, cell, terms, relative=True)
    claim = 'collapsed runs' if None in x else '-' if r.verdict(x) not in f.CLEAR else 'yes' if y is None or h.holds(x, y) else 'no: percent'
    return dict(points=x, percent=y, left=k.score(runs, d, cell, terms), before=c.cost(runs, d, terms), claim=claim)


def reading(q):
    """One of READINGS for a macro-F1 result with a claim, else None."""
    if q['claim'] != 'yes' or q['percent'] is None:
        return None
    word = r.verdict(q['left'])
    return READINGS.get((r.verdict(q['points']), word if word in f.CLEAR else '-'), 'damage and score disagree')


def sizes(runs, d, condition, m, cell):
    """Small, Medium, Large under attack, mean of the finished seeds"""
    out = []
    for z in r.SIZES:
        x = [v for q in r.SEEDS if (v := runs.level(d, q, condition, m, cell, z, by_evasion=False)) is not None]
        out.append(st.fmean(x))
    return out


# ---------------------------------------------------------------- E2

def f1(q):
    return 2 * q[0] * q[1] / (q[0] + q[1]) if q[0] + q[1] else 0.


class Classes:
    """Recall and precision per class for the images or for IDS, in one form: table[dataset, seed, condition, method, cell, size][class] = (recall, precision)"""
    def __init__(self, tables=None, ids=None):
        self.table, self.rare = {}, {}
        if tables:
            for (d, q, cond, m, cell, z, window), x in tables.classes.items():
                if window == 'impact':
                    self.table[d, q, cond, 'FedAvg' if m.startswith('FedAvg') else m, cell, z] = x
            self.rare = {d: () for d in b.DATASETS}
        if ids:
            old = lost.Classes(*ids)
            self.table = {key: {n: (v['recall'] or 0., v['precision'] or 0.) for n, v in x.items()} for key, x in old.table.items()}
            self.rare = {d: tuple(n for n, v in old.shares(d).items() if v < lost.RARE) for d in ('5g-nidd', 'ton-iot')}

    def names(self, d):
        return list(next(x for key, x in self.table.items() if key[0] == d))

    def fall(self, d, arm, cell, n, recall=False):
        """Fall of the F1 (or recall) of a class, mean of the sizes, five seeds. None: collapsed."""
        out = []
        for q in r.SEEDS:
            x = [[self.table.get((d, q, *arm, w, z)) for w in ('clean', cell)] for z in r.SIZES]
            out.append(None if any(None in v for v in x) else st.fmean((v[0][n][0] - v[1][n][0]) if recall else f1(v[0][n]) - f1(v[1][n]) for v in x))
        return out

    def extra(self, d, condition, m, cell, names, whole):
        """Extra damage of m over ClusterFedAvg that lies in these classes, in points of macro-F1 over `whole` classes. They add up."""
        x = [[self.fall(d, (condition, v), cell, n) for v in (m, 'ClusterFedAvg')] for n in names]
        return [None if any(None in (u[i], v[i]) for u, v in x) else sum(u[i] - v[i] for u, v in x) / whole for i in range(5)]

    def lost(self, d, arm, cell):
        """(lost class models, learned class models, {class: lost size models})"""
        gone, learned = Counter(), 0
        for q in r.SEEDS:
            for z in r.SIZES:
                x, y = (self.table.get((d, q, *arm, w, z)) for w in ('clean', cell))
                if y:
                    for n in x:
                        learned += x[n][0] >= lost.LOST
                        gone[n] += x[n][0] >= lost.LOST and x[n][0] - y[n][0] >= lost.LOST
        return sum(gone.values()), learned, {n: v for n, v in gone.items() if v}


def spread(data, d, condition, m, cell):
    """(classes with a clearly smaller fall of F1 than ClusterFedAvg, clearly larger, all classes)"""
    word = Counter(r.verdict(data.extra(d, condition, m, cell, [n], 1)) for n in data.names(d))
    return word['LESS'], word['MORE'], len(data.names(d))


def server(tables, d, condition, cell):
    """DC-FL, rounds 65-96, mean of the finished seeds in percent: Large teaches; Small, Medium, Large accepted when not teaching; Large teaches and all accepted"""
    out = {}
    for key in ('teacher_large', 'accept_small', 'accept_medium', 'large_and_all_accepted'):
        x = [float(v) for q in r.SEEDS if not tables.runs[d, q, condition, 'DCFL-S4', cell]['collapse_round'] and (v := tables.runs[d, q, condition, 'DCFL-S4', cell][f'{key}_impact']) != '']
        out[key] = (100 * st.fmean(x), 100 * min(x), 100 * max(x)) if x else None
    return out


# ---------------------------------------------------------------- E4

def ends(runs, d, condition, m, other, cell):
    """'higher', 'lower', '-', 'bottom' (both below 15 %) or 'collapsed runs': macro-F1 under attack of m against another method"""
    terms = {(condition, m): 1, (condition, other): -1}
    x = k.score(runs, d, cell, terms)
    if None in x:
        return 'collapsed runs'
    if max(k.level(runs, d, *arm, cell) for arm in terms) < t.FLOOR:
        return 'bottom'
    if r.verdict(x) not in f.CLEAR or ('FedRolex' in (m, other) and not c.carries(x, k.score(runs, d, cell, terms, c.WHOLE))):
        return '-'
    return 'higher' if r.verdict(x) == 'MORE' else 'lower'


def wins(runs, d, condition, m, cells, others=METHODS):
    return Counter(ends(runs, d, condition, m, o, cell) for cell in cells for o in others if o != m)


# ---------------------------------------------------------------- Markdown

def low(v):
    return h.low(v)


def bounded(runs, d, cell, terms, relative=False):
    return 'smallest {}; largest {}'.format(*(k.cellof(k.damage(runs, d, cell, terms, relative=relative, fill=q)) for q in ('low', 'high')))


def page(runs, tables, ids):
    """Tables for docs/results/IMAGES.md: {name: lines}"""
    out = {}
    for condition in ('HM', 'HSM'):
        lines = ['| Attack | Dataset | Method | Points (registered) | Seeds 42, 211, 307, 509, 701 | % of the clean score | Macro-F1 under attack: method and ClusterFedAvg | Difference under attack | Difference without attack | Claim |', '|---|---|---|---|---|---|---:|---:|---:|---|']
        tab = ['| Attack | Dataset | ' + ' | '.join(name(m) for m in ('ClusterFedAvg', *SERVER)) + ' |', '|---|---|' + '---:|' * 3]
        for cell in ORDER:
            for d in r.DATASETS:
                for m in SERVER:
                    q, terms = contrast(runs, d, condition, m, cell), h2(condition, m)
                    gone = None in q['points']
                    left = [k.level(runs, d, *arm, cell) for arm in terms]
                    lines.append(f"| {t.named(cell)}{', rate' if b.targeted(cell) else ''} | {b.NAMES[d]} | {name(m)} | {bounded(runs, d, cell, terms) if gone and not b.targeted(cell) else k.cellof(q['points'])} | {k.seeds(q['points'])} | "
                                 + ('one scale' if q['percent'] is None else bounded(runs, d, cell, terms, True) if gone else k.cellof(q['percent']))
                                 + f" | {low(left[0])} and {low(left[1])} | {k.seeds(q['left']) if gone else c.bold(q['left'])} | {c.bold(q['before'])} | {q['claim']} |")
                tab.append(f'| {t.named(cell)} | {b.NAMES[d]} | ' + ' | '.join(' / '.join(low(v) for v in sizes(runs, d, condition, m, cell)) for m in ('ClusterFedAvg', *SERVER)) + ' |')
        out[f'H2 {condition}'], out[f'sizes {condition}'] = lines, tab
    lines = ['| Condition | Method | Macro-F1: complete | Clear in points: less / more | With a claim: less / more | ' + ' | '.join(v.capitalize() for v in READINGS.values()) + ' | Damage and score disagree | Rate: less / more of 2 |', '|---|---|---:|---:|---:|' + '---:|' * 6]
    for condition in ('HM', 'HSM'):
        for m in SERVER:
            rows = [(cell, contrast(runs, d, condition, m, cell)) for d in r.DATASETS for cell in ORDER]
            macro, rate = [q for w, q in rows if not b.targeted(w) and None not in q['points']], [q for w, q in rows if b.targeted(w)]
            n, y = Counter(r.verdict(q['points']) for q in macro), Counter(r.verdict(q['points']) for q in macro if q['claim'] == 'yes')
            v, z = Counter(map(reading, macro)), Counter(r.verdict(q['points']) for q in rate)
            lines.append(f"| {condition} | {name(m)} | {len(macro)} of 14 | {n['LESS']} / {n['MORE']} | {y['LESS']} / {y['MORE']} | " + ' | '.join(str(v[w]) for w in (*READINGS.values(), 'damage and score disagree')) + f" | {z['LESS']} / {z['MORE']} |")
    out['counts'] = lines

    images = Classes(tables=tables)
    lines = ['| Random flip 30 %, HM | ' + ' | '.join(name(m) for m in SHOWN) + ' |', '|---|' + '---:|' * 5]
    for data, d, title in [(images, d, b.NAMES[d]) for d in b.DATASETS] + [(ids, '5g-nidd', '5G-NIDD'), (ids, 'ton-iot', 'ToN-IoT')]:
        row = []
        for m in SHOWN:
            n, all_, which = data.lost(d, ('HM', m), RANDOM)
            row.append(f"{n} of {all_}" + (f" ({', '.join(f'{w} {v}' for w, v in sorted(which.items(), key=lambda q: -q[1]))})" if which else ''))
        lines.append(f'| {title}: lost class models | ' + ' | '.join(row) + ' |')
    out['lost'] = lines
    lines = ['| Random flip 30 %, HM | Method | All classes | Rare classes | Common classes | Of these UDPFlood and Benign | Classes with clearly smaller / larger damage |', '|---|---|---|---|---|---|---:|']
    for data, d, title in [(images, d, b.NAMES[d]) for d in b.DATASETS] + [(ids, 'ton-iot', 'ToN-IoT'), (ids, '5g-nidd', '5G-NIDD')]:
        every = data.names(d)
        for m in SERVER:
            x = lambda group: data.extra(d, 'HM', m, RANDOM, group, len(every))
            common = [n for n in every if n not in data.rare[d]]
            less, more, n = spread(data, d, 'HM', m, RANDOM)
            show = lambda v: f'{k.cellof(v)}<br>{k.seeds(v)}'
            lines.append(f"| {title} | {name(m)} | {show(x(every))} | {show(x(data.rare[d])) if data.rare[d] else 'no rare class'} | {show(x(common))} | {show(x(PAIR)) if d == '5g-nidd' else '-'} | {less} / {more} of {n} |")
    out['where'] = lines
    lines = ['| HM, 30 % | Dataset | Method | Classes with clearly smaller / larger damage than ClusterFedAvg | Lost class models: method and ClusterFedAvg |', '|---|---|---|---:|---:|']
    for cell in ('label_random-30', 'sign_flip-30', 'gaussian-30'):
        for d in b.DATASETS:
            for m in SERVER:
                less, more, n = spread(images, d, 'HM', m, cell)
                lines.append(f"| {t.named(cell)} | {b.NAMES[d]} | {name(m)} | {less} / {more} of {n} | {images.lost(d, ('HM', m), cell)[0]} and {images.lost(d, ('HM', 'ClusterFedAvg'), cell)[0]} |")
    out['spread'] = lines
    lines = ['| Condition | Runs | ' + ' | '.join(f'{b.NAMES[d]}: Large teaches, and all accepted' for d in b.DATASETS) + ' |', '|---|---|' + '---:|' * 2]
    for condition in ('HM', 'HSM'):
        for cell in ('clean', *ORDER):
            row = []
            for d in b.DATASETS:
                q = server(tables, d, condition, cell)
                row.append(' ; '.join('-' if q[w] is None else f'{q[w][0]:.0f} % ({q[w][1]:.0f} to {q[w][2]:.0f})' for w in ('teacher_large', 'large_and_all_accepted')))
            lines.append(f"| {condition} | {'without attack' if cell == 'clean' else t.named(cell)} | " + ' | '.join(row) + ' |')
    out['server'] = lines

    for title, cells, methods in (('main', b.MAIN, METHODS), ('all', b.CELLS, s.WITHOUT)):
        lines = ['| Method | ' + ' | '.join(f'{w}, {b.NAMES[d]}' for w in ('HM', 'HSM') for d in b.DATASETS) + ' |', '|---|' + '---:|' * 4]
        for m in methods:
            row = []
            for condition in ('HM', 'HSM'):
                for d in b.DATASETS:
                    n = wins(runs, d, condition, m, cells, methods)
                    full = n['higher'] + n['lower'] + n['-']
                    row.append(f"{n['higher']} / {n['lower']} of {full}" + (f", {n['bottom']} at the bottom" if n['bottom'] else '') + (f", {n['collapsed runs']} incomplete" if n['collapsed runs'] else ''))
            lines.append(f'| {name(m)} | ' + ' | '.join(row) + ' |')
        out[f'ends {title}'] = lines
    lines = ['| Without attack | ' + ' | '.join(f'{w}, {b.NAMES[d]}' for w in ('HM', 'HSM') for d in b.DATASETS) + ' |', '|---|' + '---:|' * 4]
    for m in METHODS:
        row = []
        for condition in ('HM', 'HSM'):
            for d in b.DATASETS:
                word = Counter(r.verdict(c.cost(runs, d, {(condition, m): 1, (condition, o): -1})) for o in METHODS if o != m)
                row.append(f"{st.fmean(c.clean(runs, d, condition, m)):.1f}, {word['MORE']} / {word['LESS']} of 4")
        lines.append(f'| {name(m)} | ' + ' | '.join(row) + ' |')
    out['clean'] = lines
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    home = Path.home()
    path, clients, deep = [Path(q) for q in argv] if argv else (home / 'MHFL-IMAGE-ANALYSIS/img-results.zip', home / 'MHFL-IDS-ANALYSIS/ids-clients.zip', home / 'MHFL-IDS-ANALYSIS/ids-deep.zip')
    tables, ids = t.Tables(path), Classes(ids=(clients, deep))
    print('Rare classes (below 2 % of the rows):', ids.rare)
    with b.images(path) as runs:
        for title, lines in page(runs, tables, ids).items():
            print(f'\n## {title}')
            print('\n'.join(lines))
        data = Classes(tables=tables)
        print('\nCheck of the route by classes, HM, random flip 30 %: registered | by classes')
        for d in b.DATASETS:
            for m in SERVER:
                print(f'  {d:14}{m:8}', r.text(k.damage(runs, d, RANDOM, h2('HM', m))), '|', r.text(data.extra(d, 'HM', m, RANDOM, data.names(d), 10)))
    got = r.Runs(clients)
    for d in ('5g-nidd', 'ton-iot'):
        for m in SERVER:
            print(f'  {d:14}{m:8}', r.text(k.damage(got, d, RANDOM, h2('HM', m))), '|', r.text(ids.extra(d, 'HM', m, RANDOM, ids.names(d), len(ids.names(d)))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
