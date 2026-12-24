"""DC-FL with and without validation (IDS-DCFL-V0-v1), registered comparison.

  python ids_dcfl.py [--e6 FOLDER] [--out FOLDER]

Reads the 80 runs without validation (DcflV0-v1) and the matching DCFL-S4 runs (Grid-v1). Each arm is measured against its own
clean run. Positive difference = more damage without validation. Collapsed runs are named and never averaged away.
Writes ids-dcfl.zip with curves (32 blocks of 8 rounds), classes (rounds 65-96) and the server decisions of DCFL-S4.
"""
import argparse
import csv
import json
import statistics as st
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import ids_deep as deep
from boost_read import CODE
from ids_analysis import direction, interval

SEEDS = (42, 211, 307, 509, 701)
ARMS = {'DCFL-V0': 'DcflV0-v1', 'DCFL-S4': 'Grid-v1'}
CELLS = ('label_random-30', 'label_toward_benign-30', 'sign_flip-30')
WINDOWS = {'65-96': range(9, 13), '225-256': range(29, 33)}


def read(e6, d, seed, condition, method, cell, way):
    path = Path(e6) / ARMS[method] / f'{d}-{seed}' / f'IDS-ATK-{d}-{seed}-{condition}-{method}-{cell}-results.zip'
    if not path.exists():
        return None
    manifest, allocation = deep.load(path, 'manifest.json'), deep.load(path, 'allocation.json')
    curves, classes = deep.delivered(path, way['source_id'], way['target_id'], manifest['classes'])
    normal = manifest['classes'][way['target_id']]
    out = dict(curves={c['size']: c for c in curves}, classes=classes, same=(allocation['counts'], (manifest.get('attack') or {}).get('members')),
               false={c['size']: 100 - c['recall'] for c in classes if c['class'] == normal}, decisions={})
    if method == 'DCFL-S4':
        out['decisions'] = deep.decisions(deep.load(path, 'history.json'))
    return out


def level(run, size, measure, window):
    if measure == 'false alarms':
        return run['false'][size]
    return st.fmean(run['curves'][size][f"{'f1' if measure == 'macro-F1' else 'ev'}_{b:02}"] for b in WINDOWS[window])


def damage(runs, d, seed, condition, method, cell, sizes, measure, window):
    clean, hit = runs.get((d, seed, condition, method, 'clean')), runs.get((d, seed, condition, method, cell))
    if clean is None or hit is None:
        return None
    x = st.fmean(level(hit, s, measure, window) - level(clean, s, measure, window) for s in sizes)
    return -x if measure == 'macro-F1' else x


def text(values):
    seeds = ' '.join('collapsed' if v is None else f'{v:+.1f}' for v in values)
    got = [v for v in values if v is not None]
    if len(got) < 5:
        return f"{len(got)} seeds, mean {st.fmean(got):+.1f} | {seeds} | no direction" if got else f'no pair | {seeds}'
    mean, low, high = interval(got)
    return f'{mean:+6.1f} [{low:6.1f}, {high:6.1f}] | {seeds} | {direction(got)}'


def report(runs):
    out = ['Damage in points. Difference = without validation minus with validation. Positive: validation helps.', 'Seeds ' + ' '.join(map(str, SEEDS))]
    for d in ('5g-nidd', 'ton-iot'):
        for condition in ('HM', 'HSM'):
            out.append(f'\n=== {d} {condition} ===')
            for m in ARMS:
                got = [None if (r := runs.get((d, s, condition, m, 'clean'))) is None else st.fmean(level(r, z, 'macro-F1', '65-96') for z in deep.SIZES) for s in SEEDS]
                out.append(f'  clean macro-F1 {m}  ' + ' '.join('-' if v is None else f'{v:.1f}' for v in got))
            for cell in CELLS:
                main = 'missed attacks' if 'benign' in cell else 'macro-F1'
                out.append(f'  {cell}, main measure {main}')
                for measure, window in ((main, '65-96'), (main, '225-256'), *((x, '65-96') for x in ('macro-F1', 'missed attacks', 'false alarms') if x != main)):
                    out.append(f'    {measure}, rounds {window}')
                    x = {m: [damage(runs, d, s, condition, m, cell, deep.SIZES, measure, window) for s in SEEDS] for m in ARMS}
                    for m in ARMS:
                        out.append(f'      {m}     {text(x[m])}')
                    out.append(f"      difference  {text([None if None in p else p[0] - p[1] for p in zip(x['DCFL-V0'], x['DCFL-S4'])])}")
                for size in deep.SIZES:
                    x = [[damage(runs, d, s, condition, m, cell, (size,), main, '65-96') for s in SEEDS] for m in ARMS]
                    out.append(f'    {size:7} difference  {text([None if None in p else p[0] - p[1] for p in zip(*x)])}')
                same = [r['decisions'].get('large_and_all_accepted_impact') if (r := runs.get((d, s, condition, 'DCFL-S4', cell))) else None for s in SEEDS]
                out.append('    rounds 65-96 in which DCFL-S4 decided exactly like the version without validation, %: ' + ' '.join('-' if v is None else f'{100 * v:.0f}' for v in same))
    return '\n'.join(out) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--e6', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IDS-ANALYSIS')
    args = p.parse_args(argv)
    sys.path.insert(0, str(CODE / 'experiments/benign'))
    import ids_attacked as ia
    ways = ia.load_registration()['attacks']['label_toward_benign']['directions']
    runs, missing, rows = {}, [], dict(curves=[], classes=[], decisions=[])
    for d in ('5g-nidd', 'ton-iot'):
        for seed in SEEDS:
            for condition in ('HM', 'HSM'):
                for cell in ('clean', *CELLS):
                    pair = {}
                    for m in ARMS:
                        key = (d, seed, condition, m, cell)
                        got = read(args.e6, *key, ways[d])
                        if got is None:
                            missing.append(' '.join(map(str, key)))
                            continue
                        runs[key] = pair[m] = got
                        name = dict(zip(deep.KEY, key))
                        rows['curves'] += [dict(name, **c) for c in got['curves'].values()]
                        rows['classes'] += [dict(name, **c) for c in got['classes']]
                        if got['decisions']:
                            rows['decisions'].append(dict(name, **got['decisions']))
                    if len(pair) == 2 and pair['DCFL-V0']['same'] != pair['DCFL-S4']['same']:
                        raise ValueError(f'{d} {seed} {condition} {cell}: the two versions have different clients or attackers')
            print(f'{d} seed {seed} read', flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    page = f'{len(runs)} of 160 runs read. Without results ({len(missing)}): ' + '; '.join(missing or ['none']) + '\n' + report(runs)
    (args.out / 'ids-dcfl.txt').write_text(page, encoding='utf-8')
    with ZipFile(args.out / 'ids-dcfl.zip', 'w', ZIP_DEFLATED) as z:
        for k, lines in rows.items():
            path = args.out / f'ids-dcfl-{k}.csv'
            with path.open('w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(q for line in lines for q in line)))
                w.writeheader()
                w.writerows(lines)
            z.write(path, path.name)
        z.write(args.out / 'ids-dcfl.txt', 'ids-dcfl.txt')
    print(page)
    print('Send me this file:', args.out / 'ids-dcfl.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
