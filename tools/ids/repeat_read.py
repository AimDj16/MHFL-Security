"""Five new seeds (REPEAT-v1): reads the 580 runs and applies the judgement that was written before the first run.

  python repeat_read.py [--cloud FOLDER] [--out FOLDER] [--final]

Reads the new seeds (Repeat-v1) and the same runs of the five original seeds (Grid-v1). First it recomputes the known results of the
original seeds and stops if one differs. Results of the new seeds are shown only when all 580 runs are there. --final shows them
although runs are missing: use it when the missing runs have collapsed or the stop date has passed. Can be stopped and continued.
Writes repeat.txt and repeat-results.zip (repeat-values.csv: one line per run and model size).
"""
import argparse
import csv
import statistics as st
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import ids_analysis
import image_read

CODE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CODE / 'experiments/benign'))
import ids_attacked as ia  # noqa: E402
import repeat_seeds as rep  # noqa: E402

OLD, NEW = (42, 211, 307, 509, 701), rep.SEEDS
IDS, IMAGES = ('5g-nidd', 'ton-iot'), ('cifar10', 'fashion-mnist')
SIZES = ('small', 'medium', 'large')
FIELDS = ('dataset', 'seed', 'condition', 'method', 'cell', 'size', 'f1_impact', 'f1_later', 'collapse_round')
T = {4: 3.182, 5: 2.776, 9: 2.306, 10: 2.262}
FED, CFA = 'FedAvg', 'ClusterFedAvg'
# name: (attack, first arm, second arm, gap between sizes?, sign expected per dataset)
UP = dict.fromkeys(IDS + IMAGES, 1)
HELPS = {'5g-nidd': 1, 'ton-iot': -1, 'cifar10': -1, 'fashion-mnist': -1}
TESTS = {'M1': ('sign_flip-30', ('HS', FED), ('HOMO', FED), False, UP),
         'M2': ('sign_flip-30', ('HM', CFA), ('HOMO', FED), False, None),
         'M3': ('sign_flip-20', ('HSM', CFA), ('HS', FED), False, UP),
         'M4a': ('sign_flip-10', ('HSM', CFA), ('HS', FED), True, UP),
         'M5 FedDF': ('label_random-30', ('HM', 'FedDF'), ('HM', CFA), False, HELPS),
         'M5 DC-FL': ('label_random-30', ('HM', 'DCFL-S4'), ('HM', CFA), False, HELPS)}
KNOWN = {'M1': (27.0, 39.3, 29.5, 65.8), 'M2': (0.0, 2.9, 4.2, 1.5), 'M3': (25.0, 20.6, 10.8, 33.0), 'M4a': (33.7, 14.1, 14.2, 37.8),
         'M5 FedDF': (6.4, -8.5, -3.5, -8.5), 'M5 DC-FL': (9.8, -4.1, -2.2, -5.5), 'M4b': (3, 3, 5, 5)}
TITLE = {'M1': 'sign flip 30 %, FedAvg, non-IID minus IID', 'M2': 'sign flip 30 %, IID, ClusterFedAvg minus FedAvg (within 7 points of zero)',
         'M3': 'sign flip 20 %, non-IID, ClusterFedAvg minus FedAvg', 'M4a': 'sign flip 10 %, gap between sizes, ClusterFedAvg minus FedAvg',
         'M5 FedDF': 'random flip 30 %, IID, FedDF minus ClusterFedAvg', 'M5 DC-FL': 'random flip 30 %, IID, DC-FL minus ClusterFedAvg'}


def wanted():
    return [(d, s, c, m, x) for s in OLD + NEW for d in IDS + IMAGES for c, m, cells in rep.blocks() for x in cells]


