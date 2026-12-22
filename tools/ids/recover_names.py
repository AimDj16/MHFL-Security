"""Finish delivery of pilot archives that an earlier launcher saved under a shortened name.

Usage:  python -B recover_names.py RESULTS_FOLDER ONEDRIVE_FOLDER BACKUP_FOLDER

A Gaussian case such as ...-m0.25 was archived as ...-m0.zip and then not copied. The archive itself is complete.
This checks it against its .sha256, reads the case from run.json, gives it the right name and makes the usual
copies. It trains nothing, replaces nothing and does nothing when there is nothing to recover.
"""
import json
import os
import re
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'experiments' / 'benign'))
from ids_grid import copy_checked, sha

SHORT = re.compile(r'IDS-ATK-(5g-nidd|ton-iot)-(\d+)-.+-gaussian-\d+-m[01]\.zip')


def recover(base, cloud, backup):
    done = []
    for path in sorted(Path(base).glob('IDS-ATK-*-gaussian-*.zip')):
        m = SHORT.fullmatch(path.name)
        if not m:
            continue
        side = Path(str(path) + '.sha256')
        if sha(path) != side.read_text().strip():
            raise SystemExit(f'Checksum differs, left untouched: {path}')
        with ZipFile(path) as z:
            case = json.loads(z.read('run.json'))['case']
        if not case.startswith(path.stem + '.'):
            raise SystemExit(f'{path.name} holds {case}, left untouched')
        target = path.with_name(case + '.zip')
        if target.exists():
            raise SystemExit(f'Both names exist, left untouched: {path} and {target}')
        os.rename(path, target)
        os.rename(side, str(target) + '.sha256')
        done.append(target)
    for target in sorted(Path(base).glob('IDS-ATK-*-gaussian-*-m[01].*.zip')):
        if Path(str(target) + '.sha256').exists():
            copy_checked(target, Path(backup))
            _, d, seed = re.match(r'(IDS-ATK)-(5g-nidd|ton-iot)-(\d+)-', target.name).groups()
            copy_checked(target, Path(cloud) / f'{d}-{seed}')
    return done


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    for t in recover(*sys.argv[1:]):
        print('RECOVERED', t.name)
