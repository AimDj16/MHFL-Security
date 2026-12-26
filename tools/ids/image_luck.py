"""Image Block 11 (A5): how many comparisons did we make on the images, and how many clear results would luck give? No significance test.

  python image_luck.py [img-results.zip ids-clients.zip ids-deep.zip]      default: the MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS folders. About one minute.

Same idea and the same counting code as for IDS (ids_luck.luck). A comparison = one difference with five seeds that was judged by the registered rule.
Registered main (40): H1 HM - HOM and H2 HM, the four main attacks at 30 % (IMG-POLICY-v1.1).
Registered secondary, written out from IMG-POLICY-v1.1 and IDS-HYPOTHESES-v1: HSM, 10 and 20 %, HS - HOM, both kinds together, rounds 161-192, every size,
   macro-F1 of the targeted flip, and the loss in percent of the clean score (registered to stand beside every loss).
Exploratory: every image tool is run again, and each set of five seeds that it judges is recorded. A set that is no registered contrast is
   repeat   a registered contrast in other rounds or units, without weak sizes, or with low and high values for a collapsed run
   new      everything else
   A comparison counts once, under its highest label. a minus b and b minus a are the same.
Counted apart, because they compare no conditions or methods: one configuration against its own clean run or with itself over time, scores themselves,
   and values that are above zero by construction. Comparisons without attack also stand apart.
IDS values that the image tools compute again are left out.
Each judged set is recognised by its five values. What is not recognised must have a label in LINES, or the program stops. So nothing is left out silently.
The boosted flip (D3) and the placement test are not complete and are not judged.

Luck: suppose nothing had an effect and every seed went up or down by chance. Then five seeds agree in 1 of 16 comparisons, and the interval must also exclude zero.
Whole seeds are flipped in all comparisons at once. Both image datasets, all methods and all attacks share the runs or the splits of a seed, so this keeps much of the
dependence. The comparisons are not independent. The expected number is a rough guide, and the range over the sign patterns is the more honest number.
With a claim: clear in the same direction in points and in percent of the clean score (rule 6). Both are flipped together. FedRolex also over a whole rotation (rule 1).
"""
import contextlib
import importlib
import io
import itertools
import linecache
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import ids_full as f
import ids_luck as old
import ids_onset as o
import ids_rounds as r
import image_base as b
import image_clean as c
import image_core as k
import image_share as h
import image_sharing as g
import image_time as late
import image_who as who

TOOLS = ('image_trust', 'image_clean', 'image_core', 'image_share', 'image_sharing', 'image_attacks', 'image_methods', 'image_who', 'image_time', 'image_breaks')
SPAN = {'1-32': range(1, 33), '33-64': range(33, 65), '65-96': r.IMPACT, '89-96': range(89, 97), '33-96': c.WHOLE, '97-128': range(97, 129), '129-160': range(129, 161),
        '161-192': b.RESIDUAL, '129-192': g.ROTATION}
ALL = (r.SIZES, *((z,) for z in r.SIZES))
OWN, BUILT, CLEAN, REPEAT, NEW = 'own clean run or itself', 'above zero by construction', 'without attack', 'repeat', 'new'
IDS = 'IDS value'
LINES = [                                                                                    # (tool, part of its lines, label), only for sets that are not recognised
    ('image_clean', 'cost(', CLEAN), ('image_clean', "HS - HOM {k", CLEAN), ('image_clean', 'max(v) - o', CLEAN),
    ('image_clean', 'rank correlation', NEW), ('image_clean', "x['65-96']", NEW), ('image_clean', "'| scores', mean(x), mean(y)", NEW),
    ('image_core', "x[1], whole", NEW), ('image_core', '{way} than {other}', NEW), ('image_core', '(gap, points, percent, left)', NEW),
    ('image_share', 'holds(q[4], q[5])', IDS), ('image_share', 'h.mix(w, x)', NEW), ('image_share', 'without {z', REPEAT),
    ('image_sharing', '', NEW),
    ('image_attacks', "x['fall']", OWN), ('image_attacks', "x['damage']", OWN), ('image_attacks', 'unstable', REPEAT),
    ('image_methods', 'c.cost(', CLEAN), ('image_methods', '', NEW),
    ('image_who', '', NEW), ('image_time', '', NEW), ('image_breaks', '', NEW),
]
MAIN30 = ('label_random-30', 'sign_flip-30')


