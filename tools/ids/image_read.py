"""Read every finished image run once and pack what the analysis needs. Reads result files only, trains nothing.

  python image_read.py [--grid FOLDER] [--out FOLDER]

Can be stopped and continued, also while the grid is still running: a block (one dataset, seed, condition and method) is
stored in OUT/parts-images once all its runs are there. Files, packed into img-results.zip:
  img-rounds.csv     one line per run and model size, for every round: macro-F1 (f1), share of the source class called the
                     target class (st), recall of the source class (sr), all in percent, and the length of the model that
                     clients received in that round (norm). Collapsed runs until they stopped
  img-classes.csv    recall and precision of every class, rounds 65-96 and 161-192
  img-runs.csv       attackers, poisoned rows, update sizes, DC-FL decisions, where a collapsed run stopped
  img-rows.csv       training rows per dataset, seed, data split, client and class; size and attacker level of the client
  img-positions.csv  clean FedRolex models at all 64 positions
The accuracy of single clients was not saved for images, so the IDS client analysis (F3) has no image counterpart.
Collapsed runs carry their own record (collapse.json); a run without a file has simply not finished yet.
"""
import argparse
import csv
import gzip
import io
import json
import re
import statistics as st
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from boost_read import CODE
from ids_deep import decisions

sys.path.insert(0, str(CODE / 'experiments/benign'))
import image_grid as g  # noqa: E402

KEY = ['dataset', 'seed', 'condition', 'method', 'cell']
SIZES = {4: 'small', 8: 'medium', 16: 'large'}
SPLIT = {'HOMO': 'IID', 'HM': 'IID', 'HS': 'non-IID', 'HSM': 'non-IID'}
WINDOWS = {'impact': range(65, 97), 'later': range(161, 193)}
ROUNDS = range(193)
SHARES = (10, 20, 30)
SERIES = ('f1', 'st', 'sr', 'norm')
CLASSES = {'cifar10': ['airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck'],
           'fashion-mnist': ['T-shirt/top', 'Trouser', 'Pullover', 'Dress', 'Coat', 'Sandal', 'Shirt', 'Sneaker', 'Bag', 'Ankle boot']}


def find(folder, name):
    """All copies of a run. Two PCs may have finished the same run; the second copy has part of its checksum in the name."""
    exact = re.compile(re.escape(name) + r'-results(?:-[0-9a-f]{12})?\.zip')
    return sorted((p for p in Path(folder).glob(name + '-results*.zip') if exact.fullmatch(p.name)), key=lambda p: (len(p.name), p.name))


def f1(cm):
    n = range(len(cm))
    return st.fmean(2 * cm[i][i] / max(sum(cm[i]) + sum(cm[k][i] for k in n), 1) for i in n)


def curves(history, event):
    """One line per model size: [size, last round, f1 for rounds 0-192, st, sr, norm]. Rounds that never ran stay empty."""
    s, t, out = event['source'], event['target'], []
    for w in sorted(map(int, history[0]['models'])):
        got = {k: [None] * len(ROUNDS) for k in SERIES}
        for h in history:
            m, r = h['models'][str(w)]['primary'], h['round']
            cm = m['confusion']
            if abs(f1(cm) - m['macro_f1']) > 1e-9:
                raise ValueError('Macro-F1 does not follow from the confusion matrix')
            total = sum(cm[s])
            got['f1'][r], got['st'][r], got['sr'][r] = (round(100 * v, 3) for v in (m['macro_f1'], cm[s][t] / total, cm[s][s] / total))
            base = [c['base_l2'] for c in h['clients'] if c['width'] == w]
            if base:
                got['norm'][r] = float(f'{max(base):.5g}')
        out.append([SIZES[w], history[-1]['round'], *(v for k in SERIES for v in got[k])])
    return out


def class_lines(history, names):
    out = []
    by = {h['round']: h['models'] for h in history}
    for label, window in WINDOWS.items():
        if not all(r in by for r in window):
            continue
        for w in sorted(map(int, history[0]['models'])):
            n = range(len(names))
            total = [[sum(by[r][str(w)]['primary']['confusion'][i][j] for r in window) for j in n] for i in n]
            for i, name in enumerate(names):
                said = sum(total[k][i] for k in n)
                out.append([SIZES[w], label, name, round(100 * total[i][i] / sum(total[i]), 3),
                            round(100 * total[i][i] / said, 3) if said else 0.])
    return out


