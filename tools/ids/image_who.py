"""Images, Block 8: which size pays (F1), does the worst size follow the data of its group, and which classes are lost and did attackers own them (F4).

  python image_who.py [img-results.zip] [ids-clients.zip] [ids-deep.zip]      default: MHFL-IMAGE-ANALYSIS and MHFL-IDS-ANALYSIS in the user folder

Definitions, written and pushed before this tool was run on the results.
Known before: mean damage of every size under sign and random flip (Block 4), the worst size per run under sign flip (Block 5), that both image datasets use the same
   client splits (limits), IDS sections 6 and 7b. Not known: every Small minus Large verdict, who owns which class in which group, every lost class except in HM
   under three attacks (Block 7).

Both image datasets use the same five splits. So the 15 groups (five seeds, three sizes) are the same on both. They are 15 groups measured twice, not 30.

F1. As for IDS: damage of Small minus damage of Large, same run. Positive: Small pays more. A claim needs both scales, for FedRolex also rounds 33-96.
   In HOM and HS every size is trained by the same 30 clients, so there only the size differs. In HM and HSM each size has its own ten clients.
   Worst size per run: most damage in points, most damage in percent of the clean score, lowest macro-F1 under attack. Always with method, dataset and measure.
   Gap (worst minus best size) in HOM, HM, HS and HSM side by side: size alone, ten clients alone, non-IID data alone, all together.
Does the worst size follow the data of its group? ClusterFedAvg in HSM, because only the group trains its model.
   The attackers' share of the ROWS cannot be used: every client has the same number of rows and every group the same number of attackers, so it is exactly
   10, 20 or 30 % in every group (checked by the tool). Used instead, from the training rows only:
      ownership     (main) mean over the ten classes of the part of the class's rows in the group that attackers hold. Macro-F1 weights every class the same
      owned classes number of classes of which attackers hold more than half (IDS limit of F4)
      clean score   macro-F1 without attack, the other possible reason: who has more can lose more
   Per seed: is the group with the highest value the worst size? Luck gives 1.7 of 5. Also the rank correlation over the 15 groups and inside each seed.
   Rule, fixed here: "the worst size follows the group's ownership" only if the most owned group is the worst size in at least 4 of 5 seeds, in points and in
   percent, on both datasets, under sign flip 10 % and random flip 30 %. By luck a single count reaches 4 or 5 in 4.5 % of the cases. Anything less: not shown.
   Sign flip at 20 and 30 % is shown but does not count: most groups are at the bottom there (Block 5).
   The same test on 5G-NIDD and ToN-IoT, whose splits are their own. These values are new and change no frozen IDS number.
F4. IDS definitions (ids_lost.py) with the same code. No class is rare, so only ownership is asked.
   owned    attackers hold more than half of the class's rows among the clients that train the model: all 30 for FedAvg, the ten of the size for ClusterFedAvg
   learned  clean recall at least 50 %.   lost  recall falls by at least 50 points and the class was learned
   Ownership effect: mean fall in recall of owned minus not owned classes, learned classes only, inside a run, then five seeds. A seed without such a class is
   left out, and then there is no interval. Rank correlation of the fall with ownership inside each run. Lost by all three sizes: per method.
   Where almost every learned class is lost, ownership cannot show anything. The counts stand beside every value.
   The targeted flip names its class and is not used here.
Added after the first run (exploratory): how far the mean ownership of the groups varies on every dataset, because a reason that hardly varies cannot show itself.
   The rule applied to IDS.
   Whether both image datasets name the same group as the worst one. They share the split, so if the split decided, they should agree. Luck gives 1.7 of 5.
   Every Small minus Large result with a claim, with interval, seeds and strength.
   Gaussian noise as a check: it uses no label of the attackers, so ownership should not matter there (not written down before the run).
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
import image_sharing as g
import image_trust as t

ARMS = s.CONFIGS
ALONE = ('HSM', 'ClusterFedAvg')
MACRO = [q for q in b.CELLS if not b.targeted(q)]
TESTED = ('sign_flip-10', 'label_random-30', 'label_random-20', 'label_random-10', 'gaussian-30', 'sign_flip-20', 'sign_flip-30')
COUNTS = ('sign_flip-10', 'label_random-30')                                # the two attacks of the rule
REASONS = ('ownership', 'owned classes', 'clean score')


class Images(lost.Classes):
    """The image tables in the form of ids_lost, so that its functions run unchanged."""
    def __init__(self, tables):
        self.table, self.count = {}, {}
        for (d, q, cond, m, cell, z, window), x in tables.classes.items():
            if window == 'impact':
                self.table[d, q, cond, 'FedAvg' if m.startswith('FedAvg') else m, cell, z] = {n: dict(recall=v[0], precision=v[1]) for n, v in x.items()}
        for (d, q, split), rows in tables.held.items():
            for _, z, level, n, v in rows:
                self.count.setdefault((d, q, split, n), []).append((z, float(level), v))


# ---------------------------------------------------------------- F1

def small_large(runs, d, arm, cell):
    """(Small minus Large in points, in percent or None, whole rotation for FedRolex or None)"""
    def x(relative, window=r.IMPACT):
        pair = [[runs.damage(d, q, *arm, cell, window, sizes=(z,), relative=relative) for q in r.SEEDS] for z in ('small', 'large')]
        return [None if None in q else q[0] - q[1] for q in zip(*pair)]
    return x(False), None if b.targeted(cell) else x(True), x(False, c.WHOLE) if arm[1] == 'FedRolex' else None


def verdict(x, y, whole):
    """'small', 'large' (pays more, with a claim), 'one scale', '-' or 'collapsed runs'. One scale: clear in points, but not in percent or, for FedRolex, not over a whole rotation"""
    word = g.claim(x, y, whole)
    return {'yes': 'small' if r.verdict(x) == 'MORE' else 'large', '-': '-', 'collapsed runs': word}.get(word, 'one scale')


def gap(runs, d, arm, cell):
    x = g.values(runs, d, *arm, cell, 'gap')
    return h.mean(x), sum(v is not None and v >= k.WIDE for v in x), 5 - x.count(None)


# ---------------------------------------------------------------- the group's data

def equal_rows(data, d):
    """Attackers' share of the rows in every group, as a set of rounded values per attacker share."""
    out = {}
    for p in (10, 20, 30):
        for q in r.SEEDS:
            for z in r.SIZES:
                x = [v for n in data.classes(d) for v in data.group(d, q, 'HSM', n, z)]
                out.setdefault(p, set()).add(round(100 * sum(v[2] for v in x if v[1] <= p) / sum(v[2] for v in x), 1))
    return out


