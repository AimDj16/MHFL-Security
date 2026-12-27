"""Runs of the new seeds that stopped on this PC: were the weights growing without bound? Reads only, starts and deletes nothing.

  python collapse_collect.py [--work FOLDER] [--cloud FOLDER]
  python collapse_collect.py --copies              reads the copies of all PCs from OneDrive instead

For each run without results whose log ends with a "nonfinite" stop: how often it stopped, the last saved round, and the largest
absolute server weight of each model size in the last rounds. No scores. Then a copy with all checkpoints goes to OneDrive,
E6-IDS/Collapsed-Repeat-v1. A run that is still working is left alone.
"""
import argparse
import io
import re
import socket
import sys
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import numpy as np

import collapse_origin as origin

STOP = re.compile(r'non-?finite|out of range float|overflow', re.I)


def stopped(work):
    for folder in sorted(p for p in Path(work).glob('IDS-ATK-*') if p.is_dir()):
        log = folder.with_name(folder.name + '.log')
        if folder.with_name(folder.name + '-results.zip').exists() or not log.exists():
            continue
        why, times = ending(log.read_text(encoding='utf-8', errors='replace').splitlines())
        if STOP.search(why):
            yield folder, why, times


def weights(folder):
    """Only the rounds that are shown."""
    return shown({int(p.stem[-3:]): p for p in folder.rglob('round-*.npz')}, lambda p: p)


def shown(files, load):
    last, out = max(files, default=0), {}
    for r in sorted({1, last - 20, last - 10, last - 5, last - 2, last - 1, last} & set(files)):
        with np.load(load(files[r]), allow_pickle=False) as a:
            out[r] = origin.tiers(a) if any('/' in k for k in a.files) else origin.slices(a)
    return out


def table(w):
    last = max(w)
    print(f'  last saved round {last}. Largest server weight:')
    for r in sorted(w):
        print(f'    round {r:3}  ' + '   '.join(f'{s} {w[r][s]:.1e}' for s in origin.SIZES), flush=True)


def ending(lines):
    """Last line of the log and how often it stopped like this."""
    lines = [x for x in lines if x.strip()]
    return lines[-1] if lines else '', sum(bool(re.match(r'\w+Error: ', x) and STOP.search(x)) for x in lines)


def copies(cloud):
    files = sorted(Path(cloud).glob('IDS-ATK-*.zip'))
    for f in files:
        print(f"\n{f.stem.replace('IDS-ATK-', '')}", flush=True)
        with ZipFile(f) as z:
            names = z.namelist()
            why, times = ending(z.read(next(n for n in names if n.endswith('.log'))).decode('utf-8', 'replace').splitlines())
            print(f'  stopped {times} time(s): {why[:120]}', flush=True)
            table(shown({int(n[-7:-4]): n for n in names if re.search(r'round-\d{3}\.npz$', n)}, lambda n: io.BytesIO(z.read(n))))
    print(f'\n{len(files)} copies in {cloud}')
    return 0


def save(folder, target):
    """Copy to OneDrive under a temporary name first, so that a broken copy never looks complete."""
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix('.partial')
    with ZipFile(part, 'w', ZIP_STORED) as z:
        for p in [*sorted(q for q in folder.rglob('*') if q.is_file()), folder.with_name(folder.name + '.log')]:
            z.write(p, p.relative_to(folder.parent).as_posix())
    with ZipFile(part) as z:
        if z.testzip():
            raise OSError('Bad copy')
    part.replace(target)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--work', type=Path, default=Path.home() / 'MHFL-results/IDS-REPEAT-v1')
    p.add_argument('--cloud', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS/Collapsed-Repeat-v1')
    p.add_argument('--copies', action='store_true')
    args = p.parse_args(argv)
    if args.copies:
        return copies(args.cloud)
    print(f'Looking in {args.work}', flush=True)
    if not args.work.is_dir():
        print('This folder does not exist on this PC.')
        return 1
    n = 0
    for folder, why, times in stopped(args.work):
        n += 1
        print(f"\n{folder.name.replace('IDS-ATK-', '')}\n  stopped {times} time(s): {why[:120]}", flush=True)
        w = weights(folder)
        if not w:
            print('  no checkpoints found')
            continue
        table(w)
        print('  copying to OneDrive, this can take some minutes ...', flush=True)
        target = args.cloud / f'{folder.name}-{socket.gethostname()}.zip'
        if not target.exists():
            save(folder, target)
        print('  copy in OneDrive:', target.name, flush=True)
    print(f'\n{n} stopped run(s) on this PC')
    return 0


if __name__ == '__main__':
    sys.exit(main())
