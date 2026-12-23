"""Clean IDS grid runs only: how well does each model size do without any attack, seed by seed?

  python ids_clean_check.py [--grid FOLDER] [--csv FILE]

Opens only files named ...-clean-results.zip in the OneDrive folder Grid-v1. Attacked runs are never opened.
Means over rounds 65 to 96. For each dataset, configuration and model size it prints, per seed, macro-F1 (percent) and
the share of the source class (UDPFlood or ddos) that is called Benign (percent). A star marks a share of 50 or more:
the clean model misses most of the class that the targeted attack tries to hide. The star is a pointer, not a rule.
"""
import argparse
import csv
import gzip
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

from boost_read import CODE, IMPACT, rates

SIZES = ('small', 'medium', 'large')


def read(path, source, benign):
    if not Path(path).name.endswith('-clean-results.zip'):
        raise ValueError('Only clean runs may be opened')
    with ZipFile(path) as z, gzip.open(io.BytesIO(z.read('delivered.jsonl.gz')), 'rt', encoding='utf-8') as f:
        rows = [r for r in map(json.loads, f) if r['round'] in IMPACT]
    out = {}
    for c in SIZES:
        part = [(100 * r['macro_f1'], *rates(r['confusion'], source, benign)) for r in rows if r['capacity'] == c]
        if part:
            if len(part) != len(IMPACT):
                raise ValueError(f'{Path(path).name}: {len(part)} rounds')
            out[c] = [sum(v) / len(part) for v in zip(*part)]
    return out


def collect(grid, plan, directions):
    rows, missing = [], []
    for d, seed, condition, method in plan:
        name = f'IDS-ATK-{d}-{seed}-{condition}-{method}-clean-results.zip'
        path = Path(grid) / f'{d}-{seed}' / name
        if not path.exists():
            missing.append(name)
            continue
        for c, (f1, hidden, evasion) in read(path, directions[d]['source_id'], directions[d]['target_id']).items():
            rows.append(dict(dataset=d, seed=seed, condition=condition, method=method, size=c,
                             macro_f1=f1, hidden=hidden, evasion=evasion))
    return rows, missing


def text(rows, missing, seeds):
    out, order = [], []
    for r in rows:
        key = (r['dataset'], r['condition'], r['method'], r['size'])
        if key not in order:
            order.append(key)
    rank = lambda k: (k[0], ('HOMO', 'HS', 'HM', 'HSM').index(k[1]), k[2], SIZES.index(k[3]))
    value = {(r['dataset'], r['condition'], r['method'], r['size'], r['seed']): r for r in rows}
    last = None
    for key in sorted(order, key=rank):
        if key[0] != last:
            last = key[0]
            out += ['', f"{last:36}{'macro-F1 %':^40}   {'source class called Benign %':^40}",
                    f"{'seed':36}" + ''.join(f'{s:8}' for s in seeds) + '   ' + ''.join(f'{s:8}' for s in seeds)]
        got = [value.get((*key, s)) for s in seeds]
        out.append(f"{' '.join(key[1:]):36}" + ''.join(f"{r['macro_f1']:8.1f}" if r else f"{'-':>8}" for r in got) + '   ' +
                   ''.join(f"{r['hidden']:7.1f}{'*' if r['hidden'] >= 50 else ' '}" if r else f"{'-':>7} " for r in got))
    stars = [r for r in rows if r['hidden'] >= 50]
    out += ['', f'{len(rows)} model sizes read, {len(stars)} with a star, {len(missing)} clean runs not found']
    return '\n'.join(out + ['  ' + m for m in missing[:10]])


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--grid', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS/Grid-v1')
    p.add_argument('--csv', type=Path)
    args = p.parse_args(argv)
    sys.path.insert(0, str(CODE / 'experiments/benign'))
    import ids_attacked as ia
    import ids_grid as g
    reg = ia.load_registration()
    plan = [(r['dataset'], r['seed'], r['condition'], r['method']) for r in g.plan(reg) if r['cell'] == 'clean']
    rows, missing = collect(args.grid, plan, reg['attacks']['label_toward_benign']['directions'])
    print(text(rows, missing, reg['confirmatory_seeds']))
    if args.csv and rows:
        with args.csv.open('w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    return 0


if __name__ == '__main__':
    sys.exit(main())
