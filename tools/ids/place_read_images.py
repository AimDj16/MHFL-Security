"""PLACE-v1, image part: are the 60 runs complete, do the clean runs repeat, and did the written predictions hold?

  python place_read_images.py [--cloud FOLDER] [--out FOLDER]

Same order and same rule as place_read.py (the IDS part). Results stay closed until every check before them has passed.
Reads files, trains nothing. Written before any image result of PLACE-v1 was opened, after the IDS part was read.
Writes place-images.txt and place-images-values.csv, packed in place-images-results.zip.
"""
import argparse
import csv
import json
import statistics as st
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import image_read as ir
from place_read import REG, SEEDS, UNTARGETED, clear, judge, placement, text

IMAGES, FLIP = ('cifar10', 'fashion-mnist'), 'label_targeted'
NEW = placement.cells('images')
OLD = ['clean', 'label_random-30', 'label_random-10', 'sign_flip-30', 'sign_flip-10', 'label_targeted-30']
# Means of the old runs with nine random attackers, from the main study
KNOWN = {('cifar10', 'label_random-30'): 14.62, ('cifar10', 'sign_flip-30'): 36.80, ('cifar10', 'label_targeted-30'): 22.96,
         ('fashion-mnist', 'label_random-30'): 4.13, ('fashion-mnist', 'sign_flip-30'): 50.14, ('fashion-mnist', 'label_targeted-30'): 26.87}
MEASURES = [f'{m}_{w}' for m in ('class_recall', 'to_target', 'macro_f1') for w in ir.WINDOWS]
FIELDS = ['dataset', 'seed', 'part', 'cell', 'clients', 'share_held', 'pcs', *MEASURES]


def row(d, s, cell):
    return dict(dataset=d, seed=s, condition='HS', method='FedAvg-Medium', cell=cell)


def copies(cloud, part, d, s, cell):
    return ir.find(Path(cloud) / 'E6-Images' / part / f'{d}-{s}', ir.g.name_of(row(d, s, cell)))


def measure(run, d):
    """In percent, mean over the rounds of a window."""
    line, name = run['rounds'][0], REG['untargeted_class'][d]
    series = lambda k: line[2 + 193 * k:2 + 193 * (k + 1)]
    recall = {w: r for _, w, c, r, _ in run['classes'] if c == name}
    out = {}
    for w, window in ir.WINDOWS.items():
        out.update({f'class_recall_{w}': recall[w], f'to_target_{w}': st.fmean(series(1)[r] for r in window),
                    f'macro_f1_{w}': st.fmean(series(0)[r] for r in window)})
    return out


def effect(v, d, cell, window='impact', what=None):
    """Harm per seed in points: recall lost, or more source images called the target class."""
    key = what or ('to_target' if cell.startswith(FLIP) else 'class_recall')
    sign = 1 if key == 'to_target' else -1
    return [sign * (v[d, s, cell][f'{key}_{window}'] - v[d, s, 'clean'][f'{key}_{window}']) for s in SEEDS]


