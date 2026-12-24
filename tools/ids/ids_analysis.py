"""Registered analysis of the IDS grid (IDS-HYPOTHESES-v1, IDS-ANALYSIS-v1).

  python ids_analysis.py [--e6 FOLDER] [--out FOLDER]

Step 1 reads every *-results.zip of Grid-v1 and Boost-v1 once and writes ids-values.csv: one line per run and model size
with means over rounds 65-96 (impact) and 225-256 (later). It can be stopped and continued.
Step 2 writes ids-contrasts.csv and ids-summary.txt: damage per configuration, H1, H2 and the exploratory contrasts.
Collapsed runs are never dropped silently: any contrast that needs one is marked and gets no direction here.
"""
import argparse
import csv
import gzip
import io
import json
import math
import sys
from pathlib import Path
from zipfile import ZipFile

from boost_read import CODE, IMPACT, LATER, rates

SIZES = ('small', 'medium', 'large')
SEEDS = (42, 211, 307, 509, 701)
T95 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776}
SHARED = ('HeteroFL', 'FedRolex', 'ClusterFedAvg')
SERVER = ('FedDF', 'DCFL-S4')
REFERENCE = {'small': 'FedAvg-Small', 'medium': 'FedAvg-Medium', 'large': 'FedAvg'}
EVASION = ('label_toward_benign', 'boosted_target')
ATTACKS = ('label_random', 'sign_flip', 'label_toward_benign')
VALUES = ('macro_f1', 'evasion', 'hidden', 'converted')
FIELDS = ['dataset', 'seed', 'condition', 'method', 'cell', 'size'] + [f'{v}_{w}' for w in ('impact', 'later') for v in VALUES]
UNSTABLE = 50.0


def read(path, source, benign, converted):
    with ZipFile(path) as z, gzip.open(io.BytesIO(z.read('delivered.jsonl.gz')), 'rt', encoding='utf-8') as f:
        rows = [json.loads(line) for line in f]
    out = {}
    for size in SIZES:
        mine = [r for r in rows if r['capacity'] == size]
        if not mine:
            continue
        got = {}
        for label, window in (('impact', IMPACT), ('later', LATER)):
            part = []
            for r in mine:
                if r['round'] in window:
                    c = r['confusion']
                    hidden, evasion = rates(c, source, benign)
                    part.append((100 * r['macro_f1'], evasion, hidden, 100 * c[source][converted] / sum(c[source])))
            if len(part) != len(window):
                raise ValueError(f'{Path(path).name}: {len(part)} of {len(window)} rounds')
            got.update({f'{v}_{label}': sum(x) / len(part) for v, x in zip(VALUES, zip(*part))})
        out[size] = got
    return out


def extract(e6, plan, attacks, target):
    """plan: (folder, dataset, seed, condition, method, cell). Returns rows and missing run names."""
    done, rows = set(), []
    if target.exists():
        with target.open(newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                rows.append({k: v if k in FIELDS[:1] + FIELDS[2:6] else int(v) if k == 'seed' else float(v) for k, v in r.items()})
        done = {(r['dataset'], r['seed'], r['condition'], r['method'], r['cell']) for r in rows}
    missing = []
    new = not target.exists()
    with target.open('a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for n, (folder, d, seed, condition, method, cell) in enumerate(plan, 1):
            if (d, seed, condition, method, cell) in done:
                continue
            path = Path(e6) / folder / f'{d}-{seed}' / f'IDS-ATK-{d}-{seed}-{condition}-{method}-{cell}-results.zip'
            if not path.exists():
                missing.append((d, seed, condition, method, cell))
                continue
            way = attacks['label_toward_benign']['directions'][d]
            got = read(path, way['source_id'], way['target_id'], attacks['label_targeted']['directions'][d]['target_id'])
            lines = [dict(dataset=d, seed=seed, condition=condition, method=method, cell=cell, size=s, **v) for s, v in got.items()]
            w.writerows(lines)
            f.flush()
            rows += lines
            if n % 200 == 0:
                print(f'{n} of {len(plan)} runs', flush=True)
    return rows, missing


class Table:
    def __init__(self, rows):
        self.v = {(r['dataset'], r['seed'], r['condition'], r['method'], r['cell'], r['size']): r for r in rows}

    def damage(self, d, seed, condition, method, cell, size, measure=None, window='impact'):
        """Percentage points, positive = harm. None when the attacked run collapsed or is missing."""
        measure = measure or ('evasion' if cell.rsplit('-', 1)[0] in EVASION else 'macro_f1')
        clean = self.v.get((d, seed, condition, method, 'clean', size))
        hit = self.v.get((d, seed, condition, method, cell, size))
        if clean is None or hit is None:
            return None
        diff = hit[f'{measure}_{window}'] - clean[f'{measure}_{window}']
        return -diff if measure == 'macro_f1' else diff

    def unstable(self, d, seed, condition, method, size):
        r = self.v.get((d, seed, condition, method, 'clean', size))
        return r is not None and r['hidden_impact'] >= UNSTABLE


def interval(values):
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return mean, None, None
    half = T95[n] * math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1) / n)
    return mean, mean - half, mean + half


