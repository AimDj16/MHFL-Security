"""What ids-deep.zip leaves out: every honest client, every round, and who owns which rows. Reads files, trains nothing.

  python ids_clients.py [--e6 FOLDER] [--out FOLDER]

Can be stopped and continued: each block of 13 runs is stored in OUT/parts-clients. At the end it writes
  ids-rows.csv     one line per dataset, seed, data split, client and class: training rows, client size, attacker or not
  ids-clients.csv  one line per run and honest client: accuracy of the received model on its own data, four windows
  ids-rounds.csv   one line per run and model size: macro-F1 and evasion in every round; collapsed runs until they stopped
and packs the three into ids-clients.zip.
Honest clients are the same 21 as in ids_deep.py. The size in ids-rows.csv is the client's size when sizes are mixed.
Collapsed HeteroFL and FedRolex runs saved a score for the Large model only; Small and Medium need a lab PC.
"""
import argparse
import csv
import gzip
import io
import json
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from boost_read import CODE, rates
from ids_deep import KEY, SIZES, client_rows, load, mean

WINDOWS = {'33_64': range(33, 65), '65_96': range(65, 97), '89_96': range(89, 97), '225_256': range(225, 257)}
ROUNDS = range(257)
SHARES = (10, 20, 30)
SPLIT = {'HOMO': 'IID', 'HM': 'IID', 'HS': 'non-IID', 'HSM': 'non-IID'}
NAME = re.compile(r'IDS-ATK-(5g-nidd|ton-iot)-(\d+)-(HOMO|HSM|HM|HS)-(.+)-'
                  r'((?:label_random|label_targeted|label_toward_benign|sign_flip|gaussian|boosted_target)-\d+)')
FIELDS = dict(rows=['dataset', 'seed', 'split', 'client', 'size', 'attacks_from', 'class', 'rows'],
              clients=[*KEY, 'client', 'size', *(f'accuracy_{w}' for w in WINDOWS)],
              rounds=[*KEY, 'size', 'last_round', *(f'f1_{r:03}' for r in ROUNDS), *(f'ev_{r:03}' for r in ROUNDS)])


def curve(rows, source, benign):
    """Per size: [size, last round, macro-F1 of rounds 0-256, evasion of rounds 0-256]. Rounds that never ran stay empty."""
    out = []
    for size in SIZES:
        by = {r['round']: r for r in rows if r['capacity'] == size}
        if by:
            out.append([size, max(by), *(round(100 * by[r]['macro_f1'], 3) if r in by else None for r in ROUNDS),
                        *(round(rates(by[r]['confusion'], source, benign)[1], 3) if r in by else None for r in ROUNDS)])
    return out


def delivered(path):
    with ZipFile(path) as z, gzip.open(io.BytesIO(z.read('delivered.jsonl.gz')), 'rt', encoding='utf-8') as f:
        return [json.loads(line) for line in f]


def stopped(path):
    """Scores kept in the checkpoints of a run that never finished, in the format of delivered.jsonl."""
    out = []
    with ZipFile(path) as z:
        for name in z.namelist():
            if re.search(r'round-\d+\.npz$', name):
                with np.load(io.BytesIO(z.read(name)), allow_pickle=False) as a:
                    record = json.loads(str(a['record']))
                out += [dict(round=record['round'], capacity=size, macro_f1=m['macro_f1'], confusion=m['confusion'])
                        for size, m in (record.get('tiers') or {'large': record}).items()]
    return out


def served(history, honest):
    """{client: accuracy in percent of the model it receives, on its own rows, one value per window}"""
    by = {r: {c['id']: c['before'] for c in rows} for r, rows in client_rows(history)}
    return {i: [round(100 * mean([by[r][i] for r in window]), 3) for window in WINDOWS.values()] for i in honest}


def block(e6, runs, directions):
    """All runs of one (dataset, seed, condition, method)."""
    d, seed, condition, method = runs[0][1:5]
    way = directions[d]
    where = {r[5]: Path(e6) / r[0] / f'{d}-{seed}' / f'IDS-ATK-{d}-{seed}-{condition}-{method}-{r[5]}-results.zip' for r in runs}
    members = {p: load(where[f'label_random-{p}'], 'manifest.json')['attack']['members'] for p in SHARES}
    clean = load(where['clean'], 'manifest.json')
    widths = sorted(set(clean['widths']))
    name_of = dict(zip(widths, SIZES)) if len(widths) == 3 else {widths[0]: clean['capacity']}
    sizes = [name_of[w] for w in clean['widths']]
    honest = [i for i in range(30) if i not in members[30]]
    out = dict(clients=[], rounds=[], missing=[],
               held=dict(counts=load(where['clean'], 'allocation.json')['counts'], classes=clean['classes'],
                         owner=clean.get('allocation'), sizes=sizes if len(widths) == 3 else None,
                         attacks_from=[next((p for p in SHARES if i in members[p]), None) for i in range(30)]))
    for cell, path in where.items():
        key = [d, seed, condition, method, cell]
        if not path.exists():
            out['missing'].append(' '.join(map(str, key)))
            continue
        if load(path, 'manifest.json').get('allocation') != clean.get('allocation'):
            raise ValueError(f'{path.name}: other data than its clean run')
        out['clients'] += [[*key, i, sizes[i], *values] for i, values in served(load(path, 'history.json'), honest).items()]
        out['rounds'] += [[*key, *line] for line in curve(delivered(path), way['source_id'], way['target_id'])]
    return out