def compare(runs, d, cell, terms, window=r.IMPACT, sizes=r.SIZES, relative=False, macro=False, fill=None):
    return old.difference(runs, d, cell, terms, window, sizes, True) if macro else k.damage(runs, d, cell, terms, relative=relative, window=window, sizes=sizes, fill=fill)


def contrasts():
    return [(name, m, d, cell, make(m)) for name, methods, make in f.CONTRASTS for m in methods for d in r.DATASETS for cell in b.CELLS]


def registered(runs):
    """[(label, group, five values)], the main comparisons first."""
    out = []
    for name, m, d, cell, terms in contrasts():
        main = name in ('H1 HM - HOM', 'H2 HM') and cell in b.MAIN
        out.append(('main' if main else 'secondary', name, compare(runs, d, cell, terms)))
        out.append(('secondary', 'rounds 161-192', compare(runs, d, cell, terms, b.RESIDUAL)))
        if not b.targeted(cell):
            out += [('secondary', 'in percent of the clean score', compare(runs, d, cell, terms, w, relative=True)) for w in (r.IMPACT, b.RESIDUAL)]
        if name in ('HS - HOM', 'combined'):
            continue
        for w in (r.IMPACT, b.RESIDUAL):
            out += [('secondary', 'single sizes', compare(runs, d, cell, terms, w, z)) for z in ALL[1:]]
            if b.targeted(cell):
                out += [('secondary', 'macro-F1 of the targeted flip', compare(runs, d, cell, terms, w, z, macro=True)) for z in ALL]
    return sorted(out, key=lambda q: q[0] != 'main')


def known(runs):
    """{signature: kind} of everything that is no new comparison: a configuration with itself, constructed values, clean scores, and repeats of registered contrasts."""
    out = {}
    def add(kind, x):
        if any(v is not None for v in x):
            out.setdefault(old.signature(x), kind)
    level = lambda d, arm, cell, w, z, rate=False: [None if None in (x := [runs.level(d, s, *arm, cell, u, w, by_evasion=rate) for u in z]) else st.fmean(x) for s in r.SEEDS]
    for d, arm in itertools.product(r.DATASETS, late.ARMS):
        for cell in ('clean', *b.CELLS):
            for z in ALL:
                x = {w: level(d, arm, cell, v, z) for w, v in SPAN.items()}
                for v in x.values():
                    add(OWN, v)
                for v, u in itertools.permutations(SPAN, 2):
                    add(OWN, o.minus(x[v], x[u]))
                add(OWN, level(d, arm, cell, r.IMPACT, z, True))
        for cell in b.CELLS:
            for z, relative, fill in itertools.product(ALL, (False, True), (None, 'low', 'high')):
                x = {w: k.damage(runs, d, cell, {arm: 1}, relative=relative, window=v, sizes=z, fill=fill) for w, v in SPAN.items()}
                for v in x.values():
                    add(OWN, v)
                for v, u in itertools.permutations(SPAN, 2):
                    add(OWN, o.minus(x[v], x[u]))
            for z, w in itertools.product(ALL, SPAN.values()):
                add(OWN, compare(runs, d, cell, {arm: 1}, w, z, macro=True))
            for measure in g.MEASURES:
                for relative in ((False, True) if measure in g.SCALED else (False,)):
                    for w in (r.IMPACT, c.WHOLE, b.RESIDUAL, g.ROTATION):
                        add(BUILT if measure.startswith('gap') else OWN, g.values(runs, d, *arm, cell, measure, relative=relative, window=w))
    for name, m, d, cell, terms in contrasts():
        for z, w in itertools.product(ALL, SPAN.values()):
            add(CLEAN, c.cost(runs, d, terms, sizes=z, window=w))
            for relative, fill in itertools.product((False, True), (None, 'low', 'high')):
                add(REPEAT, compare(runs, d, cell, terms, w, z, relative=relative, fill=fill))
            if b.targeted(cell):
                add(REPEAT, compare(runs, d, cell, terms, w, z, macro=True))
    return out


def dataset(frame):
    """The nearest dataset name on the way up: of a variable d, or of the first item of a key."""
    while frame:
        v = frame.f_locals.get('d')
        if isinstance(v, str) and v in (*b.DATASETS, '5g-nidd', 'ton-iot'):
            return v
        frame = frame.f_back
    return None


