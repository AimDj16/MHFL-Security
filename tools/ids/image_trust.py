"""Images, Block 1: can we trust the numbers? Questions A1 to A4.

  python image_trust.py [img-results.zip] [registered summary]
  default: img-results.zip in MHFL-IMAGE-ANALYSIS in the user folder, docs/results/IMAGE_REGISTERED_2026-12-26.txt

Definitions, written and pushed before this tool was run on the results. The registered numbers and IMAGES.md were known.

A1 completeness. Expected: every main run of IMG-GRID-v1 (1,440) once, with one line per model size. A finished run has all rounds 0-192, a
   collapsed one all rounds until it stopped and none after. Also checked: levels between 0 and 100; an attacked run starts from the same model as
   its clean run (round 0); the attackers are 3, 6 or 9, equally many per size and nested; the poisoned rows of img-runs.csv follow from
   img-rows.csv; the recall of the source class is the same in img-rounds.csv and img-classes.csv.
   Copies: image_read.py compares second copies on the PC and prints the ones that differ. That list is not in img-results.zip, so it cannot be
   checked here. Instead "free repeats" are used: with the targeted flip a ClusterFedAvg size whose attackers own no row of the source class
   trains on unchanged data, so it must repeat the clean run of that size exactly, although it is another run. No other attacked model may do so.
A2 second computation. Own code: nothing from image_analysis.py or ids_rounds.py is used. Every number of the registered summary is read from the
   text and compared (tolerance 0.06, because the text has one decimal). Second route: macro-F1 from the recall and precision of the classes
   in img-classes.csv, which takes the 32 rounds together instead of averaging them.
A3 leave one seed out, as for IDS (ids_full.stays, ids_robustness.needed and blocking): strong 5 of 5, moderate 3 or 4, weak 0 to 2.
A4 the same contrasts in rounds 33-64 and 89-96, as for IDS (ids_full.windows). A check only: what is clear only there is not used.

Contrasts: HS - HOM, H1 (HM - HOM, HSM - HS), the combined effect and H2 (HM, HSM), 8 attack cells, 2 datasets: 224. Main: H1 and H2 in HM with the
four main attacks at 30 %, 40 contrasts.
Near the bottom: macro-F1 under attack, mean of sizes and finished seeds, is below 15 % in one of the arms. A model that names one class for every
image has 1.8 %. Such a contrast is marked and its scores are shown, because a further loss is hardly possible.
Weak size: clean macro-F1 in rounds 65-96 below 30 % in any seed (registered).

Added after A4 was read, because FedRolex changed direction between two windows (exploratory, decides nothing):
   whole rotation   one FedRolex rotation is 64 rounds, so 65-96 and 33-64 each hold one half of it. Rounds 33-96 hold a whole one.
"""
import csv
import io
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import ids_full as f
import ids_robustness as rob
import ids_rounds as r
import image_base as b

HOME = Path(__file__).resolve().parents[2]
REGISTERED = HOME / 'docs/results/IMAGE_REGISTERED_2026-12-26.txt'
SOURCE = {'cifar10': 'automobile', 'fashion-mnist': 'Pullover'}
SPLIT = {'HOMO': 'IID', 'HM': 'IID', 'HS': 'non-IID', 'HSM': 'non-IID'}
SEEDS, SIZES = (42, 211, 307, 509, 701), ('small', 'medium', 'large')
CONFIGS = [(c, f'FedAvg-{s.title()}') for c in ('HOMO', 'HS') for s in SIZES] + [(c, m) for c in ('HM', 'HSM') for m in ('HeteroFL', 'FedRolex', 'ClusterFedAvg', 'FedDF', 'DCFL-S4')]
FLOOR, WEAK, TOLERANCE = 15., 30., .06


# ---------------------------------------------------------------- A1

def planned():
    return {(d, s, c, m, cell) for d in b.DATASETS for s in SEEDS for c, m in CONFIGS for cell in ('clean', *b.CELLS)}


