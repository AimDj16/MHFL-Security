"""Which model size exploded first in each collapsed IDS run? Weights only, no scores.

  python collapse_origin.py [FOLDER]      default: E6-IDS/Collapsed-v1 in OneDrive

ClusterFedAvg, FedDF and DC-FL keep one model per size, so each is measured directly. HeteroFL keeps one Large model:
  small   the part that every client trains
  medium  the extra part that Medium and Large clients train
  large   the outer part that only Large clients train
FedRolex shifts its windows every round, so its parts have no fixed owner. It is listed without an answer.
A size counts as exploding from the first round after which its largest absolute weight stays above LIMIT.
"""
import collections
import io
import re
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np

SIZES = ('small', 'medium', 'large')
LIMIT = 30.0


def tiers(z):
    """Separate models: {size: largest absolute weight}."""
    keys = [k for k in z.files if '/' in k]
    widths = sorted({k.split('/')[0] for k in keys}, key=int)
    if len(widths) != 3:
        raise ValueError('Expected three sizes')
    return {s: max(float(np.abs(z[k]).max()) for k in keys if k.split('/')[0] == w) for s, w in zip(SIZES, widths)}


def slices(z):
    """One Large model: every hidden unit belongs to the first quarter, the second quarter or the outer half."""
    layers = sorted({int(k.split('.')[0]) for k in z.files if re.fullmatch(r'\d+\.weight', k)})
    out = dict.fromkeys(SIZES, 0.0)

    def owner(n):
        return np.where(np.arange(n) < n // 4, 0, np.where(np.arange(n) < n // 2, 1, 2))
    for i in layers:
        w = np.abs(z[f'{i}.weight'])
        rows = np.zeros(w.shape[0], int) if i == layers[-1] else owner(w.shape[0])
        cols = np.zeros(w.shape[1], int) if i == layers[0] else owner(w.shape[1])
        region = np.maximum(rows[:, None], cols[None, :])
        for n, s in enumerate(SIZES):
            if (region == n).any():
                out[s] = max(out[s], float(w[region == n].max()))
    return out


def history(path):
    with ZipFile(path) as z:
        names = {int(m[1]): n for n in z.namelist() if (m := re.search(r'round-(\d+)\.npz$', n))}
        out = {}
        for r in sorted(names):
            with np.load(io.BytesIO(z.read(names[r])), allow_pickle=False) as a:
                out[r] = tiers(a) if any('/' in k for k in a.files) else slices(a)
    return out


def start(track, size, limit=LIMIT):
    """First round from which the size stays above the limit, or None."""
    first = None
    for r in sorted(track):
        if track[r][size] > limit:
            first = r if first is None else first
        else:
            first = None
    return first


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    folder = Path(argv[0]) if argv else Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS/Collapsed-v1'
    count = collections.Counter()
    for f in sorted(folder.glob('*.zip')):
        track = history(f)
        last = max(track)
        name = f.stem.replace('IDS-ATK-', '')
        starts = {s: start(track, s) for s in SIZES}
        known = {s: r for s, r in starts.items() if r is not None}
        if 'FedRolex' in name:
            first = 'not defined for FedRolex'
        elif not known:
            first = 'none above the limit'
        else:
            first = ' and '.join(s for s, r in known.items() if r == min(known.values()))
        count[first] += 1
        print(f'{name}\n    first: {first}   (' + ', '.join(f'{s} {r if r is not None else "-"}' for s, r in starts.items()) + ')')
        for r in [r for r in (last - 10, last - 5, last - 2, last - 1, last) if r in track]:
            print(f'    r{r:<4}' + '   '.join(f'{s} {track[r][s]:.1e}' for s in SIZES))
    print('\nFIRST TO EXPLODE:', dict(count))
    return 0


if __name__ == '__main__':
    sys.exit(main())
