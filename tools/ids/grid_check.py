"""Read-only: do the clean grid runs of seeds 42 and 211 reproduce the archived clean predictions?

Usage:  python -B -E -s grid_check.py GRID_FOLDER E60HI.zip E60K.zip

Uses only the small *-results.zip files in OneDrive. For every round and delivered capacity it compares the
development confusion matrix with evidence/<key>/rounds.jsonl of the archive. Equal matrices mean equal macro-F1,
accuracy and class scores; weights are not compared here. Also prints the median minutes per method.
"""
import collections
import gzip
import json
import statistics
import sys
from pathlib import Path
from zipfile import ZipFile


def archived(archives, key):
    name = f'evidence/{key}/rounds.jsonl'
    for z in archives:
        if name in z.namelist():
            return {r['round']: r['metrics'] for r in map(json.loads, z.read(name).decode().splitlines())}
    return None


def check(path, archives):
    with ZipFile(path) as z:
        run = json.loads(z.read('run.json'))
        rows = [json.loads(x) for x in gzip.decompress(z.read('delivered.jsonl.gz')).decode().splitlines()]
    old = archived(archives, run['key'])
    same = 0
    if old is not None:
        for r in rows:
            metrics = old.get(r['round'], {})
            ref = metrics.get(r['capacity'], metrics.get('shared'))
            same += ref is not None and ref['confusion'] == r['confusion']
    verdict = 'NOT IN ARCHIVE' if old is None else 'IDENTICAL' if same == len(rows) else 'DIFFERENT'
    return dict(verdict=verdict, host=run['env']['host'], key=run['key'], same=same, rows=len(rows))


def minutes(folder):
    found = collections.defaultdict(list)
    for p in (Path(folder) / 'status').glob('PC??.json'):
        for name, value in json.loads(p.read_text())['minutes'].items():
            parts = name.split('-')
            d = '-'.join(parts[2:4])
            rest = name.split(d + '-', 1)[1].split('-', 2)[2]
            method = next(m for m in ('FedAvg-Small', 'FedAvg-Medium', 'FedAvg', 'HeteroFL', 'FedRolex', 'ClusterFedAvg',
                                      'FedDF', 'DCFL-S4') if rest.startswith(m))
            found[d, method].append(value)
    return {k: (len(v), statistics.median(v), max(v)) for k, v in sorted(found.items())}


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    folder = Path(sys.argv[1])
    counts = collections.Counter()
    with ZipFile(sys.argv[2]) as a, ZipFile(sys.argv[3]) as b:
        for seed in (42, 211):
            for p in sorted(folder.glob(f'*-{seed}/IDS-ATK-*-clean-results*.zip')):
                r = check(p, (a, b))
                counts[r['verdict']] += 1
                print(f"{r['verdict']:<15} {r['host']:<16} {r['key']:<36} {r['same']}/{r['rows']}", flush=True)
    print('CHECKED', dict(counts), '(64 clean runs expected when both seeds are complete)')
    for (d, m), (n, mid, top) in minutes(folder).items():
        print(f'{d:<8} {m:<14} runs {n:<3} median {mid:.1f} min  longest {top:.1f}')
