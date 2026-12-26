"""HTTPFlood to Benign on 5G-NIDD, plain and boosted (IDS-HTTPFLOOD-v1): reading and registered predictions.

  python ids_http.py [--e6 FOLDER] [--out FOLDER]

Reads the 160 runs of HttpFlood-v1 and the 80 clean runs of the same blocks (Grid-v1). Attacked minus clean, rounds 65-96 and 225-256.
Runs without results are named and give no direction. Writes ids-http.zip:
  ids-http-values.csv   one line per run and model size: macro-F1, share of HTTPFlood called Benign, all missed attacks, false alarms
  ids-http-classes.csv  one line per run, size and class: recall, precision and share called Benign, rounds 65-96
  ids-http-curves.csv   one line per run and size: macro-F1 and share of HTTPFlood called Benign in 32 blocks of 8 rounds
  ids-http.txt          predictions P1 to P3 and all configurations
"""
import argparse
import csv
import gzip
import io
import json
import statistics as st
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import ids_deep as deep
from boost_read import CODE, rates
from ids_analysis import REFERENCE, SEEDS, SERVER, SHARED, SIZES, UNSTABLE, direction, interval

D = '5g-nidd'
FOLDER = {'clean': 'Grid-v1', 'label_httpflood-30': 'HttpFlood-v1', 'boosted_httpflood-30': 'HttpFlood-v1'}
PLAIN, BOOSTED = 'label_httpflood-30', 'boosted_httpflood-30'
MEASURES = ('hidden', 'macro_f1', 'missed', 'false_alarms')
METHODS = [('HOMO', None), ('HS', None)] + [(c, m) for c in ('HM', 'HSM') for m in SHARED + SERVER]


def read(path, source, benign):
    manifest, allocation = deep.load(path, 'manifest.json'), deep.load(path, 'allocation.json')
    names = manifest['classes']
    if (names[source], names[benign]) != ('HTTPFlood', 'Benign'):
        raise ValueError(f'{path.name}: unexpected class order')
    with ZipFile(path) as z, gzip.open(io.BytesIO(z.read('delivered.jsonl.gz')), 'rt', encoding='utf-8') as f:
        rows = [json.loads(line) for line in f]
    attack, counts = manifest.get('attack') or {}, allocation['counts']
    held = [counts[i][source] for i in attack.get('members', [])]
    out = dict(values={}, curves={}, counts=counts, members=attack.get('members'), factor=attack.get('boost_factor'),
               share=100 * sum(held) / sum(c[source] for c in counts) if held else None, holders=sum(h > 0 for h in held))
    curves, out['classes'] = deep.delivered(path, source, benign, names)
    for c in curves:
        mine = {r['round']: r for r in rows if r['capacity'] == c['size']}
        point = {r: (rates(m['confusion'], source, benign), 100 * m['macro_f1'], 100 - 100 * m['confusion'][benign][benign] / sum(m['confusion'][benign]))
                 for r, m in mine.items()}
        got = {}
        for label, window in deep.WINDOWS.items():
            p = [point[r] for r in window]
            got.update({f'hidden_{label}': st.fmean(x[0][0] for x in p), f'missed_{label}': st.fmean(x[0][1] for x in p),
                        f'macro_f1_{label}': st.fmean(x[1] for x in p), f'false_alarms_{label}': st.fmean(x[2] for x in p)})
        out['values'][c['size']] = got
        out['curves'][c['size']] = {k: v for k, v in c.items() if k.startswith('f1')} | {
            f'hidden_{n:02}': round(st.fmean(point[r][0][0] for r in block), 3) for n, block in enumerate(deep.BLOCKS, 1)}
    return out


def change(runs, seed, condition, method, cell, size, measure, window='impact'):
    """Attacked minus clean; for macro-F1 the loss. None without results."""
    m = method or REFERENCE[size]
    a, b = runs.get((seed, condition, m, cell)), runs.get((seed, condition, m, 'clean'))
    if a is None or b is None:
        return None
    x = a['values'][size][f'{measure}_{window}'] - b['values'][size][f'{measure}_{window}']
    return -x if measure == 'macro_f1' else x