def record(tool, args):
    """[(five values, dataset, lines of the tool from the inside out, functions)] of everything a tool judges while it runs."""
    module, found, judge = importlib.import_module(tool), [], r.verdict

    def spy(x):
        frame, chain, lines = sys._getframe(1), [], []
        first = frame
        while frame and frame.f_code.co_name != 'record':
            name = frame.f_code.co_name
            chain.append(name)
            if Path(frame.f_code.co_filename).stem == tool and not name.startswith('<'):
                lines.append(linecache.getline(frame.f_code.co_filename, frame.f_lineno).strip())
            frame = frame.f_back
        if 'luck' not in chain:
            found.append((tuple(x), dataset(first), ' <- '.join(lines), ' < '.join(v for v in chain if not v.startswith('<'))))
        return judge(x)

    r.verdict = spy
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            module.main([str(v) for v in args])
    finally:
        r.verdict = judge
    return found


def label(tool, line):
    for name, part, kind in LINES:
        if name == tool and part in line:
            return kind
    raise ValueError(f'{tool}: no label for this line: {line}')


def outside(runs):
    """Comparisons that I made by hand in Blocks 7 to 10 and that no tool holds (found by comparing every printed set of five seeds with the tools)."""
    out = []
    for d, cell in itertools.product(r.DATASETS, ('sign_flip-10', 'sign_flip-20')):
        out.append(o.minus(*(g.values(runs, d, condition, 'ClusterFedAvg', cell, 'gap') for condition in ('HSM', 'HM'))))
    if 'cifar10' in r.DATASETS:
        out += [who.small_large(runs, 'cifar10', ('HM', m), 'gaussian-30')[i] for m in ('HeteroFL', 'FedRolex') for i in (0, 1)]
    terms = {('HSM', 'FedRolex'): 1, ('HSM', 'ClusterFedAvg'): -1}
    return out + [k.damage(runs, 'fashion-mnist', 'sign_flip-30', terms, window=w, fill=v) for w in (c.WHOLE, g.ROTATION) for v in ('low', 'high')]


def collect(img, clients, deep):
    """([((label, group), values)], {kind: values}, Counter of sets left out). Each comparison once, under its highest label."""
    with b.images(img) as runs:
        first, kinds, extra = registered(runs), known(runs), outside(runs)
    main = {old.signature(x) for _, _, x in first}
    lists, apart, gone = [((a, n), x) for a, n, x in first], {OWN: [], BUILT: [], CLEAN: []}, Counter()
    needs = {'image_trust': 1, 'image_clean': 1, 'image_attacks': 1, 'image_time': 1, 'image_methods': 3, 'image_who': 3}
    for tool in TOOLS:
        for x, d, line, _ in record(tool, (img, clients, deep)[:needs.get(tool, 2)]):
            q = old.signature(x)
            if q in main:
                continue
            kind = kinds.get(q) or (IDS if d in ('5g-nidd', 'ton-iot') else label(tool, line))
            if kind == IDS:
                gone[tool] += 1
            elif kind in apart:
                apart[kind].append((kind, x))
            else:
                lists.append((('exploratory', kind), x))
    lists += [(('exploratory', NEW), x) for x in extra if old.signature(x) not in main]
    order = {'main': 0, 'secondary': 1, 'exploratory': 2}
    return old.unique(sorted(lists, key=lambda q: (order[q[0][0]], q[0][1] == NEW))), {n: [x for _, x in old.unique(v)] for n, v in apart.items()}, gone


def claims(rows):
    """Like ids_luck.luck for claims. ROWS: [(points, percent or None, whole rotation or None)]. All scales of all rows are flipped together."""
    full = [q for q in rows if not any(v is not None and None in v for v in q)]
    flip = lambda x, signs: None if x is None else [v * u for v, u in zip(x, signs)]
    near = [tuple(None if x is None else [v * (1 if u >= 0 else -1) for v, u in zip(x, q[0])] for x in q) for q in full]
    count = lambda rows_, signs: sum(g.claim(*(flip(x, signs) for x in q)) == 'yes' for q in rows_)
    every = list(itertools.product((1, -1), repeat=5))
    counts = [count(full, v) for v in every if len(set(v)) > 1]                       # the range flips the values as they are, like ids_luck.luck
    return dict(judged=len(full), missing=len(rows) - len(full), clear=count(full, (1,) * 5), luck=sum(count([q], v) for q in full for v in every) / 32, low=min(counts, default=0), high=max(counts, default=0))


