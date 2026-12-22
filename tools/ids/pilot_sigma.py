"""Read-only: apply the frozen A3 multiplier rule (docs/methodology/A3_SIGMA_PILOT.md) to IDS pilot archives.

Usage:  python -B -E -s pilot_sigma.py FOLDER_OR_ARCHIVE [...]

D = clean minus attacked mean macro-F1 (pp), rounds 65-96, averaged over seeds 17 and 29.
R = attacked / clean mean macro-F1. N = absolute difference between the two clean seeds (pp).
Eligible on a dataset: D >= max(2.0, 2 x N) and R >= 0.5. The smallest multiplier eligible on both
datasets is chosen; if there is none, nothing is chosen and the owner decides.
Gaussian archives made with the superseded pooled sigma (no per-width manifest) are refused.
Other HOMO attacks found on the pilot seeds are listed with their D per seed, descriptively.
"""
import csv
import io
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

DATASETS, SEEDS, FIRST, LAST = ('5g-nidd', 'ton-iot'), (17, 29), 65, 96
NAME = re.compile(r'IDS-ATK-(5g-nidd|ton-iot)-(17|29)-HOMO-FedAvg-(.+?)(?:-[0-9A-Fa-f]{64})?\.zip')


def read(path):
    with ZipFile(path) as z:
        rows = list(csv.DictReader(io.StringIO(z.read('rounds.csv').decode())))
        manifest = json.loads(z.read('manifest.json'))
    values = [float(r['macro_f1']) for r in rows if FIRST <= int(r['round']) <= LAST]
    if len(values) != LAST - FIRST + 1:
        raise ValueError(f'{path}: rounds {FIRST}-{LAST} incomplete')
    return 100 * sum(values) / len(values), manifest


def sent_over_honest(path):
    """Median over attacked rounds and clients of (submitted update norm / honest update norm); also the count."""
    ratios, rounds = [], 0
    with ZipFile(path) as z:
        for n in z.namelist():
            if re.fullmatch(r'attack-r\d+\.json', n):
                a = json.loads(z.read(n))
                rounds += bool(a['submissions'])
                ratios += [c['sent_l2'] / c['honest_l2'] for c in a['submissions'] if c['honest_l2']]
    ratios.sort()
    return (ratios[len(ratios) // 2] if ratios else None), rounds


def collect(paths):
    found = {}
    for p in map(Path, paths):
        for f in sorted(p.glob('IDS-ATK-*.zip')) if p.is_dir() else [p]:
            m = NAME.fullmatch(f.name)
            if not m or m[3].endswith('-results'):
                continue
            value, manifest = read(f)
            if m[3].startswith('gaussian') and (manifest.get('attack') or {}).get('kind') != 'gaussian_per_width':
                raise ValueError(f'{f}: made with the superseded pooled sigma')
            key = m[1], int(m[2]), m[3]
            if key in found and abs(found[key] - value) > 1e-9:
                raise ValueError(f'{f}: differs from another PC\'s run of the same case')
            found[key] = value
    return found


def decide(found, multipliers):
    table, eligible = [], {m: [] for m in multipliers}
    for d in DATASETS:
        clean = [found.get((d, s, 'clean')) for s in SEEDS]
        for m in multipliers:
            hit = [found.get((d, s, f'gaussian-30-m{m}')) for s in SEEDS]
            if None in clean + hit:
                table.append(dict(dataset=d, multiplier=m, status='INCOMPLETE'))
                eligible[m].append(None)
                continue
            c, a = sum(clean) / 2, sum(hit) / 2
            damage, noise, ratio = c - a, abs(clean[0] - clean[1]), a / c
            ok = damage >= max(2.0, 2 * noise) and ratio >= 0.5
            table.append(dict(dataset=d, multiplier=m, clean=round(c, 3), attacked=round(a, 3), D_pp=round(damage, 3),
                              N_pp=round(noise, 3), R=round(ratio, 3), eligible=ok))
            eligible[m].append(ok)
    if any(None in v for v in eligible.values()):
        return table, 'INCOMPLETE'
    chosen = [m for m in multipliers if all(eligible[m])]
    return table, f'CHOOSE {min(chosen, key=float)}' if chosen else 'NONE ELIGIBLE: owner decides'


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    found = collect(sys.argv[1:])
    table, verdict = decide(found, ('0.25', '0.5', '1.0', '4', '8', '16', '32', '64'))
    for row in table:
        print(json.dumps(row))
    print('RULE:', verdict)
    print('Per run, clean minus attacked macro-F1 (pp), rounds 65-96:')
    for (d, s, cell), value in sorted(found.items()):
        clean = found.get((d, s, 'clean'))
        if cell != 'clean':
            print(f'  {d} {s} {cell}: ' + ('no clean run' if clean is None else f'{clean - value:.3f}'))
    print('Was the noise really sent? Submitted / honest update norm (median), attacked rounds:')
    for p in map(Path, sys.argv[1:]):
        for f in sorted(p.glob('IDS-ATK-*gaussian*.zip')) if p.is_dir() else []:
            if NAME.fullmatch(f.name) and '-results' not in f.name:
                ratio, rounds = sent_over_honest(f)
                print(f'  {f.stem[8:]}: {ratio:.1f} x in {rounds} rounds')