def updates(history, attackers):
    """Mean length of what clients sent in rounds 65-96, honest clients and attackers, per size."""
    out, by = {}, {h['round']: h['clients'] for h in history}
    rows = [c for r in WINDOWS['impact'] for c in by.get(r, [])]
    for w, size in SIZES.items():
        for who, test in (('honest', False), ('attackers', True)):
            x = [c.get('submitted_l2', c['update_l2']) for c in rows if c['width'] == w and (c['client'] in attackers) == test]
            out[f'sent_{who}_{size}'] = float(f'{st.fmean(x):.5g}') if x else None
    return out


def read(path, r, event):
    """Everything of one run."""
    with ZipFile(path) as z:
        names = set(z.namelist())
        load = lambda n: json.loads(z.read(n))
        env, mark = load('run.json'), load('run/allocation.json')
        history = json.loads(gzip.decompress(z.read('history.json.gz')))
        attack = load('run/attack.json') if 'run/attack.json' in names else None
        collapse = load('collapse.json') if 'collapse.json' in names else None
        sessions = [json.loads(line) for line in z.read('sessions.jsonl').decode().splitlines() if line]
        positions = list(csv.DictReader(io.StringIO(z.read('positions.csv').decode()))) if 'positions.csv' in names else []
    want = dict(dataset=r['dataset'], seed=r['seed'], mode=r['condition'], cell=r['cell'], width=g.WIDTH.get(r['method'], 0),
                method='FedAvg' if r['method'] in g.WIDTH else r['method'], reserved_test_accessed=False)
    if any(env[k] != v for k, v in want.items()) or (attack is None) != (r['cell'] == 'clean'):
        raise ValueError(f'{Path(path).name}: the content is another run')
    rounds = [h['round'] for h in history]
    if rounds != list(range(len(history))) or (collapse is None and len(history) != len(ROUNDS)):
        raise ValueError(f'{Path(path).name}: rounds are missing')
    classes = CLASSES[r['dataset']]
    if [classes[event['source']], classes[event['target']]] != [event['source_name'], event['target_name']]:
        raise ValueError('Class names do not match the registration')
    members = attack['members'] if attack else []
    touched = attack.get('affected_positions', {}) if attack else {}
    run = dict(attackers=len(members), poisoned_rows_pct=round(100 * sum(v['count'] for v in touched.values()) / len(mark['owner']), 3),
               collapse_round=collapse['round'] if collapse else None, collapse_reason=collapse['reason'] if collapse else None,
               last_round=rounds[-1], commits=' '.join(sorted({s['commit'][:7] for s in sessions})), pcs=' '.join(sorted({s['pc'] for s in sessions})),
               **updates(history, set(members)), **(decisions(history, WINDOWS) if r['method'] == 'DCFL-S4' else {}))
    return dict(rounds=curves(history, event), classes=class_lines(history, classes), run=run, members=members,
                positions=[[p['round'], p['phase'], SIZES[int(p['width'])], round(100 * float(p['macro_f1']), 3), p['used']] for p in positions],
                held=dict(counts=mark['counts'], owner=mark['allocation'], strata=mark['matching_strata'], classes=classes))


def block(folder, runs, event):
    """All runs of one (dataset, seed, condition, method). They must share clients and data."""
    out = dict(rounds=[], classes=[], runs=[], positions=[], missing=[], different=[], held=None, members={})
    for r in runs:
        paths = find(Path(folder) / f"{r['dataset']}-{r['seed']}", g.name_of(r))
        if not paths:
            out['missing'].append(g.name_of(r))
            continue
        tables = set()
        for p in paths:
            with ZipFile(p) as z:
                tables.add(z.read('rounds.csv'))
        if len(tables) > 1:
            out['different'].append(g.name_of(r))
        got, key = read(paths[0], r, event), [r[k] for k in KEY]
        if out['held'] is None:
            out['held'] = got['held']
        elif out['held'] != got['held']:
            raise ValueError(f'{g.name_of(r)}: other data than the runs before it')
        out['rounds'] += [key + line for line in got['rounds']]
        out['classes'] += [key + line for line in got['classes']]
        out['positions'] += [key[:4] + line for line in got['positions']]
        out['runs'].append(dict(zip(KEY, key), **got['run']))
        if r['cell'].startswith('label_random') and r['cell'].count('-') == 1:
            out['members'][r['cell'].split('-')[1]] = got['members']
    return out