def ownership(data, d, q, z, percent):
    """(mean ownership of the classes in %, number of owned classes) of one group. Classes without a row in the group are left out."""
    x = [v for n in data.classes(d) if (v := data.owned(d, q, 'HSM', n, percent, z)) is not None]
    return st.fmean(x), sum(v > lost.OWNED for v in x)


def groups(runs, data, d, cell, arm=ALONE):
    """One dict per group (seed and size): the three possible reasons and the three outcomes. A collapsed run is left out."""
    out, percent = [], int(cell.rsplit('-', 1)[1])
    for q in r.SEEDS:
        for z in r.SIZES:
            x = [runs.damage(d, q, *arm, cell, sizes=(z,), relative=v) for v in (False, True)]
            if None not in x:
                own, n = ownership(data, d, q, z, percent)
                out.append({'seed': q, 'size': z, 'ownership': own, 'owned classes': n, 'clean score': runs.level(d, q, *arm, 'clean', z, by_evasion=False),
                            'points': x[0], 'percent': x[1], 'left': runs.level(d, q, *arm, cell, z, by_evasion=False)})
    return out


def first(x, by, low=False):
    """Sizes with the highest (low: lowest) value. More than one if they are equal."""
    top = (min if low else max)(v[by] for v in x)
    return {v['size'] for v in x if v[by] == top}


