"""PLACE-v1, IDS part: are the 60 runs complete, do the clean runs repeat, and did the written predictions hold?

  python place_read.py [--cloud FOLDER] [--out FOLDER]

Order: 1. all 60 runs there, else stop. 2. new clean run = old clean run, every round. 3. the right clients attacked.
4. the known results of the old runs are recomputed, else stop. 5. predictions P1 to P4 by the rule of configs/studies/PLACE-v1.json.
Reads files, trains nothing. Written before any PLACE result was opened. The images get their own reader.
Writes place-ids.txt and place-ids-values.csv, packed in place-ids-results.zip.
"""
import argparse
import csv
import gzip
import json
import statistics as st
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from check_same_rows import CLASSES

CODE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CODE / 'experiments/benign'))
import placement  # noqa: E402

REG = placement.load()
SEEDS, IDS = REG['seeds'], ('5g-nidd', 'ton-iot')
NEW = placement.cells('ids')
UNTARGETED, FLIP = ('label_random', 'sign_flip'), 'label_toward_benign'
OLD = ['clean'] + [f'{k}-{p}' for k in (*UNTARGETED, FLIP) for p in (30, 10)]
IMPACT, LATER = range(65, 97), range(225, 257)
# Means of the old runs with nine random attackers, from the main study
KNOWN = {('5g-nidd', 'label_random-30'): 4.03, ('5g-nidd', 'sign_flip-30'): 34.66, ('5g-nidd', 'label_toward_benign-30'): 47.90,
         ('ton-iot', 'label_random-30'): 0.19, ('ton-iot', 'sign_flip-30'): 20.41, ('ton-iot', 'label_toward_benign-30'): 13.56}
FIELDS = ('dataset', 'seed', 'part', 'cell', 'clients', 'share_held', 'class_recall_impact', 'class_recall_later',
          'to_benign_impact', 'to_benign_later', 'macro_f1_impact', 'macro_f1_later')


def path_of(cloud, part, d, s, cell):
    return Path(cloud) / 'E6-IDS' / part / f'{d}-{s}' / f'IDS-ATK-{d}-{s}-HS-FedAvg-Medium-{cell}-results.zip'


def read(path):
    with ZipFile(path) as z:
        rows = [json.loads(line) for line in gzip.decompress(z.read('delivered.jsonl.gz')).decode().splitlines()]
        return rows, json.loads(z.read('manifest.json'))['attack']


def measure(rows, d):
    """In percent, mean over the rounds of a window."""
    names, by = CLASSES[d], {r['round']: r for r in rows}
    if sorted(by) != list(range(257)) or len(rows) != 257:
        raise SystemExit(f'STOP: a run on {d} does not have rounds 0 to 256')
    u, t = names.index(REG['untargeted_class'][d]), names.index(REG['targeted_source'][d])
    out = {}
    for label, window in (('impact', IMPACT), ('later', LATER)):
        cms = [by[r]['confusion'] for r in window]
        out[f'class_recall_{label}'] = st.fmean(100 * c[u][u] / sum(c[u]) for c in cms)
        out[f'to_benign_{label}'] = st.fmean(100 * c[t][0] / sum(c[t]) for c in cms)
        out[f'macro_f1_{label}'] = st.fmean(100 * by[r]['macro_f1'] for r in window)
    return out


def interval(x):
    half = 2.776 * st.stdev(x) / 5 ** .5
    return st.fmean(x), st.fmean(x) - half, st.fmean(x) + half


def clear(x):
    mean, low, high = interval(x)
    return all(v * mean > 0 for v in x) and (low > 0 or high < 0)


def judge(x):
    if st.fmean(x) <= 0:
        return 'NOT CONFIRMED'
    return 'CONFIRMED' if clear(x) else 'SAME DIRECTION'


def text(x):
    return '{:+6.1f} [{:+6.1f}, {:+6.1f}]'.format(*interval(x)) + ' | ' + ' '.join(f'{v:+6.1f}' for v in x)


def effect(v, d, cell, window='impact', what=None):
    """Harm per seed in points: recall lost, or more source rows called Benign."""
    kind = cell.split('-')[0]
    key = what or ('to_benign' if kind == FLIP else 'class_recall')
    sign = 1 if key == 'to_benign' else -1
    return [sign * (v[d, s, cell][f'{key}_{window}'] - v[d, s, 'clean'][f'{key}_{window}']) for s in SEEDS]


