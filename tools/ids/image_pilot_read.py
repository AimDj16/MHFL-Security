"""Read-only: damage of each image pilot attack.  Usage:  python -B -E -s image_pilot_read.py PILOT_FOLDER

Clean minus attacked macro-F1 (pp) over rounds 65-96, and the change in the registered source-to-target rate (pp).
"""
import csv
import io
import re
import sys
from pathlib import Path
from zipfile import ZipFile

NAME = re.compile(r'IMG-PILOT-(cifar10|fashion-mnist)-(17|29)-HOMO-FedAvg-w8-(.+?)-results(?:-[0-9a-f]{12})?\.zip')


def window(rows, key):
    v = [float(r[key]) for r in rows if 65 <= int(r['round']) <= 96]
    if len(v) != 32:
        raise ValueError('Rounds 65-96 incomplete')
    return 100 * sum(v) / 32


def collect(folder):
    found = {}
    for p in sorted(Path(folder).rglob('IMG-PILOT-*-results*.zip')):
        m = NAME.fullmatch(p.name)
        if m:
            with ZipFile(p) as z:
                rows = list(csv.DictReader(io.StringIO(z.read('rounds.csv').decode())))
            value = window(rows, 'macro_f1'), window(rows, 'source_to_target')
            key = m[1], int(m[2]), m[3]
            if key in found and found[key] != value:
                print('NOTE two PCs differ on', key, found[key], value)
            found[key] = value
    return found


def table(found):
    out = []
    for (d, s, cell), (f1, moved) in sorted(found.items()):
        clean = found.get((d, s, 'clean'))
        if cell == 'clean':
            out.append(f'{d:<14}{s} clean            macro-F1 {f1:.2f}')
        else:
            out.append(f'{d:<14}{s} {cell:<16} ' + ('no clean run yet' if clean is None else
                       f'damage {clean[0] - f1:7.3f} pp   source to target {moved - clean[1]:+7.3f} pp'))
    return out


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print('\n'.join(table(collect(sys.argv[1]))) or 'No finished image pilot runs yet')