def follows(rows, reason, outcome='points'):
    """(seeds in which the group with the highest value of the reason is the worst size, seeds). An equal highest value counts by its part."""
    hit = n = 0.
    for q in r.SEEDS:
        x = [v for v in rows if v['seed'] == q]
        if len(x) == 3:
            top, worst = first(x, reason), first(x, outcome, low=outcome == 'left')
            hit, n = hit + len(top & worst) / len(top), n + 1
    return hit, int(n)


def inside(rows, reason, outcome='points'):
    """Rank correlation of reason and outcome inside each seed (three groups), one value per seed. None: equal values or a collapsed run."""
    out = []
    for q in r.SEEDS:
        x = [v for v in rows if v['seed'] == q]
        out.append(lost.rank([v[reason] for v in x], [v[outcome] for v in x]) if len(x) == 3 else None)
    return out


def room(data, d, percent):
    """(lowest and highest mean ownership of the 15 groups, mean over the seeds of highest minus lowest group)"""
    x = {(q, z): ownership(data, d, q, z, percent)[0] for q in r.SEEDS for z in r.SIZES}
    return min(x.values()), max(x.values()), st.fmean(max(x[q, z] for z in r.SIZES) - min(x[q, z] for z in r.SIZES) for q in r.SEEDS)


def agree(one, two, outcome='points'):
    """(seeds in which both datasets have the same worst size, seeds complete on both). One and two: results of groups()."""
    pick = lambda rows, q: [v for v in rows if v['seed'] == q]
    both = [q for q in r.SEEDS if len(pick(one, q)) == len(pick(two, q)) == 3]
    return sum(bool(first(pick(one, q), outcome, low=outcome == 'left') & first(pick(two, q), outcome, low=outcome == 'left')) for q in both), len(both)


def shown(found):
    """The rule: found = {(dataset, cell, scale): seeds}. True only if every count of the rule is at least 4."""
    return all(v >= 4 for v in found.values())


# ---------------------------------------------------------------- Markdown

def trio(n):
    return ' / '.join(str(n[z]) for z in r.SIZES)


def number(v):
    return '-' if v is None else f'{v:+.2f}'


def count(v):
    return f'{v:.0f}' if v == int(v) else f'{v:.1f}'