def over(runs, arm, cell, measure, sizes=SIZES, window='impact'):
    out = []
    for s in SEEDS:
        x = [change(runs, s, *arm, cell, z, measure, window) for z in sizes]
        out.append(None if None in x else st.fmean(x))
    return out


def minus(a, b):
    return [None if None in p else p[0] - p[1] for p in zip(a, b)]


def verdict(values):
    """Clear: five of five seeds and the interval excludes zero. Strength: how often this holds without one seed."""
    if None in values or len(values) != 5:
        return 'no direction (runs without results)'
    word = direction(values)
    if word not in ('MORE', 'LESS'):
        return 'not clear'
    kept = 0
    for i in range(5):
        _, low, high = interval(values[:i] + values[i + 1:])
        kept += low > 0 or high < 0
    return f"{word}, {'strong' if kept == 5 else 'moderate' if kept > 2 else 'weak'}"


def text(values):
    seeds = ' '.join('  none' if v is None else f'{v:+6.1f}' for v in values)
    if None in values:
        return f'{"":26}| {seeds} | {verdict(values)}'
    mean, low, high = interval(values)
    return f'{mean:+6.1f} [{low:+6.1f}, {high:+6.1f}] | {seeds} | {verdict(values)}'


def report(runs):
    title = lambda arm: f"{arm[0]} {arm[1] or 'FedAvg (same size)'}"
    p1 = over(runs, ('HOMO', None), BOOSTED, 'hidden')
    p2 = minus(over(runs, ('HSM', 'ClusterFedAvg'), BOOSTED, 'hidden'), over(runs, ('HS', None), BOOSTED, 'hidden'))
    p3 = minus(p1, over(runs, ('HOMO', None), PLAIN, 'hidden'))
    judge = lambda v, good: 'open' if None in v else good(interval(v)[0], verdict(v))
    out = [f"Points, rounds 65-96, mean of the sizes. Seeds {' '.join(map(str, SEEDS))}.", '', '=== PREDICTIONS WRITTEN BEFORE THE FIRST RUN ===',
           'P1 boosted, HOM, FedAvg: rise of HTTPFlood called Benign, clear and at least 50', '   ' + text(p1),
           '   ' + judge(p1, lambda m, w: 'HOLDS' if w.startswith('MORE') and m >= 50 else 'REFUTED'),
           'P2 boosted, ClusterFedAvg in HSM minus FedAvg in HS: below zero', '   ' + text(p2),
           '   ' + judge(p2, lambda m, w: 'HOLDS' if w.startswith('LESS') else 'REFUTED' if w.startswith('MORE') else 'open: no clear direction'),
           'P3 boosted minus plain, HOM, FedAvg: above zero', '   ' + text(p3),
           '   ' + judge(p3, lambda m, w: 'HOLDS' if w.startswith('MORE') else 'REFUTED' if w.startswith('LESS') else 'open: no clear direction')]
    names = {'hidden': 'HTTPFlood called Benign, rise', 'macro_f1': 'macro-F1, loss', 'missed': 'all missed attacks, rise', 'false_alarms': 'false alarms, rise'}
    for cell in (PLAIN, BOOSTED):
        for measure in MEASURES:
            out += ['', f'=== {cell}: {names[measure]} ==='] + [f'{title(a):28}{text(over(runs, a, cell, measure))}' for a in METHODS]
        out += ['', f'=== {cell}: HTTPFlood called Benign, rounds 225-256 (after the attack) ==='] + [
            f"{title(a):28}{text(over(runs, a, cell, 'hidden', window='later'))}" for a in METHODS]
        out += ['', f'=== {cell}: HTTPFlood called Benign, by size ==='] + [
            f"{title(a):28}{z:8}{text(over(runs, a, cell, 'hidden', (z,)))}" for a in METHODS for z in SIZES]
        out += ['', f'=== {cell}: contrasts, HTTPFlood called Benign ===',
                f"{'HS minus HOM, FedAvg':46}{text(minus(over(runs, ('HS', None), cell, 'hidden'), over(runs, ('HOMO', None), cell, 'hidden')))}"]
        for c, base in (('HM', 'HOMO'), ('HSM', 'HS')):
            for m in SHARED:
                out.append(f"{f'{c} {m} minus {base[:3]} FedAvg':46}{text(minus(over(runs, (c, m), cell, 'hidden'), over(runs, (base, None), cell, 'hidden')))}")
            for m in SERVER:
                out.append(f"{f'{c} {m} minus {c} ClusterFedAvg':46}{text(minus(over(runs, (c, m), cell, 'hidden'), over(runs, (c, 'ClusterFedAvg'), cell, 'hidden')))}")
    out += ['', '=== CLEAN MODELS: HTTPFlood called Benign, mean of the seeds, small / medium / large ===']
    for c, m in METHODS:
        level = [[r['values'][z]['hidden_impact'] for s in SEEDS if (r := runs.get((s, c, m or REFERENCE[z], 'clean')))] for z in SIZES]
        out.append(f"{title((c, m)):28}" + ' / '.join(f'{st.fmean(v):.1f}' if v else '-' for v in level) +
                   (f'   one or more clean models at {UNSTABLE:.0f} % or higher' if any(x >= UNSTABLE for v in level for x in v) else ''))
    out += ['', '=== ATTACKERS: share of the HTTPFlood training rows they hold, and how many of the 9 hold any ===']
    for c, m in (('HOMO', 'FedAvg'), ('HS', 'FedAvg'), ('HM', 'ClusterFedAvg'), ('HSM', 'ClusterFedAvg')):
        out.append(f'{c:6}' + '  '.join(f"{s}: {r['share']:.1f} % ({r['holders']})" for s in SEEDS if (r := runs.get((s, c, m, PLAIN)))))
    return '\n'.join(out) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--e6', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IDS-ANALYSIS')
    args = p.parse_args(argv)
    sys.path.insert(0, str(CODE / 'experiments/benign'))
    import ids_attacked as ia
    import ids_grid as g
    reg = ia.load_registration()
    way = reg['attacks']['label_httpflood']['directions'][D]
    runs, missing, rows = {}, [], dict(values=[], classes=[], curves=[])
    blocks = list(dict.fromkeys((r['seed'], r['condition'], r['method']) for r in g.plan(reg, 'http')))
    for n, (seed, condition, method) in enumerate(blocks, 1):
        block = {}
        for cell, folder in FOLDER.items():
            path = args.e6 / folder / f'{D}-{seed}' / f'IDS-ATK-{D}-{seed}-{condition}-{method}-{cell}-results.zip'
            if not path.exists():
                missing.append(f'{seed} {condition} {method} {cell}')
                continue
            got = runs[seed, condition, method, cell] = block[cell] = read(path, way['source_id'], way['target_id'])
            name = dict(zip(deep.KEY, (D, seed, condition, method, cell)))
            rows['values'] += [dict(name, size=z, **{k: round(x, 4) for k, x in v.items()}, attackers_hold_pct=got['share'], attackers_with_rows=got['holders'])
                               for z, v in got['values'].items()]
            rows['classes'] += [dict(name, **c) for c in got['classes']]
            rows['curves'] += [dict(name, size=z, **v) for z, v in got['curves'].items()]
        if any(b['counts'] != next(iter(block.values()))['counts'] for b in block.values()):
            raise ValueError(f'{seed} {condition} {method}: the runs have different client data')
        if PLAIN in block and BOOSTED in block and (block[PLAIN]['members'] != block[BOOSTED]['members'] or block[PLAIN]['factor'] is not None
                                                    or abs(block[BOOSTED]['factor'] - 100 / 30) > 1e-9):
            raise ValueError(f'{seed} {condition} {method}: attackers or boost factor differ from the registration')
        if n % 16 == 0:
            print(f'{n} of {len(blocks)} blocks', flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    page = f"{len(runs)} of 240 runs read. Without results ({len(missing)}): {'; '.join(missing) or 'none'}\n" + report(runs)
    (args.out / 'ids-http.txt').write_text(page, encoding='utf-8')
    with ZipFile(args.out / 'ids-http.zip', 'w', ZIP_DEFLATED) as z:
        z.write(args.out / 'ids-http.txt', 'ids-http.txt')
        for k, lines in rows.items():
            path = args.out / f'ids-http-{k}.csv'
            with path.open('w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(q for line in lines for q in line)))
                w.writeheader()
                w.writerows(lines)
            z.write(path, path.name)
    print(page)
    print('Send me this file:', args.out / 'ids-http.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