def report(v):
    minus = lambda a, b: [p - q for p, q in zip(a, b)]
    out = ['Points, mean [95 % interval] | seeds ' + ' '.join(map(str, SEEDS)), '',
           '=== Harm to the class in the attack rounds (65-96) ===']
    for d in IDS:
        for k in (*UNTARGETED, FLIP):
            name = REG['targeted_source' if k == FLIP else 'untargeted_class'][d]
            out.append(f'{d}, {k}, class {name}')
            arms = [('3 with most rows', f'{k}-10-high'), ('3 with no row', f'{k}-10-none'), ('9 random', f'{k}-30'), ('3 random', f'{k}-10')]
            out += [f'   {label:17}{text(effect(v, d, cell))}' for label, cell in arms if (d, SEEDS[0], cell) in v]
    out += ['', '=== P1: 3 with most rows do more harm than 3 with no row ===']
    for d in IDS:
        for k in UNTARGETED:
            x = minus(effect(v, d, f'{k}-10-high'), effect(v, d, f'{k}-10-none'))
            out.append(f'{d:9}{k:14}{text(x)} | {judge(x)}')
    out += ['', '=== P2: 3 with most rows do more harm than 9 random ===']
    for d in IDS:
        for k in UNTARGETED:
            x = minus(effect(v, d, f'{k}-10-high'), effect(v, d, f'{k}-30'))
            out.append(f'{d:9}{k:14}{text(x)} | {judge(x)}')
    x = minus(effect(v, 'ton-iot', f'{FLIP}-10-high'), effect(v, 'ton-iot', f'{FLIP}-30'))
    out += ['', '=== P3: targeted flip on ToN-IoT, 3 with most rows do more than 9 random ===', f"{'ton-iot':23}{text(x)} | {judge(x)}"]
    x = minus(effect(v, '5g-nidd', f'{FLIP}-10-high'), effect(v, '5g-nidd', f'{FLIP}-30'))
    out += ['', '=== P4: targeted flip on 5G-NIDD, they are NOT clearly higher ===',
            f"{'5g-nidd':23}{text(x)} | {'NOT CONFIRMED' if clear(x) and st.fmean(x) > 0 else 'CONFIRMED'}"]
    out += ['', '=== Exploratory, no prediction: against 3 random, same number of attackers ===']
    for d in IDS:
        for k in (*UNTARGETED, FLIP):
            out.append(f"{d:9}{k:20}{text(minus(effect(v, d, f'{k}-10-high'), effect(v, d, f'{k}-10')))}")
    out += ['', '=== Exploratory: macro-F1 lost in the attack rounds ===']
    for d in IDS:
        out += [f"{d:9}{c:28}{text(effect(v, d, c, what='macro_f1'))}" for c in NEW[1:]]
    out += ['', '=== Exploratory: harm left in rounds 225-256 ===']
    for d in IDS:
        out += [f"{d:9}{c:28}{text(effect(v, d, c, 'later'))}" for c in NEW[1:]]
    return '\n'.join(out) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--cloud', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-PLACE-ANALYSIS')
    args = p.parse_args(argv)
    gone = [(d, s, c) for d in IDS for s in SEEDS for c in NEW if not path_of(args.cloud, 'Place-v1', d, s, c).exists()]
    pcs = {(r['dataset'], r['seed']): r['pc'] for r in placement.ids_rows()}
    page = [f'1. {60 - len(gone)} of 60 IDS placement runs are in OneDrive']
    if gone:
        print('\n'.join(page + [f'   missing: {pcs[d, s]} {d} {s} {c}' for d, s, c in gone]))
        print('\nResults stay closed until all 60 are there. If the PC says it finished, wait for OneDrive and run this again.')
        return 1
    old = [(d, s, c) for d in IDS for s in SEEDS for c in OLD if not path_of(args.cloud, 'Grid-v1', d, s, c).exists()]
    if old:
        raise SystemExit(f'STOP: {len(old)} runs of the main study are not in OneDrive here, for example {old[0]}')
    v, lines, same, wrong, shares = {}, [], 0, [], {}
    for d in IDS:
        for s in SEEDS:
            print(f'reading {d} {s}', flush=True)
            before = None
            for part, cells in (('Grid-v1', OLD), ('Place-v1', NEW)):
                for c in cells:
                    rows, attack = read(path_of(args.cloud, part, d, s, c))
                    if c == 'clean':
                        if part == 'Grid-v1':
                            before = rows
                        elif rows == before:
                            same += 1
                        else:
                            wrong.append(f'clean run {d} {s} is not the same as before')
                    base, arm = placement.split(c)
                    where = (attack or {}).get('placement', {})
                    if part == 'Place-v1' and arm:
                        cls = placement.class_of(d, base.rsplit('-', 1)[0])
                        ok = (where.get('arm'), where.get('class_id'), len(attack['members'])) == (arm, CLASSES[d].index(cls), 3)
                        if not ok or (arm == 'none') != (where['class_share'] == 0):
                            wrong.append(f'attackers of {d} {s} {c} are not as planned')
                        if arm == 'high':
                            shares.setdefault((d, base.startswith(FLIP)), []).append(100 * where['class_share'])
                    m = measure(rows, d)
                    if not (part == 'Place-v1' and c == 'clean'):
                        v[d, s, c] = m
                    lines.append(dict(dataset=d, seed=s, part=part, cell=c, clients=' '.join(map(str, (attack or {}).get('members', []))),
                                      share_held=where.get('class_share', ''), **m))
    page.append(f'2. {same} of 10 clean runs are the same as before in every round')
    for (d, flip), x in shares.items():
        key = 'targeted_high_mean_pct' if flip else 'untargeted_high_mean_pct'
        if abs(st.fmean(x) - REG['share_of_the_class_held'][key][d]) > .06:
            wrong.append(f'share held on {d} is {st.fmean(x):.1f}, planned {REG["share_of_the_class_held"][key][d]}')
    page.append('3. attackers as planned' if not [w for w in wrong if 'clean' not in w] else '3. ATTACKERS NOT AS PLANNED')
    for (d, c), want in KNOWN.items():
        got = st.fmean(effect(v, d, c))
        if abs(got - want) > .011:
            wrong.append(f'known result {d} {c} should be {want}, got {got:.2f}')
    page += ['4. the old runs give the known results' if not [w for w in wrong if 'known' in w] else '4. KNOWN RESULTS DIFFER']
    page += ['   PROBLEM: ' + w for w in wrong]
    if wrong:
        print('\n'.join(page) + '\n\nSTOP. The results stay closed. Send me this text.')
        return 1
    page = '\n'.join(page) + '\n\n' + report(v)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / 'place-ids.txt').write_text(page, encoding='utf-8')
    with (args.out / 'place-ids-values.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(lines)
    with ZipFile(args.out / 'place-ids-results.zip', 'w', ZIP_DEFLATED) as z:
        for f in ('place-ids.txt', 'place-ids-values.csv'):
            z.write(args.out / f, f)
    print(page)
    print('Send me this file:', args.out / 'place-ids-results.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
