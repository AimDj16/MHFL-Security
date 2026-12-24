"""Second reading of the IDS result files: clients, classes, time course and server decisions (exploratory).

  python ids_deep.py [--e6 FOLDER] [--out FOLDER]

Can be stopped and continued: each block of 13 runs is stored in OUT/parts. At the end it writes
  ids-runs.csv     one line per run: poisoned rows, honest clients, update sizes, DC-FL decisions
  ids-curves.csv   one line per run and model size: macro-F1 and evasion in 32 blocks of 8 rounds
  ids-classes.csv  one line per run, model size and class: recall and precision over rounds 65-96
and packs the three into ids-deep.zip.
Honest clients are always the same 21: those that are not attackers at 30 percent, also in clean, 10 and 20 percent runs.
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

from boost_read import CODE, rates

SIZES = ('small', 'medium', 'large')
WINDOWS = {'impact': range(65, 97), 'later': range(225, 257)}
BLOCKS = [range(8 * i + 1, 8 * i + 9) for i in range(32)]
KEY = ('dataset', 'seed', 'condition', 'method', 'cell')
REFERENCE_CELL = 'label_random-30'


def load(path, name):
    with ZipFile(path) as z:
        return json.loads(z.read(name))


def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def client_rows(history):
    """The two trainers name the same fields differently."""
    for record in history:
        yield record['round'], [dict(id=c.get('id', c.get('client')), width=c['width'], before=c['before']['accuracy'],
                                     after=c['after']['accuracy'], l2=c['l2'], sent=c.get('sent_l2')) for c in record['clients']]


def clients(history, honest, sizes_of, windows=None):
    """Honest clients: how good is the received model on their own data, and how much do their updates differ?"""
    windows = windows or WINDOWS
    by_round = dict(client_rows(history))
    out = {}
    for label, window in windows.items():
        rounds = [by_round[r] for r in window if by_round.get(r)]
        got = {i: 100 * mean([c['before'] for rows in rounds for c in rows if c['id'] == i]) for i in honest}
        values = sorted(got.values())
        out[f'honest_mean_{label}'] = mean(values)
        out[f'honest_sd_{label}'] = st.pstdev(values)
        out[f'honest_worst3_{label}'] = mean(values[:3])
        for size in SIZES:
            out[f'honest_{size}_{label}'] = mean([v for i, v in got.items() if sizes_of[i] == size])
        spread, norm = [], []
        for rows in rounds:
            for size in SIZES:
                x = [c['l2'] for c in rows if c['id'] in honest and sizes_of[c['id']] == size]
                if len(x) > 1 and mean(x) > 0:
                    spread.append(st.pstdev(x) / mean(x))
                    norm.append(mean(x))
        out[f'update_spread_{label}'], out[f'update_norm_{label}'] = mean(spread), mean(norm)
    return out


def score(matrix):
    return sum(matrix[i][i] for i in range(len(matrix))) / sum(map(sum, matrix))


def decisions(history, windows=None):
    """DC-FL: share of rounds in which each size was the teacher, and how often a distilled model was accepted."""
    out = {}
    for label, window in (windows or WINDOWS).items():
        reports = [h['server']['decision'] for h in history if h['round'] in window and h.get('server', {}).get('decision')]
        if not reports:
            return {}
        for size in SIZES:
            out[f'teacher_{size}_{label}'] = mean([d['teacher'] == size for d in reports])
            action = [x['action'] for d in reports for x in d['decisions'] if x['source'] == size and x['action'] != 'teacher']
            out[f'accept_{size}_{label}'] = mean([a == 'accept' for a in action])
        out[f'large_and_all_accepted_{label}'] = mean([d['teacher'] == 'large' and all(
            x['action'] in ('teacher', 'accept') for x in d['decisions']) for d in reports])
        out[f'validation_accuracy_{label}'] = 100 * mean([score(x['before']) for d in reports for x in d['decisions'] if x['before']])
    return out


def exposure(manifest, allocation, source):
    attack = manifest.get('attack') or {}
    members, touched = attack.get('members', []), attack.get('affected_positions', {})
    counts = allocation['counts']
    held = [counts[i][source] for i in members]
    everything, total = sum(map(sum, counts)), sum(c[source] for c in counts)
    return dict(attackers=len(members), poisoned_rows_pct=100 * sum(v['count'] for v in touched.values()) / everything,
                attackers_with_source=sum(h > 0 for h in held),
                source_held_by_attackers_pct=100 * sum(held) / total if members else None)


def delivered(path, source, benign, names):
    with ZipFile(path) as z, gzip.open(io.BytesIO(z.read('delivered.jsonl.gz')), 'rt', encoding='utf-8') as f:
        rows = [json.loads(line) for line in f]
    curves, classes = [], []
    for size in SIZES:
        by = {r['round']: r for r in rows if r['capacity'] == size}
        if not by:
            continue
        line = dict(size=size)
        for n, block in enumerate(BLOCKS, 1):
            line[f'f1_{n:02}'] = round(mean([100 * by[r]['macro_f1'] for r in block]), 3)
            line[f'ev_{n:02}'] = round(mean([rates(by[r]['confusion'], source, benign)[1] for r in block]), 3)
        curves.append(line)
        n = len(names)
        total = [[sum(by[r]['confusion'][i][j] for r in WINDOWS['impact']) for j in range(n)] for i in range(n)]
        for i, name in enumerate(names):
            said = sum(total[k][i] for k in range(n))
            classes.append({'size': size, 'class': name, 'recall': round(100 * total[i][i] / sum(total[i]), 3),
                            'precision': round(100 * total[i][i] / said, 3) if said else 0.0,
                            'to_benign': round(100 * total[i][benign] / sum(total[i]), 3)})
    return curves, classes


def block(e6, runs, directions):
    """All runs of one (dataset, seed, condition, method)."""
    def path(r):
        d, seed, condition, method, cell = r[1:]
        return Path(e6) / r[0] / f'{d}-{seed}' / f'IDS-ATK-{d}-{seed}-{condition}-{method}-{cell}-results.zip'
    reference = load(path(next(r for r in runs if r[5] == REFERENCE_CELL)), 'manifest.json')
    attackers = set(reference['attack']['members'])
    honest = [i for i in range(30) if i not in attackers]
    way = directions[runs[0][1]]
    out = dict(runs=[], curves=[], classes=[], missing=[])
    for r in runs:
        p, key = path(r), dict(zip(KEY, r[1:]))
        if not p.exists():
            out['missing'].append(' '.join(map(str, r[1:])))
            continue
        manifest, allocation, history = load(p, 'manifest.json'), load(p, 'allocation.json'), load(p, 'history.json')
        widths = manifest['widths']
        order = sorted(set(widths))
        name_of = dict(zip(order, SIZES)) if len(order) == 3 else {order[0]: manifest['capacity']}
        sizes_of = {i: name_of[w] for i, w in enumerate(widths)}
        out['runs'].append(dict(key, **exposure(manifest, allocation, way['source_id']),
                                **clients(history, honest, sizes_of), **decisions(history)))
        curves, classes = delivered(p, way['source_id'], way['target_id'], manifest['classes'])
        out['curves'] += [dict(key, **c) for c in curves]
        out['classes'] += [dict(key, **c) for c in classes]
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--e6', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IDS-ANALYSIS')
    args = p.parse_args(argv)
    sys.path.insert(0, str(CODE / 'experiments/benign'))
    import ids_attacked as ia
    import ids_grid as g
    reg = ia.load_registration()
    groups = {}
    for folder, part in (('Grid-v1', 'main'), ('Boost-v1', 'boost')):
        for r in g.plan(reg, part):
            groups.setdefault((r['dataset'], r['seed'], r['condition'], r['method']), []).append(
                (folder, r['dataset'], r['seed'], r['condition'], r['method'], r['cell']))
    parts = args.out / 'parts'
    parts.mkdir(parents=True, exist_ok=True)
    found = dict(runs=[], curves=[], classes=[], missing=[])
    for n, (key, runs) in enumerate(groups.items(), 1):
        saved = parts / ('-'.join(map(str, key)) + '.json')
        if saved.exists():
            got = json.loads(saved.read_text(encoding='utf-8'))
        else:
            got = block(args.e6, runs, reg['attacks']['label_toward_benign']['directions'])
            # A block with files that are only late (not collapsed) is read again next time.
            if all('HSM' in m and 'sign_flip' in m for m in got['missing']):
                tmp = saved.with_suffix('.part')
                tmp.write_text(json.dumps(got), encoding='utf-8')
                tmp.replace(saved)
        for k in found:
            found[k] += got[k]
        if n % 8 == 0:
            print(f'{n} of {len(groups)} blocks', flush=True)
    with ZipFile(args.out / 'ids-deep.zip', 'w', ZIP_DEFLATED) as z:
        for k in ('runs', 'curves', 'classes'):
            path = args.out / f'ids-{k}.csv'
            fields = list(dict.fromkeys(f for row in found[k] for f in row))
            with path.open('w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=fields)
                w.writeheader()
                w.writerows(found[k])
            z.write(path, path.name)
    print(len(found['runs']), 'runs read,', len(found['missing']), 'missing (12 collapsed expected)')
    print('Send me this file:', args.out / 'ids-deep.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
