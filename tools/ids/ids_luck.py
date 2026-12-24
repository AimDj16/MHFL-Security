"""Question A5: how many comparisons did we make, and how many clear results would luck give? No significance test.

  python ids_luck.py [FOLDER]      default: MHFL-IDS-ANALYSIS in the user folder; needs ids-clients.zip, ids-deep.zip and ids-dcfl.zip. About one minute.

A comparison = one difference with five seeds that was judged by the registered rule (all five seeds agree, the 95 % t interval excludes zero).
Registered main and secondary: written out below from IDS-HYPOTHESES-v1, IDS-ANALYSIS-v1 and IDS-DCFL-V0-v1.
Exploratory: every analysis tool is run again, and each set of five seeds that it judges is recorded with the line of code that asked for it.
LABELS says what each line is. '' means every other line of the tool, counted as a comparison (or, for ids_who.py, set aside).
A line without any label stops the program, so no comparison can be left out silently. OUTSIDE holds those made outside the tools.
The same comparison is counted once, under its highest label; a minus b and b minus a are the same.
Not counted as comparisons: damage of one configuration against its own clean run, and values that are above zero by construction.

Luck: suppose nothing had an effect and every seed went up or down by chance. Then five seeds agree in 2 of the 32 sign patterns, 1 of 16.
The interval must also exclude zero, so the expected number is 1/16 of the comparisons whose values are close enough to each other.
Whole seeds are flipped in all comparisons at once. This keeps the dependence: HM and HSM share seeds, data and attackers.
"""
import contextlib
import importlib
import io
import itertools
import linecache
import statistics as st
import sys
from pathlib import Path

import ids_full as f
import ids_rounds as r

CLEAR = ('MORE', 'LESS')
MAIN = ('sign_flip-30', 'label_random-30', 'label_toward_benign-30')
LATER = range(225, 257)
OWN, BUILT, REPEAT, NEW, SKIP = 'own clean run', 'above zero by construction', 'repeat', 'new', 'not a comparison'
LABELS = {
    'ids_full': [('r.luck', SKIP), ('', REPEAT)],                                            # the same contrasts in other rounds
    'ids_combined': [('r.luck', SKIP), ("{fill:5}'", REPEAT), ('relative', NEW), ('both against neither', NEW), ("r.verdict(x)", NEW), ('r.text(v)', NEW)],
    'ids_share': [('r.luck', SKIP), ('r.text(x[p])', OWN), ('mix(w, x)', NEW), ('HSM - HS', REPEAT)],
    'ids_score': [('rank correlation', NEW), ('', NEW)],
    'ids_onset': [("{cell:24}{d:8}", OWN), ('growth, share of the clean score', REPEAT), ("{n:14}", None)],     # None: see function
    'ids_recovery': [("{n:18}", OWN), ('rounds 129-256', OWN), ("{cell} {d} {c} {m}'", OWN), ("{name}, {cell}", NEW)],
    'ids_hidden': [('source', OWN), ("{n:8}'", None)],
    'ids_sharing': [('', NEW)],
    'ids_who': [('clients minus sizes', NEW), ('different minus same', NEW), ('', BUILT)],
    'ids_validation': [("damage {m}", OWN), ('', NEW)],
    'ids_lost': [('', NEW)],
}


def signature(x):
    """The same for a minus b and b minus a."""
    x = tuple(None if v is None else round(v, 6) + 0. for v in x)
    first = next((v for v in x if v), 0)
    return tuple(None if v is None else -v + 0. for v in x) if first < 0 else x


def registered(runs, ablation=None):
    """[(label, group, five values)], the main comparisons first."""
    out = []
    for name, methods, make in f.CONTRASTS:
        for m, d, cell in itertools.product(methods, r.DATASETS, f.CELLS):
            terms = make(m)
            mixed = name in ('H1 HM - HOM', 'H2 HM')
            out.append(('main' if mixed and cell in MAIN else 'secondary', name, f.values(runs, d, cell, terms)))
            out.append(('secondary', 'rounds 225-256', f.values(runs, d, cell, terms, LATER)))
            if name in ('HS - HOM', 'combined'):
                continue
            for sizes in (r.SIZES, *((z,) for z in r.SIZES)):
                for window in (r.IMPACT, LATER):
                    if len(sizes) == 1:
                        out.append(('secondary', 'single sizes', difference(runs, d, cell, terms, window, sizes)))
                    if r.evasion(cell):
                        out.append(('secondary', 'macro-F1 of the flips to Benign', difference(runs, d, cell, terms, window, sizes, True)))
    if ablation:
        import ids_validation as v
        out += [('secondary', 'DC-FL without validation', v.difference(ablation, d, c, cell, window=w))
                for c, d, cell, w in itertools.product(('HM', 'HSM'), r.DATASETS, v.CELLS, (v.IMPACT, v.LATER))]
    return sorted(out, key=lambda q: q[0] != 'main')