def direction(values):
    """Registered wording rule: all five seeds agree in sign and the 95 percent interval excludes zero."""
    if len(values) != 5:
        return 'incomplete'
    _, low, high = interval(values)
    if min(values) > 0 and low > 0:
        return 'MORE'
    if max(values) < 0 and high < 0:
        return 'LESS'
    return 'no clear direction'


def arms(kind, condition, method, size):
    if kind == 'H1':
        return (condition, method), ({'HM': 'HOMO', 'HSM': 'HS'}[condition], REFERENCE[size])
    return (condition, method), (condition, 'ClusterFedAvg')


def contrast(t, kind, d, condition, method, cell, sizes=SIZES, measure=None, window='impact'):
    seeds, lost, shaky = {}, [], []
    for s in SEEDS:
        parts = []
        for size in sizes:
            a, b = arms(kind, condition, method, size)
            x, y = (t.damage(d, s, *arm, cell, size, measure, window) for arm in (a, b))
            parts.append(None if x is None or y is None else x - y)
            if (t.unstable(d, s, *a, size) or t.unstable(d, s, *b, size)) and s not in shaky:
                shaky.append(s)
        if None in parts:
            lost.append(s)
        else:
            seeds[s] = sum(parts) / len(parts)
    values = list(seeds.values())
    out = dict(kind=kind, dataset=d, condition=condition, method=method, cell=cell, window=window,
               size='mean' if len(sizes) == 3 else sizes[0], measure=measure or 'main',
               **{f'seed_{s}': seeds.get(s) for s in SEEDS}, lost=' '.join(map(str, lost)), unstable=' '.join(map(str, shaky)))
    mean, low, high = interval(values) if values else (None, None, None)
    out.update(mean=mean, low=low, high=high, direction=direction(values) if not lost else 'collapsed runs: see text')
    kept = [v for s, v in seeds.items() if s not in shaky]
    out['mean_without_unstable'] = sum(kept) / len(kept) if shaky and kept else None
    return out


def contrasts(t):
    out = []
    for d in ('5g-nidd', 'ton-iot'):
        for condition in ('HM', 'HSM'):
            for kind, methods in (('H1', SHARED), ('H2', SERVER), ('EXPLORATORY', SHARED[:2])):
                for method in methods:
                    cells = [f'{a}-{p}' for a in ATTACKS for p in (30, 20, 10)] + ['label_targeted-30', 'gaussian-30', 'boosted_target-30']
                    for cell in cells:
                        for sizes in (SIZES, *((s,) for s in SIZES)):
                            for window in ('impact', 'later'):
                                out.append(contrast(t, kind, d, condition, method, cell, sizes, window=window))
                                if cell.rsplit('-', 1)[0] in EVASION:
                                    out.append(contrast(t, kind, d, condition, method, cell, sizes, 'macro_f1', window))
    return out