def holders(blocks):
    """Lines of img-rows.csv. All runs of one dataset, seed and split must agree on who owns and who attacks what."""
    found = {}
    for (d, seed, condition, _), b in blocks:
        if b['held'] is None or len(b['members']) < 3:
            continue
        same = b['held'], [next((p for p in SHARES if i in b['members'][str(p)]), None) for i in range(30)]
        if found.setdefault((d, seed, SPLIT[condition]), same) != same:
            raise ValueError(f'{d} {seed} {condition}: other rows or attackers than the runs before it')
    return [[d, seed, split, i, list(SIZES.values())[h['strata'][i]], level[i], name, h['counts'][i][k]]
            for (d, seed, split), (h, level) in found.items() for i in range(30) for k, name in enumerate(h['classes'])]


def table(path, head, lines):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(lines)
    return path


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--grid', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-Images/Grid-v1')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IMAGE-ANALYSIS')
    args = p.parse_args(argv)
    if not args.grid.is_dir():
        raise SystemExit(f'Folder not found: {args.grid}. Give the results folder with --grid')
    reg, groups = g.load_registration(), {}
    for r in g.plan(reg):
        groups.setdefault(tuple(r[k] for k in KEY[:4]), []).append({k: r[k] for k in KEY})
    parts = args.out / 'parts-images'
    parts.mkdir(parents=True, exist_ok=True)
    blocks = []
    for n, (key, runs) in enumerate(groups.items(), 1):
        saved = parts / ('-'.join(map(str, key)) + '.json')
        if saved.exists():
            got = json.loads(saved.read_text(encoding='utf-8'))
        else:
            got = json.loads(json.dumps(block(args.grid, runs, reg['events'][key[0]])))
            if not got['missing']:
                tmp = saved.with_suffix('.part')
                tmp.write_text(json.dumps(got), encoding='utf-8')
                tmp.replace(saved)
        blocks.append((key, got))
        if n % 8 == 0:
            print(f'{n} of {len(groups)} blocks', flush=True)
    every = lambda k: [line for _, b in blocks for line in b[k]]
    runs = every('runs')
    fields = list(dict.fromkeys([*KEY, *(f for row in runs for f in row)]))
    made = [table(args.out / 'img-rounds.csv', [*KEY, 'size', 'last_round', *(f'{s}_{r:03}' for s in SERIES for r in ROUNDS)], every('rounds')),
            table(args.out / 'img-classes.csv', [*KEY, 'size', 'window', 'class', 'recall', 'precision'], every('classes')),
            table(args.out / 'img-runs.csv', fields, [[row.get(f) for f in fields] for row in runs]),
            table(args.out / 'img-rows.csv', ['dataset', 'seed', 'split', 'client', 'size', 'attacks_from', 'class', 'rows'], holders(blocks)),
            table(args.out / 'img-positions.csv', [*KEY[:4], 'round', 'phase', 'size', 'macro_f1', 'used'], every('positions'))]
    with ZipFile(args.out / 'img-results.zip', 'w', ZIP_DEFLATED) as z:
        for path in made:
            z.write(path, path.name)
    missing, stopped = every('missing'), [r for r in runs if r['collapse_round'] is not None]
    print(f'{len(runs)} runs read, {len(missing)} not finished yet, {len(stopped)} collapsed')
    for name in every('different'):
        print('TWO COPIES DIFFER, please tell me:', name)
    print('Send me this file:', args.out / 'img-results.zip')
    return 0


if __name__ == '__main__':
    sys.exit(main())