def group_table(sources):
    """Test of the group's data. sources: [(runs, data, dataset, title)]"""
    lines = ['| Dataset | Attack | Possible reason | Highest value is the worst size: points | percent | lowest macro-F1 | Rank correlation with the damage in points, 15 groups | with the damage in % | Mean inside a seed, points | in % | Groups below 15 % |',
             '|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for runs, data, d, title in sources:
        for cell in TESTED:
            x = groups(runs, data, d, cell)
            for reason in REASONS:
                hits = [follows(x, reason, w) for w in ('points', 'percent', 'left')]
                near = [[v for v in inside(x, reason, w) if v is not None] for w in ('points', 'percent')]
                lines.append(f"| {title} | {t.named(cell)} | {reason} | " + ' | '.join(f'{count(u)} of {n}' for u, n in hits) + ' | '
                             + ' | '.join(number(lost.rank([v[reason] for v in x], [v[w] for v in x])) for w in ('points', 'percent')) + ' | '
                             + ' | '.join(number(st.fmean(v) if v else None) for v in near) + f" | {sum(v['left'] < t.FLOOR for v in x)} of {len(x)} |")
    return lines


def group_list(sources, cell):
    """Every group: ownership, owned classes, clean score, damage and macro-F1 under attack."""
    lines = ['| Dataset | Seed | ' + ' | '.join(f'{z.title()}: ownership, owned classes, clean, damage, left' for z in r.SIZES) + ' | Most owned | Worst (points) | Worst (percent) |', '|---|---:|' + '---|' * 6]
    for runs, data, d, title in sources:
        x = groups(runs, data, d, cell)
        for q in r.SEEDS:
            y = [v for v in x if v['seed'] == q]
            if len(y) == 3:
                name = lambda v: ', '.join(z.title() for z in r.SIZES if z in v)
                lines.append(f'| {title} | {q} | ' + ' | '.join(f"{v['ownership']:.0f} %, {v['owned classes']}, {v['clean score']:.0f}, {v['points']:.0f} ({v['percent']:.0f} %), {h.low(v['left'])}" for v in y)
                             + f" | {name(first(y, 'ownership'))} | {name(first(y, 'points'))} | {name(first(y, 'percent'))} |")
    return lines


def page(runs, tables, old, ids):
    """Tables for docs/results/IMAGES.md: {name: lines}. old: ids_rounds.Runs of IDS, ids: ids_lost.Classes of IDS"""
    out, data = {}, Images(tables)
    lines = ['| Attack | Dataset | ' + ' | '.join(a.label(q) for q in ARMS) + ' |', '|---|---|' + '---:|' * len(ARMS)]
    total, claims = {}, ['| Attack | Dataset | Method | Small minus Large, points | Seeds 42, 211, 307, 509, 701 | In % of the clean score |', '|---|---|---|---|---|---|']
    for cell in b.CELLS:
        for d in r.DATASETS:
            row = f"| {t.named(cell)}{', rate' if b.targeted(cell) else ''} | {b.NAMES[d]} |"
            for arm in ARMS:
                x, y, whole = small_large(runs, d, arm, cell)
                word = verdict(x, y, whole)
                got = [v for v in x if v is not None]
                total.setdefault((arm, b.targeted(cell)), Counter())[word] += 1
                row += f" {'**' if word in r.SIZES else ''}{st.fmean(got):+.1f}{'**' if word in r.SIZES else ''}{f' (n = {len(got)})' if len(got) < 5 else ''}{' no claim' if word == 'one scale' else ''} |"
                if word in r.SIZES:
                    claims.append(f'| {t.named(cell)} | {b.NAMES[d]} | {a.label(arm)} | {k.cellof(x, whole)} | {k.seeds(x)} | ' + ('rate' if y is None else k.cellof(y)) + ' |')
            lines.append(row)
    out['small minus large'], out['claims'] = lines, claims
    lines = ['| Macro-F1 attacks, both datasets, of 14 | ' + ' | '.join(a.label(q) for q in ARMS) + ' |', '|---|' + '---:|' * len(ARMS)]
    for word, title in (('small', 'Small pays more, with a claim'), ('large', 'Large pays more, with a claim'), ('one scale', 'Clear in points, but no claim'), ('-', 'No clear direction'), ('collapsed runs', 'Collapsed runs')):
        lines.append(f'| {title} | ' + ' | '.join(str(total[arm, False][word]) for arm in ARMS) + ' |')
    out['size counts'] = lines
    lines = ['| Attack | Dataset | HOM FedAvg: size alone | HM ClusterFedAvg: ten clients, IID | HS FedAvg: size alone, non-IID | HSM ClusterFedAvg: ten clients, non-IID |', '|---|---|---:|---:|---:|---:|']
    for cell in MACRO:
        for d in r.DATASETS:
            lines.append(f'| {t.named(cell)} | {b.NAMES[d]} | ' + ' | '.join('{:.1f}, {} of {}'.format(*gap(runs, d, arm, cell)) for arm in (('HOMO', 'FedAvg'), ('HM', 'ClusterFedAvg'), ('HS', 'FedAvg'), ALONE)) + ' |')
    out['gap'] = lines
    lines = ['| Attack | Dataset | Method | Most damage, points | Most damage, % | Lowest macro-F1 |', '|---|---|---|---:|---:|---:|']
    for cell in ('sign_flip-10', 'label_random-30', 'gaussian-30'):
        for d in r.DATASETS:
            for arm in ARMS:
                if arm[0] in ('HS', 'HSM'):
                    row = [Counter() for _ in range(3)]
                    for q in r.SEEDS:
                        x = [dict(size=z, points=runs.damage(d, q, *arm, cell, sizes=(z,)), percent=runs.damage(d, q, *arm, cell, sizes=(z,), relative=True), left=runs.level(d, q, *arm, cell, z, by_evasion=False)) for z in r.SIZES]
                        for n, w in zip(row, ('points', 'percent', 'left')):
                            n.update(first(x, w, low=w == 'left'))
                    lines.append(f'| {t.named(cell)} | {b.NAMES[d]} | {a.label(arm)} | ' + ' | '.join(map(trio, row)) + ' |')
    out['worst'] = lines

    images = [(runs, data, d, b.NAMES[d]) for d in b.DATASETS]
    other = [(old, ids, '5g-nidd', '5G-NIDD'), (old, ids, 'ton-iot', 'ToN-IoT')]
    out['group test'], out['group test IDS'] = group_table(images), group_table(other)
    for cell in COUNTS:
        out[f'groups {cell}'] = group_list(images, cell)
    test = lambda sources: {(d, cell, w): follows(groups(v, u, d, cell), 'ownership', w)[0] for v, u, d, _ in sources for cell in COUNTS for w in ('points', 'percent')}
    found, found_ids = test(images), test(other)
    lines = ['| Rule: the most owned group is the worst size, seeds of 5 | ' + ' | '.join(f'{t.named(cell)}, {w}' for cell in COUNTS for w in ('points', 'percent')) + ' |', '|---|' + '---:|' * 4]
    lines += [f'| {b.NAMES[d]} | ' + ' | '.join(count(found[d, cell, w]) for cell in COUNTS for w in ('points', 'percent')) + ' |' for d in b.DATASETS]
    lines.append(f"| Shown (every count at least 4)? | {'yes' if shown(found) else 'no'} | | | |")
    for _, _, d, title in other:
        lines.append(f'| {title} (new values, own splits) | ' + ' | '.join(count(found_ids[d, cell, w]) for cell in COUNTS for w in ('points', 'percent')) + ' |')
    out['rule'] = lines
    lines = ['| Both image datasets have the same worst size, seeds | Points | Percent | Lowest macro-F1 |', '|---|---:|---:|---:|']
    for cell in TESTED:
        x, y = (groups(runs, data, d, cell) for d in b.DATASETS)
        lines.append(f'| {t.named(cell)} | ' + ' | '.join('{} of {}'.format(*agree(x, y, w)) for w in ('points', 'percent', 'left')) + ' |')
    out['agree'] = lines
    lines = ['| Mean ownership of the 15 groups | ' + ' | '.join(f'{p} % attackers: lowest to highest; mean gap inside a seed' for p in (10, 30)) + ' |', '|---|---:|---:|']
    for title, u, d in (('CIFAR-10 and Fashion-MNIST (same splits)', data, 'cifar10'), ('5G-NIDD', ids, '5g-nidd'), ('ToN-IoT', ids, 'ton-iot')):
        lines.append(f'| {title} | ' + ' | '.join('{:.0f} to {:.0f} %; {:.0f} points'.format(*room(u, d, p)) for p in (10, 30)) + ' |')
    out['room'] = lines
    lines = ['| Mean ownership of the groups, five seeds | Small | Medium | Large | Seeds in which it is the highest: Small / Medium / Large |', '|---|---:|---:|---:|---:|']
    for p in (10, 20, 30):
        x = {(q, z): ownership(data, 'cifar10', q, z, p)[0] for q in r.SEEDS for z in r.SIZES}
        top = Counter(max(r.SIZES, key=lambda z: x[q, z]) for q in r.SEEDS)
        lines.append(f'| {p} % attackers | ' + ' | '.join(f"{st.fmean(x[q, z] for q in r.SEEDS):.1f} % ({' '.join(f'{x[q, z]:.0f}' for q in r.SEEDS)})" for z in r.SIZES) + f' | {trio(top)} |')
    out['ownership'] = lines

    arms = (('HOMO', 'FedAvg'), ('HM', 'ClusterFedAvg'), ('HS', 'FedAvg'), ALONE)
    lines = ['| Attack | Dataset | ' + ' | '.join(a.label(q) for q in arms) + ' |', '|---|---|' + '---:|' * 4]
    for cell in MACRO:
        for d in r.DATASETS:
            lines.append(f'| {t.named(cell)} | {b.NAMES[d]} | ' + ' | '.join('{} of {}'.format(*lost.lost(data, d, *arm, cell)) for arm in arms) + ' |')
    out['lost'] = lines
    lines = ['| Attack | Dataset | Condition, method | Owned: lost of learned | Not owned: lost of learned | Ownership effect on the fall of the recall, learned classes | Rank correlation with ownership inside a run | Lost classes that are owned |', '|---|---|---|---:|---:|---|---|---:|']
    for cell in MACRO:
        for d in r.DATASETS:
            for arm in (('HS', 'FedAvg'), ALONE):
                own, free = (lost.lost(data, d, *arm, cell, owned=v) for v in (True, False))
                x = lost.reasons(data, d, *arm, cell, learned=True)['ownership, common classes']
                y = lost.relation(data, d, *arm, cell, 'own')
                show = lambda v, digits: '-' if not any(q is not None for q in v) else k.cellof(v) + f'<br>{k.seeds(v)}' if digits == 1 and None not in v else (
                    f"{st.fmean(q for q in v if q is not None):+.{digits}f}" + (f' (n = {5 - v.count(None)})' if None in v else ' [{:.2f}, {:.2f}]'.format(*r.interval(v)[1:]) + (' clear' if r.verdict(v) in f.CLEAR else '')))
                lines.append(f"| {t.named(cell)} | {b.NAMES[d]} | {a.label(arm)} | {own[0]} of {own[1]} | {free[0]} of {free[1]} | {show(x, 1)} | {show(y, 2)} | {own[0]} of {own[0] + free[0]} |")
    out['ownership effect'] = lines
    lines = ['| HSM: classes lost by all three sizes, of those lost by at least one | ' + ' | '.join(m.replace('DCFL-S4', 'DC-FL') for m in lost.METHODS) + ' |', '|---|' + '---:|' * 5]
    for cell in MACRO:
        for d in r.DATASETS:
            row = []
            for m in lost.METHODS:
                gone = sum((d, q, 'HSM', m, cell, 'small') not in data.table for q in r.SEEDS)
                row.append('{} of {}'.format(*lost.everywhere(data, d, 'HSM', m, cell)) + (f' ({gone} collapsed)' if gone else ''))
            lines.append(f'| {t.named(cell)}, {b.NAMES[d]} | ' + ' | '.join(row) + ' |')
    out['everywhere'] = lines
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    home = Path.home()
    path, clients, deep = [Path(q) for q in argv] if argv else (home / 'MHFL-IMAGE-ANALYSIS/img-results.zip', home / 'MHFL-IDS-ANALYSIS/ids-clients.zip', home / 'MHFL-IDS-ANALYSIS/ids-deep.zip')
    tables, ids, old = t.Tables(path), lost.Classes(clients, deep), r.Runs(clients)
    data = Images(tables)
    for d in b.DATASETS:
        print(f"Attackers' share of the rows in every group, {d}:", equal_rows(data, d))
    for d in ('5g-nidd', 'ton-iot'):
        print(f"Attackers' share of the rows in every group, {d}:", equal_rows(ids, d))
    print('Same ownership on both image datasets by class position, largest difference of a group:',
          max(abs(ownership(data, 'cifar10', q, z, p)[0] - ownership(data, 'fashion-mnist', q, z, p)[0]) for q in r.SEEDS for z in r.SIZES for p in (10, 20, 30)))
    with b.images(path) as runs:
        for title, lines in page(runs, tables, old, ids).items():
            print(f'\n## {title}')
            print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