def load(cloud, target):
    """Every run once; lines already in the CSV are kept."""
    ways, events = ia.load_registration()['attacks'], image_read.g.load_registration()['events']
    rows = []
    if target.exists():
        with target.open(newline='', encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
    done, missing, new = {tuple(r[k] for k in FIELDS[:5]) for r in rows}, [], not target.exists()
    plan = wanted()
    with target.open('a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for n, (d, s, c, m, x) in enumerate(plan, 1):
            if n % 100 == 0:
                print(f'{n} of {len(plan)} runs', flush=True)
            if (d, str(s), c, m, x) in done:
                continue
            part, collapse = 'Repeat-v1' if s in NEW else 'Grid-v1', ''
            if d in IDS:
                name = 'FedAvg' if m == 'FedAvg-Large' else m
                path = Path(cloud) / 'E6-IDS' / part / f'{d}-{s}' / f'IDS-ATK-{d}-{s}-{c}-{name}-{x}-results.zip'
                if not path.exists():
                    missing.append((d, s, c, m, x))
                    continue
                way = ways['label_toward_benign']['directions'][d]
                got = ids_analysis.read(path, way['source_id'], way['target_id'], ways['label_targeted']['directions'][d]['target_id'])
                got = {z: (v['macro_f1_impact'], v['macro_f1_later']) for z, v in got.items()}
            else:
                r = dict(dataset=d, seed=s, condition=c, method=m, cell=x)
                paths = image_read.find(Path(cloud) / 'E6-Images' / part / f'{d}-{s}', image_read.g.name_of(r))
                if not paths:
                    missing.append((d, s, c, m, x))
                    continue
                tables = set()
                for p in paths:
                    with ZipFile(p) as z:
                        tables.add(z.read('rounds.csv'))
                if len(tables) > 1:
                    print('TWO COPIES DIFFER:', image_read.g.name_of(r), flush=True)
                run = image_read.read(paths[0], r, events[d])
                collapse = run['run']['collapse_round'] or ''
                mean = lambda f1, k: st.fmean(f1[q] for q in image_read.WINDOWS[k]) if run['run']['last_round'] >= image_read.WINDOWS[k][-1] else ''
                got = {line[0]: (mean(line[2:195], 'impact'), mean(line[2:195], 'later')) for line in run['rounds']}
            lines = [dict(zip(FIELDS, (d, s, c, m, x, z, *v, collapse))) for z, v in got.items()]
            w.writerows(lines)
            f.flush()
            rows += lines
    return rows, missing


class Values:
    def __init__(self, rows):
        self.v = {(r['dataset'], int(r['seed']), r['condition'], r['method'], r['cell'], r['size']):
                  tuple(None if r[k] == '' else float(r[k]) for k in ('f1_impact', 'f1_later')) for r in rows}

    def damage(self, d, s, arm, cell, later=False, percent=False):
        """Damage of the three sizes, or None if one of them has no result."""
        out = []
        for z in SIZES:
            m = f'FedAvg-{z.title()}' if arm[1] == FED else arm[1]
            a, b = (self.v.get((d, s, arm[0], m, x, z), (None, None))[later] for x in ('clean', cell))
            if a is None or b is None:
                return None
            out.append(100 * (a - b) / a if percent else a - b)
        return out

    def test(self, name, d, seeds, percent=False):
        cell, one, two, gap, _ = TESTS[name]
        score = (lambda x: max(x) - min(x)) if gap else st.fmean
        out = []
        for s in seeds:
            pair = [self.damage(d, s, arm, cell, percent=percent) for arm in (one, two)]
            out.append(None if None in pair else score(pair[0]) - score(pair[1]))
        return out

    def left(self, d, seeds, arm):
        x = [self.damage(d, s, arm, 'sign_flip-20', later=True) for s in seeds]
        return [None if v is None else st.fmean(v) for v in x]


def interval(x):
    half = T[len(x)] * st.stdev(x) / len(x) ** .5
    return st.fmean(x), st.fmean(x) - half, st.fmean(x) + half


def judge(name, values, sign):
    """The rule of REPEAT-v1 for the five new seeds alone."""
    have = [v for v in values if v is not None]
    if sign is None and len(have) < 5:      # M2 has only two verdicts, and a contrast with a collapsed run cannot be CONFIRMED
        return f'NOT CONFIRMED ({len(have)} of 5 seeds have a result)'
    if len(have) < 5:
        if len(have) < 2:
            return 'NOT JUDGED: too few results'
        good = abs(st.fmean(have)) <= 7 if sign is None else st.fmean(have) * sign > 0
        return f"{'SAME DIRECTION' if good else 'NOT CONFIRMED'} ({len(have)} of 5 seeds have a result, so it cannot be CONFIRMED)"
    mean, low, high = interval(have)
    if sign is None:
        return 'CONFIRMED' if abs(mean) <= 7 else 'NOT CONFIRMED'
    if mean * sign <= 0:
        return 'NOT CONFIRMED'
    return 'CONFIRMED' if all(v * sign > 0 for v in have) and (low > 0 or high < 0) else 'SAME DIRECTION'


def ten(values):
    if None in values:
        return 'ten seeds: not judged, runs without results'
    mean, low, high = interval(values)
    agree = max(sum(v > 0 for v in values), sum(v < 0 for v in values))
    return f"ten seeds {mean:+.1f} [{low:+.1f}, {high:+.1f}], {agree} of 10 agree, {'clear' if (low > 0 or high < 0) and agree >= 9 else 'not clear'}"


def text(values):
    have = [v for v in values if v is not None]
    head = '{:+.1f} [{:+.1f}, {:+.1f}]'.format(*interval(have)) if len(have) > 3 else 'too few'
    return f"{head:24}| " + ' '.join('  none' if v is None else f'{v:+6.1f}' for v in values)


def check(v):
    """The original seeds must give the frozen numbers of the paper."""
    for i, d in enumerate(IDS + IMAGES):
        for name in TESTS:
            x = v.test(name, d, OLD)
            if None in x or abs(st.fmean(x) - KNOWN[name][i]) > .06:
                raise SystemExit(f'STOP: {name} on {d} is not the known result for the original seeds. Expected {KNOWN[name][i]}, got {x}')
        got = [sum(q is not None and q >= 10 for q in v.left(d, OLD, arm)) for arm in (('HSM', CFA), ('HS', FED))]
        if got != [KNOWN['M4b'][i], 0]:
            raise SystemExit(f'STOP: M4b on {d} is not the known result for the original seeds: {got}')


def report(v):
    out = ['Macro-F1 points, rounds 65-96. Positive = more damage in the first method or condition.',
           f"New seeds {' '.join(map(str, NEW))}. Original seeds {' '.join(map(str, OLD))}.", '']
    for name, (_, _, _, _, signs) in TESTS.items():
        out += [f'=== {name}: {TITLE[name]} ===']
        for d in IDS + IMAGES:
            new, old = v.test(name, d, NEW), v.test(name, d, OLD)
            out += [f"{d:14} new  {text(new)} | {judge(name, new, signs and signs[d])}", f"{'':14} old  {text(old)} | {ten(old + new)}"]
            if name in ('M1', 'M3', 'M5 FedDF', 'M5 DC-FL'):
                out.append(f"{'':14} new, % of the clean score  {text(v.test(name, d, NEW, percent=True))}")
        out.append('')
    out += ['=== M4b: sign flip 20 %, later rounds, runs that keep at least 10 points ===']
    for d in IDS + IMAGES:
        a, b = v.left(d, NEW, ('HSM', CFA)), v.left(d, NEW, ('HS', FED))
        n, m = (sum(q is not None and q >= 10 for q in x) for x in (a, b))
        lost = sum(q is None for q in a + b)
        verdict = 'CONFIRMED' if n > m and not lost else 'SAME DIRECTION' if n > m else 'NOT CONFIRMED'
        out += [f'{d:14} ClusterFedAvg {n} of 5, FedAvg {m} of 5 | {verdict}' + (f' ({lost} runs without result)' if lost else ''),
                f"{'':14} ClusterFedAvg {' '.join('none' if q is None else f'{q:.1f}' for q in a)} | FedAvg {' '.join('none' if q is None else f'{q:.1f}' for q in b)}"]
    out += ['', '=== No prediction: sign flip 30 %, non-IID, ClusterFedAvg minus FedAvg ===']
    for d in IDS + IMAGES:
        x = []
        for s in NEW:
            pair = [v.damage(d, s, arm, 'sign_flip-30') for arm in (('HSM', CFA), ('HS', FED))]
            x.append(None if None in pair else st.fmean(pair[0]) - st.fmean(pair[1]))
        out.append(f'{d:14} new  {text(x)}')
    return '\n'.join(out) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--cloud', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-REPEAT-ANALYSIS')
    p.add_argument('--final', action='store_true')
    args = p.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    target = args.out / 'repeat-values.csv'
    rows, missing = load(args.cloud, target)
    if any(m[1] in OLD for m in missing if m[4] != 'sign_flip-30' or m[2] != 'HSM'):
        raise SystemExit(f'Runs of the original seeds are missing: {[m for m in missing if m[1] in OLD][:5]}. Has OneDrive finished syncing?')
    values = Values(rows)
    check(values)
    print('The original seeds give the known results.')
    gone = [m for m in missing if m[1] in NEW]
    page = f'{580 - len(gone)} of 580 new runs read\n' + ''.join('  no result: ' + ' '.join(map(str, m)) + '\n' for m in gone)
    ended = sorted({(r['dataset'], r['seed'], r['condition'], r['method'], r['cell'], r['collapse_round'])
                    for r in rows if r['collapse_round'] and int(r['seed']) in NEW})
    page += ''.join('  collapsed: ' + ' '.join(map(str, m[:5])) + f' in round {m[5]}\n' for m in ended)
    if gone and not args.final:
        print(page + '\nResults stay closed until all runs are there. If the missing runs have collapsed, add --final')
        return 1
    page += '\n' + report(values)
    (args.out / 'repeat.txt').write_text(page, encoding='utf-8')
    with ZipFile(args.out / 'repeat-results.zip', 'w', ZIP_DEFLATED) as z:
        for f in ('repeat.txt', 'repeat-values.csv'):
            z.write(args.out / f, f)
    print(page)
    print('Send me this file:', args.out / 'repeat-results.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