def difference(runs, d, cell, terms, window, sizes, macro=False):
    """Weighted damage for some sizes. macro: macro-F1 also for the flips to Benign."""
    out = []
    for s in r.SEEDS:
        total = 0.
        for (c, m), w in terms.items():
            if macro:
                a, b = ([runs.level(d, s, c, m, k, z, window, by_evasion=False) for z in sizes] for k in ('clean', cell))
                x = None if None in a + b else st.fmean(a) - st.fmean(b)
            else:
                x = runs.damage(d, s, c, m, cell, window, sizes=sizes)
            total = None if total is None or x is None else total + w * x
        out.append(total)
    return out


def kind(tool, line, function):
    for part, label in LABELS[tool]:
        if part in line:
            return label if label else OWN if function == 'own' else NEW
    raise ValueError(f'{tool}: no label for this line: {line}')


def record(tool, folder):
    """[(kind, five values)] of everything a tool judges while it runs."""
    module, found, judge = importlib.import_module(tool), [], r.verdict

    def spy(x):
        frame, lines = sys._getframe(1), []
        while frame and len(lines) < 2:
            name = Path(frame.f_code.co_filename).stem
            if name == tool and frame.f_code.co_name != 'stays':
                text = linecache.getline(frame.f_code.co_filename, frame.f_lineno).strip()
                if 'lambda' not in text:
                    lines.append((text, frame.f_locals))
            frame = frame.f_back
        if lines:
            text, names = lines[0]
            # the two tools that print single configurations and differences with the same words: differences have an upper and a lower arm
            own = tool == 'ids_onset' and 'upper' not in names or tool == 'ids_hidden' and 'pairs' not in names
            found.append((kind(tool, text, 'own' if own else ''), tuple(x)))
        return judge(x)

    r.verdict = spy
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            module.main([str(folder)])
    finally:
        r.verdict = judge
    return found


def outside(folder, runs):
    """Comparisons made in the analysis but not printed by a tool."""
    import ids_lost as w
    import ids_onset as o
    import ids_sharing as c6
    import ids_who as who
    data, clients, out = w.Classes(folder / 'ids-clients.zip', folder / 'ids-deep.zip'), who.Clients(folder / 'ids-clients.zip', folder / 'ids-deep.zip'), []
    main, sign = ('label_random-30', 'sign_flip-30', 'sign_flip-20'), ('sign_flip-30', 'sign_flip-20', 'sign_flip-10')
    fall = lambda d, c, m, cell, z, k: [data.fall(d, s, c, m, cell, z, k) for s in r.SEEDS]
    lost = lambda d, m, cell: [None if (x := w.records(data, d, 'HSM', m, cell, s)) is None else sum(q['lost'] for q in x) for s in r.SEEDS]
    size = lambda d, c, m, cell, z: [runs.damage(d, s, c, m, cell, sizes=(z,)) for s in r.SEEDS]
    for d in r.DATASETS:
        for c, m in itertools.product(('HM', 'HSM'), w.METHODS[1:]):
            for cell, k, z in itertools.product(main, data.classes(d), r.SIZES):                                  # F4, every class and size
                out.append(o.minus(fall(d, c, m, cell, z, k), fall(d, c, 'ClusterFedAvg', cell, z, k)))
        for m in w.METHODS[1:]:
            out += [o.minus(lost(d, m, cell), lost(d, 'ClusterFedAvg', cell)) for cell in (*sign, 'label_random-30')]      # F4, lost classes per run
            out += [c6.sharing(runs, d, 'HSM', m, cell, k) for cell in sign for k in ('mean', 'best size', 'worst size', 'spread')]   # C6, all methods
        for (c, m), cell in itertools.product(w.CONFIGS + tuple((c, m) for c in ('HM', 'HSM') for m in w.METHODS[1:]), main[:2]):
            out.append(o.minus(size(d, c, m, cell, 'small'), size(d, c, m, cell, 'large')))                          # section 6, Small minus Large
        for c, m in w.CONFIGS:
            x, y = ([runs.damage(d, s, c, m, k) for s in r.SEEDS] for k in ('boosted_target-30', 'label_toward_benign-30'))
            out.append(o.minus(x, y))                                                                              # D3, boosted against plain flip
        for cell in sign[:2]:                                                                                      # section 7, three worst honest clients
            a = [[st.fmean(st.fmean(sorted(clients.accuracy[d, s, c, 'FedAvg', 'clean', z].values())[:3])
                           - st.fmean(sorted(clients.accuracy[d, s, c, 'FedAvg', cell, z].values())[:3]) for z in r.SIZES) for s in r.SEEDS] for c in ('HS', 'HOMO')]
            out.append(o.minus(*a))
    for cell, m, z in itertools.product(('label_random-20', 'label_random-10'), w.METHODS[1:], ('small', 'large')):          # ICMPFlood at other shares
        out.append(o.minus(fall('5g-nidd', 'HM', m, cell, z, 'ICMPFlood'), fall('5g-nidd', 'HM', 'ClusterFedAvg', cell, z, 'ICMPFlood')))
    for c, m, d, cell in itertools.product(('HM', 'HSM'), c6.SHARING, r.DATASETS, f.CELLS):                             # EXPLORATORY in ids_analysis.py
        terms = {(c, m): 1, (c, 'ClusterFedAvg'): -1}
        for sizes, window in itertools.product((r.SIZES, *((z,) for z in r.SIZES)), (r.IMPACT, LATER)):
            out += [difference(runs, d, cell, terms, window, sizes, macro) for macro in ((False, True) if r.evasion(cell) else (False,))]
    return out