def holders(held):
    """Lines of ids-rows.csv. held: [((dataset, seed, condition, method), what that block recorded)].

    All runs of one dataset, seed and split must agree on who owns which rows and who attacks, otherwise HS and HSM
    (or HOMO and HM) are not the same clients and must not be compared.
    """
    found, sizes = {}, {}
    for (d, seed, condition, method), h in held:
        same = [h[k] for k in ('counts', 'classes', 'owner', 'attacks_from')]
        if found.setdefault((d, seed, SPLIT[condition]), same) != same:
            raise ValueError(f'{d} {seed} {condition} {method}: other rows or attackers than the runs before it')
        if h['sizes'] and sizes.setdefault((d, seed), h['sizes']) != h['sizes']:
            raise ValueError(f'{d} {seed} {condition} {method}: other client sizes than the runs before it')
    return [[d, seed, split, i, sizes[d, seed][i], attacks_from[i], name, counts[i][k]]
            for (d, seed, split), (counts, classes, _, attacks_from) in found.items()
            for i in range(30) for k, name in enumerate(classes)]


def plan():
    sys.path.insert(0, str(CODE / 'experiments/benign'))
    import ids_attacked as ia
    import ids_grid as g
    reg = ia.load_registration()
    groups = {}
    for folder, part in (('Grid-v1', 'main'), ('Boost-v1', 'boost')):
        for r in g.plan(reg, part):
            key = r['dataset'], r['seed'], r['condition'], r['method']
            groups.setdefault(key, []).append((folder, *key, r['cell']))
    return groups, reg['attacks']['label_toward_benign']['directions']


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--e6', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IDS-ANALYSIS')
    args = p.parse_args(argv)
    if not (args.e6 / 'Grid-v1').is_dir():
        raise SystemExit(f'No Grid-v1 folder in {args.e6}. Give the results folder with --e6')
    groups, directions = plan()
    parts = args.out / 'parts-clients'
    parts.mkdir(parents=True, exist_ok=True)
    files = {k: (args.out / f'ids-{k}.csv').open('w', newline='', encoding='utf-8') for k in FIELDS}
    try:
        write = {k: csv.writer(f) for k, f in files.items()}
        for k, w in write.items():
            w.writerow(FIELDS[k])
        held, missing, runs = [], [], set()
        for n, (key, planned) in enumerate(groups.items(), 1):
            saved = parts / ('-'.join(map(str, key)) + '.json')
            if saved.exists():
                got = json.loads(saved.read_text(encoding='utf-8'))
            else:
                got = block(args.e6, planned, directions)
                # A block with files that are only late (not collapsed) is read again next time.
                if all('HSM' in m and 'sign_flip' in m for m in got['missing']):
                    tmp = saved.with_suffix('.part')
                    tmp.write_text(json.dumps(got), encoding='utf-8')
                    tmp.replace(saved)
            held.append((key, got['held']))
            missing += got['missing']
            write['clients'].writerows(got['clients'])
            write['rounds'].writerows(got['rounds'])
            runs |= {tuple(line[:5]) for line in got['clients']}
            if n % 8 == 0:
                print(f'{n} of {len(groups)} blocks', flush=True)
        collapsed = []
        for path in sorted((args.e6 / 'Collapsed-v1').glob('*.zip')):
            if not (known := NAME.match(path.name)):
                print('NAME NOT RECOGNISED, left out:', path.name)
                continue
            d, seed, condition, method, cell = known.groups()
            collapsed.append(f'{d} {seed} {condition} {method} {cell}')
            way = directions[d]
            write['rounds'].writerows([d, int(seed), condition, method, cell, *line]
                                      for line in curve(stopped(path), way['source_id'], way['target_id']))
        write['rows'].writerows(holders(held))
    finally:
        for f in files.values():
            f.close()
    with ZipFile(args.out / 'ids-clients.zip', 'w', ZIP_DEFLATED) as z:
        for f in files.values():
            z.write(f.name, Path(f.name).name)
    print(len(runs), 'finished runs and', len(collapsed), 'collapsed runs read')
    for label, names in (('MISSING, and not among the collapsed runs:', set(missing) - set(collapsed)),
                         ('COLLAPSED, but a finished file exists too:', set(collapsed) - set(missing))):
        for name in sorted(names):
            print(label, name)
    print('Send me this file:', args.out / 'ids-clients.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
