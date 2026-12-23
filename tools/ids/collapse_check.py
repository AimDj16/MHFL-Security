"""How large were the weights just before each collapsed IDS run stopped? Prints no scores.

  python collapse_check.py [FOLDER]      default: E6-IDS/Collapsed-v1 in OneDrive

For every zip: the largest absolute server weight at round 1, ten rounds before the end and in the last three saved
rounds. A float32 norm overflows once weights pass about 1e19, a float32 number itself at 3.4e38.
"""
import io
import re
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np


def largest(data):
    with np.load(io.BytesIO(data), allow_pickle=False) as z:
        return max(float(np.abs(z[k]).max()) for k in z.files
                   if k not in ('record', 'cpu', 'gpu') and z[k].size and np.issubdtype(z[k].dtype, np.floating))


def weights(path):
    with ZipFile(path) as z:
        found = {}
        for n in z.namelist():
            m = re.search(r'round-(\d+)\.npz$', n)
            if m:
                found[int(m[1])] = n
        last = max(found)
        return {r: largest(z.read(found[r])) for r in sorted({1, last - 10, last - 2, last - 1, last}) if r in found}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    folder = Path(argv[0]) if argv else Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS/Collapsed-v1'
    files = sorted(folder.glob('*.zip'))
    for f in files:
        print(f.stem.replace('IDS-ATK-', ''))
        print('    ' + '   '.join(f'r{r}: {v:.1e}' for r, v in weights(f).items()))
    print(len(files), 'runs')
    return 0


if __name__ == '__main__':
    sys.exit(main())