def report(v):
    less = lambda d, a, b: [p - q for p, q in zip(effect(v, d, a), effect(v, d, b))]
    out = ['Points, mean [95 % interval] | seeds ' + ' '.join(map(str, SEEDS)), '',
           '=== Harm to the class in the attack rounds (65-96) ===']
    for d in IMAGES:
        for k in (*UNTARGETED, FLIP):
            out.append(f"{d}, {k}, class {REG['targeted_source' if k == FLIP else 'untargeted_class'][d]}")
            arms = [('3 with most rows', f'{k}-10-high'), ('3 with no row', f'{k}-10-none'), ('9 random', f'{k}-30'), ('3 random', f'{k}-10')]
            out += [f'   {label:17}{text(effect(v, d, c))}' for label, c in arms if (d, SEEDS[0], c) in v]
    for title, kinds, other in (('P1: 3 with most rows do more harm than 3 with no row', UNTARGETED, '-10-none'),
                                ('P2: 3 with most rows do more harm than 9 random', UNTARGETED, '-30'),
                                ('P3: targeted flip, 3 with most rows do more than 9 random', (FLIP,), '-30')):
        out += ['', f'=== {title} ===']
        for d in IMAGES:
            for k in kinds:
                x = less(d, f'{k}-10-high', k + other)
                out.append(f'{d:15}{k:16}{text(x)} | {judge(x)}')
    out += ['', '=== Exploratory, no prediction: against 3 random, same number of attackers ===']
    out += [f"{d:15}{k:16}{text(less(d, f'{k}-10-high', f'{k}-10'))}{' | clear' if clear(less(d, f'{k}-10-high', f'{k}-10')) else ''}"
            for d in IMAGES for k in UNTARGETED]
    for title, window, what in (('macro-F1 lost in the attack rounds', 'impact', 'macro_f1'), ('harm left in rounds 161-192', 'later', None)):
        out += ['', f'=== Exploratory: {title} ===']
        out += [f'{d:15}{c:26}{text(effect(v, d, c, window, what))}' for d in IMAGES for c in NEW[1:]]
    return '\n'.join(out) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--cloud', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-PLACE-ANALYSIS')
    args = p.parse_args(argv)
    owner = {(r['dataset'], r['seed']): r['pc'] for r in placement.image_rows()}
    gone = [(d, s, c) for d in IMAGES for s in SEEDS for c in NEW if not copies(args.cloud, 'Place-v1', d, s, c)]
    page = [f'1. {60 - len(gone)} of 60 image placement runs are in OneDrive']
    if gone:
        print('\n'.join(page + [f'   not there yet: {d} {s} {c}   (share of {owner[d, s]}, a helper may have it)' for d, s, c in gone]))
        print('\nResults stay closed until all 60 are there. If the PCs say they finished, wait for OneDrive and run this again.')
        return 1
    old = [(d, s, c) for d in IMAGES for s in SEEDS for c in OLD if not copies(args.cloud, 'Grid-v1', d, s, c)]
    if old:
        raise SystemExit(f'STOP: {len(old)} runs of the main study are not in OneDrive here, for example {old[0]}')
    events = ir.g.load_registration()['events']
    v, lines, same, wrong, shares = {}, [], 0, [], {}
    for d in IMAGES:
        for s in SEEDS:
            print(f'reading {d} {s}', flush=True)
            before = None
            for part, cells in (('Grid-v1', OLD), ('Place-v1', NEW)):
                for c in cells:
                    paths, tables = copies(args.cloud, part, d, s, c), set()
                    for path in paths:
                        with ZipFile(path) as z:
                            tables.add(z.read('rounds.csv'))
                            attack = json.loads(z.read('run/attack.json')) if c != 'clean' else {}
                    if len(tables) > 1:
                        wrong.append(f'copies of {part} {d} {s} {c} differ')
                    run = ir.read(paths[0], row(d, s, c), events[d])
                    if run['run']['collapse_round'] is not None:
                        wrong.append(f"{part} {d} {s} {c} collapsed in round {run['run']['collapse_round']}")
                        continue
                    if c == 'clean':
                        scores = run['rounds'][0][:2 + 193 * 3], run['classes']
                        if part == 'Grid-v1':
                            before = scores
                        elif scores == before:
                            same += 1
                        else:
                            wrong.append(f'clean run {d} {s} is not the same as before')
                    base, arm = placement.split(c)
                    where = attack.get('config') or {}
                    if arm:
                        kind = base.rsplit('-', 1)[0]
                        cls = ir.CLASSES[d].index(placement.class_of(d, kind))
                        ok = (where.get('placement'), where.get('class_id'), len(attack['members'])) == (arm, cls, 3)
                        if not ok or (arm == 'none') != (where['class_share'] == 0):
                            wrong.append(f'attackers of {d} {s} {c} are not as planned')
                        elif arm == 'high':
                            shares.setdefault((d, kind == FLIP), []).append(100 * where['class_share'])
                    m = measure(run, d)
                    if not (part == 'Place-v1' and c == 'clean'):
                        v[d, s, c] = m
                    lines.append(dict(dataset=d, seed=s, part=part, cell=c, clients=' '.join(map(str, run['members'])),
                                      share_held=where.get('class_share', ''), pcs=run['run']['pcs'], **m))
    page.append(f'2. {same} of 10 clean runs give the same scores as before in every round')
    for (d, flip), x in shares.items():
        want = REG['share_of_the_class_held']['targeted_high_mean_pct' if flip else 'untargeted_high_mean_pct'][d]
        if abs(st.fmean(x) - want) > .06:
            wrong.append(f'attackers on {d} hold {st.fmean(x):.1f} %, planned {want}')
    page.append('3. attackers ' + ('NOT AS PLANNED' if any('attackers' in w for w in wrong) else 'as planned'))
    if not any('collapsed' in w for w in wrong):
        for (d, c), want in KNOWN.items():
            got = st.fmean(effect(v, d, c))
            if abs(got - want) > .011:
                wrong.append(f'known result {d} {c} should be {want}, got {got:.2f}')
        page.append('4. ' + ('KNOWN RESULTS DIFFER' if any('known' in w for w in wrong) else 'the old runs give the known results'))
    if wrong:
        print('\n'.join(page + ['   PROBLEM: ' + w for w in wrong]) + '\n\nSTOP. The results stay closed. Send me this text.')
        return 1
    page = '\n'.join(page) + '\n\n' + report(v)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / 'place-images.txt').write_text(page, encoding='utf-8')
    with (args.out / 'place-images-values.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(lines)
    with ZipFile(args.out / 'place-images-results.zip', 'w', ZIP_DEFLATED) as z:
        for f in ('place-images.txt', 'place-images-values.csv'):
            z.write(args.out / f, f)
    print(page)
    print('Send me this file:', args.out / 'place-images-results.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