def number(x, width=8):
    return f"{'-':>{width}}" if x is None else f'{x:{width}.2f}'


def summary(t, rows, missing):
    out = ['IDS GRID, REGISTERED ANALYSIS. Percentage points, mean over rounds 65-96, five seeds.',
           'Random flip and sign flip: macro-F1 drop. Toward-Benign and boosted: rise in evasion.', '',
           f'{len(missing)} runs without results (collapsed or not copied):'] + ['  ' + ' '.join(map(str, m)) for m in missing]
    conditions = [('HOMO', None), ('HS', None)] + [(c, m) for c in ('HM', 'HSM') for m in SHARED + SERVER]
    cells = [f'{a}-30' for a in ATTACKS] + ['label_targeted-30', 'gaussian-30', 'boosted_target-30']
    for d in ('5g-nidd', 'ton-iot'):
        out += ['', f'=== DAMAGE AT 30 PERCENT, {d}: small / medium / large, mean of the seeds that finished ===',
                f"{'':22}" + ''.join(f'{c:>25}' for c in cells)]
        for condition, method in conditions:
            line = f"{condition + ' ' + (method or 'FedAvg'):22}"
            for cell in cells:
                got = []
                for size in SIZES:
                    x = [t.damage(d, s, condition, method or REFERENCE[size], cell, size) for s in SEEDS]
                    x = [v for v in x if v is not None]
                    got.append(f'{sum(x) / len(x):.1f}' + ('' if len(x) == 5 else f'({len(x)})') if x else '-')
                line += f"{' / '.join(got):>25}"
            out.append(line)
    titles = {'H1': 'H1: damage minus damage of FedAvg of the same size (positive = more damage with mixed sizes)',
              'H2': 'H2: damage minus damage of ClusterFedAvg (negative = server training reduces the damage)',
              'EXPLORATORY': 'EXPLORATORY: sharing between sizes, damage minus damage of ClusterFedAvg'}
    for kind in ('H1', 'H2', 'EXPLORATORY'):
        for condition in ('HM', 'HSM'):
            picked = [r for r in rows if r['kind'] == kind and r['condition'] == condition and r['window'] == 'impact'
                      and r['measure'] == 'main' and r['cell'] in [f'{a}-30' for a in ATTACKS]]
            out += ['', f"=== {titles[kind]}. {condition}{' (main comparison)' if condition == 'HM' and kind != 'EXPLORATORY' else ''} ===",
                    f"{'':52}" + ''.join(f'{s:>8}' for s in SEEDS) + f"{'mean':>9}{'95% interval':>19}  direction"]
            for r in picked:
                if r['size'] == 'mean':
                    name = f"{r['dataset']} {r['cell'][:-3]} {r['method']}"
                    out.append(f'{name:52}' + ''.join(number(r[f'seed_{s}']) for s in SEEDS) + number(r['mean'], 9) +
                               (f"   [{r['low']:6.2f},{r['high']:6.2f}]" if r['low'] is not None else ' ' * 19) + f"  {r['direction']}" +
                               (f"; without unstable seed {r['unstable']}: {r['mean_without_unstable']:.2f}" if r['mean_without_unstable'] is not None else ''))
                else:
                    out.append(f"      {r['size']:46}" + ''.join(number(r[f'seed_{s}']) for s in SEEDS) + number(r['mean'], 9))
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
    plan = [(folder, r['dataset'], r['seed'], r['condition'], r['method'], r['cell'])
            for folder, part in (('Grid-v1', 'main'), ('Boost-v1', 'boost')) for r in g.plan(reg, part)]
    args.out.mkdir(parents=True, exist_ok=True)
    rows, missing = extract(args.e6, plan, reg['attacks'], args.out / 'ids-values.csv')
    t = Table(rows)
    found = contrasts(t)
    with (args.out / 'ids-contrasts.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(found[0]))
        w.writeheader()
        w.writerows(found)
    page = summary(t, found, missing)
    (args.out / 'ids-summary.txt').write_text(page, encoding='utf-8')
    print(page)
    print('Files in', args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