class Tables:
    """The five files as they are."""
    def __init__(self, path):
        self.lines, self.rounds, self.classes, self.held = Counter(), {}, {}, {}
        with ZipFile(path) as z:
            read = lambda n: csv.reader(io.StringIO(z.read(n).decode('utf-8'), newline=''))
            lines = read('img-rounds.csv')
            head = next(lines)
            at = {s: head.index(f'{s}_000') for s in ('f1', 'st', 'sr')}
            for q in lines:
                key = (q[0], int(q[1]), *q[2:6])
                self.lines[key] += 1
                self.rounds[key] = dict(last=int(q[6]), **{s: [float(v) if v else None for v in q[a:a + 193]] for s, a in at.items()})
            named = lambda n: csv.DictReader(io.StringIO(z.read(n).decode('utf-8'), newline=''))
            self.runs = {}
            for q in named('img-runs.csv'):
                key = q['dataset'], int(q['seed']), q['condition'], q['method'], q['cell']
                self.lines[key] += 1
                self.runs[key] = q
            for q in named('img-classes.csv'):
                key = q['dataset'], int(q['seed']), q['condition'], q['method'], q['cell'], q['size'], q['window']
                self.classes.setdefault(key, {})[q['class']] = float(q['recall']), float(q['precision'])
            for q in named('img-rows.csv'):
                key = q['dataset'], int(q['seed']), q['split']
                self.held.setdefault(key, []).append((int(q['client']), q['size'], int(q['attacks_from'] or 99), q['class'], int(q['rows'])))

    def sizes(self, method):
        return (method.split('-')[1].lower(),) if method.startswith('FedAvg-') else SIZES


def runs_check(t):
    """{check: list of what fails}. An empty list is good."""
    want, main = planned(), {k for k in t.runs if k[4] in ('clean', *b.CELLS)}
    out = {'planned but missing': sorted(want - main), 'not planned': sorted(main - want), 'more than once': [k for k, n in t.lines.items() if n > 1],
           'a model size is missing': [k for k in main if any((*k, z) not in t.rounds for z in t.sizes(k[3]))]}
    broken, limits, start = [], [], []
    for (*k, z), q in t.rounds.items():
        run, last = t.runs[tuple(k)], q['last']
        full = 192 if not run['collapse_round'] else int(run['collapse_round']) - 1
        filled = all(v is not None for s in ('f1', 'st', 'sr') for v in q[s][:last + 1]) and all(v is None for s in ('f1', 'st', 'sr') for v in q[s][last + 1:])
        if last != full or not filled:
            broken.append((*k, z))
        if any(v is not None and not 0 <= v <= 100 for s in ('f1', 'st', 'sr') for v in q[s]):
            limits.append((*k, z))
        clean = t.rounds.get((*k[:4], 'clean', z))
        if clean is None or any(q[s][0] != clean[s][0] for s in ('f1', 'st', 'sr')):
            start.append((*k, z))
    out.update({'rounds missing, or rounds after a stop': broken, 'level outside 0 to 100': limits, 'another start model than the clean run': start})
    return out


def owned(t, d, seed, split, percent, size=None, name=None):
    """(rows of the attackers, all rows), of one class or all, in one size group or all clients."""
    x = [q for q in t.held[d, seed, split] if size in (None, q[1]) and name in (None, q[3])]
    return sum(q[4] for q in x if q[2] <= percent), sum(q[4] for q in x)