def unique(lists):
    """Drop repeated comparisons. LISTS: [(label, values)], the highest label first."""
    seen, out = set(), []
    for label, x in lists:
        k = signature(x)
        if k not in seen:
            seen.add(k)
            out.append((label, list(x)))
    return out


def grade(x):
    return {'5': 'strong', '4': 'moderate', '3': 'moderate'}.get(f.stays(x)[:1], 'weak') if r.verdict(x) in CLEAR else ''


def luck(xs):
    """dict: comparisons, without five seeds, clear, strong, both expected by luck, and the range over the other 30 sign patterns."""
    full = [x for x in xs if None not in x]
    near = [[abs(v) for v in x] for x in full]
    counts = [sum(r.verdict([v * s for v, s in zip(x, signs)]) in CLEAR for x in full)
              for signs in itertools.product((1, -1), repeat=5) if len(set(signs)) > 1]
    return dict(judged=len(full), missing=len(xs) - len(full), clear=sum(r.verdict(x) in CLEAR for x in full), strong=sum(grade(x) == 'strong' for x in full),
                luck=sum(r.verdict(x) in CLEAR for x in near) / 16, luck_strong=sum(grade(x) == 'strong' for x in near) / 16,
                low=min(counts, default=0), high=max(counts, default=0))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    folder = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    import ids_validation as v
    runs = r.Runs(folder / 'ids-clients.zip')
    reg = registered(runs, v.Ablation(folder / 'ids-dcfl.zip'))
    lists = [(('main' if a == 'main' else 'secondary', b), x) for a, b, x in reg]
    aside = {OWN: [], BUILT: []}
    for tool in LABELS:
        for k, x in record(tool, folder):
            if k in aside:
                aside[k].append((k, x))
            elif k != SKIP:
                lists.append((('exploratory', k), x))
        print(f'{tool} read', flush=True)
    lists += [(('exploratory', NEW), x) for x in outside(folder, runs)]
    order = {'main': 0, 'secondary': 1, 'exploratory': 2}
    lists = unique(sorted(lists, key=lambda q: (order[q[0][0]], q[0][1] == NEW)))              # a repeat of a registered contrast stays a repeat
    head = f"{'':46}{'judged':>8}{'no five':>8}{'clear':>7}{'luck':>7}{'range':>11}{'strong':>8}{'luck':>7}"
    show = lambda name, xs: print(f"{name:46}{(q := luck(xs))['judged']:8}{q['missing']:8}{q['clear']:7}{q['luck']:7.1f}{q['low']:6}-{q['high']:<4}{q['strong']:8}{q['luck_strong']:7.1f}")
    print('\n' + head)
    for label in order:
        show(label.upper(), [x for k, x in lists if k[0] == label])
        for group in dict.fromkeys(k[1] for k, _ in lists if k[0] == label):
            show('  ' + group, [x for k, x in lists if k == (label, group)])
    show('ALL', [x for _, x in lists])
    print('\nCounted apart')
    for k, xs in aside.items():
        show(k, [x for _, x in unique(xs)])
    print('\nRegistered contrasts, mean of the sizes, rounds 65-96, by share (30 % with the three main attacks, then every other cell)')
    for name, methods, make in f.CONTRASTS:
        for title, cells in (('three main attacks, 30 %', MAIN), ('all other attacks and shares', [c for c in f.CELLS if c not in MAIN])):
            show(f'  {name}, {title}', [f.values(runs, d, c, make(m)) for m in methods for d in r.DATASETS for c in cells])
    return 0


if __name__ == '__main__':
    sys.exit(main())