def row(runs, d, cell, terms):
    """(points, percent or None, rotation or None) of one contrast, rounds 65-96."""
    return (compare(runs, d, cell, terms), None if b.targeted(cell) else compare(runs, d, cell, terms, relative=True),
            compare(runs, d, cell, terms, c.WHOLE) if any(m == 'FedRolex' for _, m in terms) else None)


def groups(runs):
    """{title: rows}: the registered main contrasts, and the comparisons behind each provisional message."""
    make = {name: (methods, terms) for name, methods, terms in f.CONTRASTS}
    pick = lambda name, cells, but=(): [row(runs, d, cell, make[name][1](m)) for m in make[name][0] if m not in but for d in r.DATASETS for cell in cells]
    rest, macro, rate = [q for q in b.CELLS if q not in b.MAIN], [q for q in b.MAIN if not b.targeted(q)], [q for q in b.MAIN if b.targeted(q)]
    sign = [q for q in b.CELLS if q.startswith('sign_flip')]
    gap = lambda: [(*(g.part(runs, d, 'HSM', 'separation', cell, 'gap', relative=v) for v in (False, True)), None) for d in r.DATASETS for cell in sign]
    return {
        'Registered main, macro-F1': pick('H1 HM - HOM', macro) + pick('H2 HM', macro),
        'Registered main, source-to-target rate': pick('H1 HM - HOM', rate) + pick('H2 HM', rate),
        'Registered main, H1 HM': pick('H1 HM - HOM', b.MAIN), 'Registered main, H2 HM': pick('H2 HM', b.MAIN),
        'Message 1: HS minus HOM, 30 %': pick('HS - HOM', b.MAIN),
        'Message 2: H1 HM, random and sign flip 30 %, no FedRolex': pick('H1 HM - HOM', MAIN30, ('FedRolex',)),
        'Message 3: H1 HSM minus HS, 30 %': pick('H1 HSM - HS', b.MAIN), 'Message 3: the same, 10 and 20 %': pick('H1 HSM - HS', rest),
        'Message 4: gap, ClusterFedAvg HSM minus FedAvg HS, sign flip': gap(),
        'Message 4: what is left, the same two arms, sign flip': [late.left_contrast(runs, d, cell, 'HSM', 'ClusterFedAvg', 'HS', 'FedAvg')[:3] for d in r.DATASETS for cell in sign],
        'Message 5: H2 HM, random flip 30 %': pick('H2 HM', ('label_random-30',)), 'Message 5: H2 HM, all attacks and shares': pick('H2 HM', b.CELLS),
    }


def tables(lists, apart, rows):
    """Markdown lines for docs/results/IMAGES.md."""
    line = lambda name, q: f"| {name} | {q['judged']:,} | {q['missing']} | {q['clear']:,} | {q['luck']:.1f} | {q['low']} to {q['high']} | {q['strong']:,} | {q['luck_strong']:.1f} |"
    first = ['| Comparisons | Judged | Not judged (collapsed runs) | Clear | Clear by luck | Range over the sign patterns | Clear and strong | The same by luck |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for title in ('main', 'secondary', 'exploratory'):
        first.append(line(f'**{title.capitalize()}**', old.luck([x for q, x in lists if q[0] == title])))
        for n in dict.fromkeys(q[1] for q, _ in lists if q[0] == title):
            first.append(line(n, old.luck([x for q, x in lists if q == (title, n)])))
    second = [first[0], first[1], *(line(n, old.luck(x)) for n, x in apart.items())]
    third = ['| Comparisons | Judged | Not judged | Clear in points | By luck | With a claim | By luck | Range over the sign patterns |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for n, x in rows.items():
        q, v = old.luck([y[0] for y in x]), claims(x)
        third.append(f"| {n} | {q['judged']} | {q['missing']} | {q['clear']} | {q['luck']:.1f} | {v['clear']} | {v['luck']:.1f} | {v['low']} to {v['high']} |")
    return {'counts': first, 'apart': second, 'claims': third}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ids = Path.home() / 'MHFL-IDS-ANALYSIS'
    paths = [Path(v) for v in argv] or [Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip', ids / 'ids-clients.zip', ids / 'ids-deep.zip']
    lists, apart, gone = collect(*paths)
    with b.images(paths[0]) as runs:
        rows = groups(runs)
    for name, lines in tables(lists, apart, rows).items():
        print(f'\n## {name}\n' + '\n'.join(lines))
    print('\nIDS values computed again and left out:', dict(gone))
    return 0


if __name__ == '__main__':
    sys.exit(main())