def data_check(t):
    out = {'attackers per size not equal, not nested, or a wrong number': [], 'clients or classes not balanced': [], 'poisoned rows do not follow from the client rows': [],
           'recall of the source class differs between two files': []}
    for (d, s, split), rows in t.held.items():
        clients = {i: (z, level) for i, z, level, _, _ in rows}
        number = {p: Counter(z for z, level in clients.values() if level <= p) for p in (10, 20, 30)}
        if len(clients) != 30 or len({q[:3] for q in rows}) != 30 or any(number[p][z] != p // 10 for p in number for z in SIZES):
            out['attackers per size not equal, not nested, or a wrong number'].append((d, s, split))
        per_client, per_class = Counter(), Counter()
        for i, _, _, name, n in rows:
            per_client[i] += n
            per_class[name] += n
        if len(set(per_client.values())) > 1 or max(per_class.values()) - min(per_class.values()) > .02 * max(per_class.values()):
            out['clients or classes not balanced'].append((d, s, split, sorted(per_client.values())[::29], sorted(per_class.values())[::9]))
    for k, q in t.runs.items():
        d, s, c, m, cell = k
        if cell == 'clean' or cell not in b.CELLS:
            continue
        kind, p = cell.rsplit('-', 1)
        a, n = owned(t, d, s, SPLIT[c], int(p), name=SOURCE[d] if kind == 'label_targeted' else None)
        if kind == 'label_targeted':
            n = owned(t, d, s, SPLIT[c], int(p))[1]
        want = 100 * a / n if kind.startswith('label') else 0.
        if int(q['attackers']) != 3 * int(p) // 10 or abs(float(q['poisoned_rows_pct']) - want) > .002:
            out['poisoned rows do not follow from the client rows'].append((*k, q['attackers'], q['poisoned_rows_pct'], round(want, 3)))
    for (*k, window), got in t.classes.items():
        if tuple(k) not in t.rounds:
            out['recall of the source class differs between two files'].append((*k, window, 'no rounds'))
            continue
        rounds = range(65, 97) if window == 'impact' else range(161, 193)
        if abs(st.fmean(t.rounds[tuple(k)]['sr'][i] for i in rounds) - got[SOURCE[k[0]]][0]) > .002:
            out['recall of the source class differs between two files'].append((*k, window))
    return out


def repeats(t):
    """(free repeats that are equal to the clean run, free repeats that are not, other attacked models that are equal to the clean run)."""
    good, bad, wrong = [], [], []
    for (*k, z), q in t.rounds.items():
        d, s, c, m, cell = k
        if cell not in b.CELLS:
            continue
        clean = t.rounds[(*k[:4], 'clean', z)]
        same = all(q[n] == clean[n] for n in ('f1', 'st', 'sr'))
        free = cell == 'label_targeted-30' and m == 'ClusterFedAvg' and not owned(t, d, s, SPLIT[c], 30, z, SOURCE[d])[0]
        if free:
            (good if same else bad).append((*k, z))
        elif same:
            wrong.append((*k, z))
    return good, bad, wrong


# ---------------------------------------------------------------- A2: own code

T = {4: 3.182446, 5: 2.776445}
SHARED, SERVER = ('HeteroFL', 'FedRolex', 'ClusterFedAvg'), ('FedDF', 'DCFL-S4')
ARMS = {'H1, HM': (SHARED, lambda m: (('HM', m, 1), ('HOMO', 'FedAvg', -1))), 'H1, HSM': (SHARED, lambda m: (('HSM', m, 1), ('HS', 'FedAvg', -1))),
        'H2, HM': (SERVER, lambda m: (('HM', m, 1), ('HM', 'ClusterFedAvg', -1))), 'H2, HSM': (SERVER, lambda m: (('HSM', m, 1), ('HSM', 'ClusterFedAvg', -1))),
        'Non-IID': (('HS - HOM',), lambda m: (('HS', 'FedAvg', 1), ('HOMO', 'FedAvg', -1))),
        'Both kinds': (SHARED, lambda m: (('HSM', m, 1), ('HS', 'FedAvg', -1), ('HM', m, -1), ('HOMO', 'FedAvg', 1)))}


def own_level(t, d, s, c, m, cell, z, column='f1', first=65, last=96, stopped=None):
    """Mean of the rounds. A run that stopped earlier gives None, or stopped = 'low' (last value goes on) or 'high' (0, or 100 for the rate)."""
    q = t.rounds.get((d, s, c, f'FedAvg-{z.title()}' if m == 'FedAvg' else m, cell, z))
    if q is None:
        return None
    x = q[column][first:last + 1]
    if None in x:
        if stopped is None:
            return None
        end = q[column][q['last']] if stopped == 'low' else 100. * (column == 'st')
        x = [end if v is None else v for v in x]
    return sum(x) / len(x)


def own_damage(t, d, s, c, m, cell, sizes=SIZES, column=None, share=False, level=own_level, **how):
    column, total = column or ('st' if cell.startswith(('label_targeted', 'boosted')) else 'f1'), 0.
    for z in sizes:
        clean, hit = level(t, d, s, c, m, 'clean', z, column, **{k: v for k, v in how.items() if k != 'stopped'}), level(t, d, s, c, m, cell, z, column, **how)
        if clean is None or hit is None:
            return None
        loss = hit - clean if column == 'st' else clean - hit
        total += loss / clean * 100 if share else loss
    return total / len(sizes)


def own_contrast(t, d, cell, arms, stopped=None, **how):
    out = []
    for s in SEEDS:
        turn = {None: None, 'low': 'high', 'high': 'low'}[stopped]
        x = [own_damage(t, d, s, c, m, cell, stopped=stopped if w > 0 else turn, **how) for c, m, w in arms]
        out.append(None if None in x else sum(w * v for (_, _, w), v in zip(arms, x)))
    return out


def own_summary(x):
    got = [v for v in x if v is not None]
    if len(got) < 5:
        return st.fmean(got) if got else None, None, None, 'incomplete'
    clear = lambda y: (sum(y) / len(y), T[len(y)] * (sum((v - sum(y) / len(y)) ** 2 for v in y) / (len(y) - 1) / len(y)) ** .5)
    judged = lambda y: (min(y) > 0 or max(y) < 0) and abs(clear(y)[0]) > clear(y)[1]
    mean, half = clear(got)
    word = 'no clear direction'
    if judged(got):
        kept = sum(judged(got[:i] + got[i + 1:]) for i in range(5))
        word = f"{'MORE' if mean > 0 else 'LESS'}, {'strong' if kept == 5 else 'moderate' if kept >= 3 else 'weak'} {kept}/5"
    return mean, mean - half, mean + half, word


def weak_sizes(t, d, arms):
    return [z for z in SIZES if any(own_level(t, d, s, c, m, 'clean', z) < WEAK for c, m, _ in arms for s in SEEDS)]


LINE = re.compile(r'^(?P<name>.*?)\s+(?P<mean>-?\d+\.\d|-) (?:\[ *(?P<low>-?\d+\.\d), *(?P<high>-?\d+\.\d)\]|\d seeds only +) \| (?P<seeds>[-\d. ]+) \| (?P<word>.+)$')


def registered(text):
    """[(section, dataset, cell, method, version, mean, low, high, five values, word)] of every registered contrast in the summary."""
    out, section, last = [], None, None
    for line in text.splitlines():
        if line.startswith('==='):
            section = next((k for k in ARMS if line[4:].startswith(k)), None)
        m = LINE.match(line) if section else None
        if not m:
            continue
        name = m['name'].split()
        if name[0] in b.DATASETS:
            last, version = (name[0], name[1], ' '.join(name[2:])), ''
        else:
            version = ' '.join(name)
        number = lambda v: None if v in (None, '-') else float(v)
        out.append((section, *last, version, number(m['mean']), number(m['low']), number(m['high']), [number(v) for v in m['seeds'].split()], m['word']))
    return out


def compare(t, text):
    """(contrasts compared, largest difference, [what does not agree])."""
    wrong, largest, n = [], 0., 0
    for section, d, cell, m, version, *said, seeds, word in registered(text):
        if cell == 'boosted_target-30':
            continue
        arms = ARMS[section][1](m)
        how = {}
        if version in ('smallest', 'largest'):
            how = dict(stopped='low' if version == 'smallest' else 'high')
        elif version:
            how = dict(sizes=version.split()[1].split('+'))
            if [z for z in SIZES if z not in weak_sizes(t, d, arms)] != how['sizes']:
                wrong.append((section, d, cell, m, version, 'other weak sizes'))
        x = own_contrast(t, d, cell, arms, **how)
        *mine, my_word = own_summary(x)
        pairs = [*zip(said, mine), *zip(seeds, x)]
        n += 1
        gap = max((abs(p - q) for p, q in pairs if None not in (p, q)), default=0.)
        largest = max(largest, gap)
        if gap > TOLERANCE or my_word != word or any((p is None) != (q is None) for p, q in pairs):
            wrong.append((section, d, cell, m, version, round(gap, 3), word, my_word))
    return n, largest, wrong


def compare_messages(t, text):
    """The comparisons behind the five IDS messages: (compared, largest difference, [what does not agree]). Size gap: worst minus best size of a run."""
    wrong, largest, n = [], 0., 0
    for line in text[text.index('=== DO THE FIVE'):text.index('=== PLACEMENT')].splitlines():
        m = re.match(r'(\S+)\s+(\d) (\S+)(.*?) +(-?\d+\.\d|-) .*?\| ([-\d. ]+) \| (.+)$', line)
        if not m:
            continue
        d, number, first, rest, _, seeds, word = m.groups()
        share = (re.findall(r'(\d\d)$', rest) or ['30'])[0]
        cell = f'sign_flip-{share}' if 'sign flip' in rest else 'label_random-30' if 'random flip' in rest else rest.strip(' ,') + '-30'
        arms = {'1': ARMS['Non-IID'][1]('')}.get(number) or ARMS[{'2': 'H1, HM', '3': 'H1, HSM', '4': 'H1, HSM', '5': 'H2, HM'}[number]][1](first.strip(',') if number != '4' else 'ClusterFedAvg')
        if 'gap' in rest:
            x = []
            for s in SEEDS:
                y = [[own_damage(t, d, s, c, k, cell, sizes=(z,)) for z in SIZES] for c, k, _ in arms]
                x.append(None if any(None in q for q in y) else (max(y[0]) - min(y[0])) - (max(y[1]) - min(y[1])))
        else:
            x = own_contrast(t, d, cell, arms, **(dict(first=161, last=192) if first == 'left' else {}))
        said = [None if v == '-' else float(v) for v in seeds.split()]
        n, my_word = n + 1, own_summary(x)[3]
        gap = max((abs(p - q) for p, q in zip(said, x) if None not in (p, q)), default=0.)
        largest = max(largest, gap)
        if gap > TOLERANCE or my_word != word or [v is None for v in said] != [v is None for v in x]:
            wrong.append((d, number, first + rest, round(gap, 3), word, my_word))
    return n, largest, wrong


def tables(text):
    """[(title, dataset, condition, method, [cell or size], [(value, number of seeds or lowest seed)])] of the four level and damage tables."""
    out, title = [], None
    for line in text.splitlines():
        if line.startswith('==='):
            title = next((k for k in ('CLEAN', 'DAMAGE in the main', 'DAMAGE as percent', 'DAMAGE LEFT') if line[4:].startswith(k)), None)
        elif title and line.startswith(b.DATASETS):
            d, c, m, *rest = line.split()
            got = re.findall(r'(-?\d+\.\d|-)(?: \((\d+(?:\.\d)?)\))?', ' '.join(rest).replace('*', ''))
            out.append((title, d, c, m, [(None if v == '-' else float(v), float(n) if n else None) for v, n in got]))
    return out


ORDER = ['label_random-30', 'sign_flip-30', 'label_targeted-30', 'gaussian-30', 'label_random-20', 'label_random-10', 'sign_flip-20', 'sign_flip-10']


def compare_tables(t, text):
    wrong, largest, n = [], 0., 0
    how = {'DAMAGE in the main': {}, 'DAMAGE as percent': dict(column='f1', share=True), 'DAMAGE LEFT': dict(first=161, last=192)}
    for title, d, c, m, got in tables(text):
        for i, (said, more) in enumerate(got[:3] if title == 'CLEAN' else got[:8]):
            if title == 'CLEAN':
                x = [own_level(t, d, s, c, m, 'clean', SIZES[i]) for s in SEEDS]
                mine, extra = st.fmean(x), min(x)
            else:
                x = [v for s in SEEDS if (v := own_damage(t, d, s, c, m, ORDER[i], **how[title])) is not None]
                mine, extra = st.fmean(x) if x else None, len(x) if len(x) < 5 else None
            n += 1
            gap = max(0. if said is None and mine is None else abs(said - mine), abs(more - extra) if None not in (more, extra) else 0. if more == extra else 99.)
            largest = max(largest, gap)
            if gap > TOLERANCE:
                wrong.append((title, d, c, m, i, said, more, mine, extra))
    return n, largest, wrong


def class_level(t, d, s, c, m, cell, z, column='f1', first=65, last=96, stopped=None):
    """Macro-F1 from recall and precision, 32 rounds taken together. None: collapsed."""
    got = t.classes.get((d, s, c, f'FedAvg-{z.title()}' if m == 'FedAvg' else m, cell, z, 'impact' if first == 65 else 'later'))
    return None if got is None else st.fmean(2 * a * p / (a + p) if a + p else 0. for a, p in got.values())


def second_route(t):
    """Every macro-F1 contrast by both routes: [(section, d, cell, method, first route, second route)]."""
    out = []
    for section, (methods, make) in ARMS.items():
        for m in methods:
            for d in b.DATASETS:
                for cell in b.CELLS:
                    if not b.targeted(cell):
                        x, y = own_contrast(t, d, cell, make(m)), own_contrast(t, d, cell, make(m), level=class_level)
                        if None not in x:
                            out.append((section, d, cell, m, x, y))
    return out


# ---------------------------------------------------------------- A3 and A4: the IDS definitions

def score(runs, d, c, m, cell):
    """Macro-F1 under attack, mean of the sizes and the finished seeds."""
    x = [[runs.level(d, s, c, m, cell, z, by_evasion=False) for z in SIZES] for s in SEEDS]
    x = [st.fmean(q) for q in x if None not in q]
    return st.fmean(x) if x else 0.


def floor(runs, d, cell, terms):
    """{arm: macro-F1 under attack} of the arms below 15 %."""
    return {arm: v for arm in terms if (v := score(runs, d, *arm, cell)) < FLOOR}


def is_main(name, cell):
    return name in ('H1 HM - HOM', 'H2 HM') and cell in b.MAIN


def grade(x):
    return {'5': 'strong', '4': 'moderate', '3': 'moderate'}.get(f.stays(x)[:1], 'weak') if None not in x and r.verdict(x) in f.CLEAR else ''


def a3(runs):
    """[(name, method, dataset, cell, values, grade, floor)] of all 224 contrasts."""
    return [(name, m, d, cell, x := f.values(runs, d, cell, make(m)), grade(x), floor(runs, d, cell, make(m)))
            for name, methods, make in f.CONTRASTS for m in methods for d in b.DATASETS for cell in b.CELLS]


def rotation(runs):
    """[(name, dataset, cell, values in rounds 65-96, 33-64, 33-96)] of the FedRolex contrasts of H1."""
    return [(name, d, cell, *(f.values(runs, d, cell, make('FedRolex'), w) for w in (r.IMPACT, range(33, 65), range(33, 97))))
            for name, methods, make in f.CONTRASTS[:2] for d in b.DATASETS for cell in b.CELLS]


WORD = {'label_random': 'Random flip', 'sign_flip': 'Sign flip', 'label_targeted': 'Targeted flip', 'gaussian': 'Gaussian'}


def named(cell):
    kind, p = cell.rsplit('-', 1)
    return f'{WORD[kind]} {p} %'


def page(runs):
    """Markdown: the 40 main contrasts in the registered window and in the two check windows. Bold is clear."""
    def cell_of(v):
        return '-' if None in v else f'**{st.fmean(v):+.1f}**' if r.verdict(v) in f.CLEAR else f'{st.fmean(v):+.1f}'
    out = []
    for d in b.DATASETS:
        out += [f'**{b.NAMES[d]}**', '', '| Contrast | Attack | Rounds 65-96, mean [95 %] | Seeds 42, 211, 307, 509, 701 | Strength | 33-64 | 89-96 |', '|---|---|---|---|---|---:|---:|']
        for name, m, data, cell, x in f.windows(runs):
            if data == d and is_main(name, cell):
                v = x['65-96']
                mean, low, high = r.interval(v)
                out.append(f"| {name[:2]} {m.replace('DCFL-S4', 'DC-FL')} | {named(cell)} | {cell_of(v)} [{low:.1f}, {high:.1f}] | {' '.join(f'{q:+.1f}' for q in v)} | "
                           f"{grade(v) or 'no clear direction'} | {cell_of(x['33-64'])} | {cell_of(x['89-96'])} |")
        out.append('')
    return '\n'.join(out)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip'
    text = Path(argv[1] if len(argv) > 1 else REGISTERED).read_text(encoding='utf-8')
    t = Tables(path)
    main_runs = [k for k in t.runs if k[4] in ('clean', *b.CELLS)]
    stopped = [k for k in main_runs if t.runs[k]['collapse_round']]
    print(f'A1. {len(planned())} main runs planned, {len(main_runs)} read, {len(stopped)} collapsed. Boosted flip: {len(t.runs) - len(main_runs)} read, not judged')
    for name, bad in {**runs_check(t), **data_check(t)}.items():
        print(f'  {name:62} {len(bad)}', *bad[:4])
    good, bad, wrong = repeats(t)
    print(f'  free repeats equal to the clean run: {len(good)} of {len(good) + len(bad)}. Not equal: {bad[:6]}. Other attacked models equal to their clean run: {len(wrong)} {wrong[:4]}')
    for k in good:
        a, c = t.runs[k[:5]], t.runs[(*k[:4], 'clean')]
        print('   ', *k, '| computers', a['pcs'], 'and', c['pcs'], '| code', a['commits'], 'and', c['commits'])
    print('  code versions:', dict(Counter(t.runs[k]['commits'] for k in main_runs)))
    pairs = Counter(t.runs[k]['commits'] == t.runs[(*k[:4], 'clean')]['commits'] for k in main_runs if k[4] != 'clean')
    print('  attacked and clean run from the same code version:', dict(pairs))

    n, gap, bad = compare(t, text)
    print(f'\nA2. {n} registered contrasts recomputed, largest difference {gap:.3f}, not equal: {len(bad)}', *bad[:6], sep='\n  ')
    n, gap, bad = compare_tables(t, text)
    print(f'  {n} levels and damages recomputed, largest difference {gap:.3f}, not equal: {len(bad)}', *bad[:6], sep='\n  ')
    n, gap, bad = compare_messages(t, text)
    print(f'  {n} comparisons behind the five messages recomputed, largest difference {gap:.3f}, not equal: {len(bad)}', *bad[:6], sep='\n  ')
    x = second_route(t)
    main = [(abs(st.fmean(p) - st.fmean(q)), own_summary(p)[3].split(',')[0] == own_summary(q)[3].split(',')[0]) for k, _, cell, _, p, q in x if k in ('H1, HM', 'H2, HM') and cell in b.MAIN]
    print(f'  second route, main contrasts: {len(main)}, mean differs by at most {max(v for v, _ in main):.2f}, same verdict in {sum(w for _, w in main)}')
    gaps = [abs(st.fmean(p) - st.fmean(q)) for *_, p, q in x]
    turned = [(k, own_summary(p)[3], own_summary(q)[3], round(st.fmean(p), 1), round(st.fmean(q), 1)) for *k, p, q in x if own_summary(p)[3].split(',')[0] != own_summary(q)[3].split(',')[0]]
    print(f'  second route (classes): {len(x)} macro-F1 contrasts, mean differs by {st.median(gaps):.2f} (median) and {max(gaps):.2f} (largest). Another verdict: {len(turned)}', *turned, sep='\n    ')

    with b.images(path) as runs:
        table = a3(runs)
        full = [q for q in table if None not in q[4]]
        print(f'\nA3. {len(full)} of {len(table)} contrasts complete. Clear:', dict(Counter(q[5] for q in full if q[5])), '| below 1 point:', sum(bool(q[5]) and abs(st.fmean(q[4])) < 1 for q in full))
        part = [q for q in full if is_main(q[0], q[3])]
        print(f'  main: {len(part)}, clear', dict(Counter(q[5] for q in part if q[5])))
        for d in b.DATASETS:
            for name, *_ in f.CONTRASTS:
                y = [q for q in table if q[0] == name and q[2] == d]
                print(f'  {d:14}{name:12} complete {sum(None not in q[4] for q in y):2} of {len(y)}, clear', dict(Counter(q[5] for q in y if q[5])))
        need = Counter(s for q in full if q[5] for s in rob.needed(q[4]))
        print('  seed needed by clear contrasts:', dict(need), '| unclear because of one seed alone:', dict(Counter(tuple(rob.blocking(q[4])) for q in full if not q[5] and rob.blocking(q[4]))))
        print('\n  Every contrast: values, leave-one-out, needed seeds, arms near the bottom with their macro-F1 under attack')
        for name, m, d, cell, v, g, low in table:
            print(f"  {'MAIN ' if is_main(name, cell) else '     '}{name:12}{m:14}{d:14}{cell:18}", r.text(v), f.stays(v) if None not in v else '', '| needs', *(rob.needed(v) if g else ['-']),
                  '| BOTTOM ' + ', '.join(f'{c} {k} {w:.1f}' for (c, k), w in low.items()) if low else '')

        near = Counter((r.verdict(q[4]) if q[5] else 'not clear', bool(q[6])) for q in full)
        print('\n  Near the bottom in one arm, complete contrasts:', {f'{v}, {"bottom" if w else "not"}': n for (v, w), n in sorted(near.items())},
              '| main', sum(bool(q[6]) for q in table if is_main(q[0], q[3])))

        print('\nA4. Rounds 33-64 and 89-96')
        rows = [q for q in f.windows(runs) if None not in q[4]['65-96']]
        clear = [q for q in rows if r.verdict(q[4]['65-96']) in f.CLEAR]
        for w in ('33-64', '89-96'):
            same = Counter((grade(q[4]['65-96']), r.verdict(q[4][w]) == r.verdict(q[4]['65-96'])) for q in clear)
            print(f'  {w}: still clear', {g: f'{same[g, True]} of {same[g, True] + same[g, False]}' for g in ('strong', 'moderate', 'weak')},
                  '| main', '%d of %d' % (sum(r.verdict(q[4][w]) == r.verdict(q[4]['65-96']) for q in clear if is_main(q[0], q[3])), sum(is_main(q[0], q[3]) for q in clear)),
                  '| clear in the opposite direction', [(*q[:4], round(st.fmean(q[4]['65-96']), 1), round(st.fmean(q[4][w]), 1)) for q in clear if {r.verdict(q[4][w]), r.verdict(q[4]['65-96'])} == set(f.CLEAR)],
                  '| clear only here', sum(r.verdict(q[4][w]) in f.CLEAR for q in rows if r.verdict(q[4]['65-96']) not in f.CLEAR))
            print('    mean changes sign:', [(*q[:4], round(st.fmean(q[4]['65-96']), 1), round(st.fmean(q[4][w]), 1)) for q in clear if None not in q[4][w] and st.fmean(q[4][w]) * st.fmean(q[4]['65-96']) < 0])
        print('\n  Every clear contrast: mean in rounds 65-96 | 33-64 | 89-96 (* clear)')
        for name, m, d, cell, x in clear:
            print(f"  {'MAIN ' if is_main(name, cell) else '     '}{name:12}{m:14}{d:14}{cell:18}{grade(x['65-96']):9}" + ' | '.join(
                f"{st.fmean(v):+6.1f}{'*' if r.verdict(v) in f.CLEAR else ' '}" if None not in v else '  coll.' for v in x.values()))
        print('\n  FedRolex, rounds 65-96 | 33-64 | 33-96, a whole rotation (added after A4 was read)')
        for name, d, cell, *x in rotation(runs):
            print(f"  {'MAIN ' if is_main(name, cell) else '     '}{name:12}{d:14}{cell:18}" + ' | '.join(r.text(v) for v in x))
    print('\nCode versions per attack:', {c: dict(Counter(t.runs[k]['commits'] for k in main_runs if k[4] == c)) for c in ('gaussian-30', 'sign_flip-30', 'clean')})
    return 0


if __name__ == '__main__':
    sys.exit(main())
