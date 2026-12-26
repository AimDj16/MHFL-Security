"""Which attack rows cannot be told from normal traffic? Read only. Trains nothing, changes nothing.

  python check_same_rows.py FOLDER [FOLDER ...]        folders that hold the prepared data (MHFL-results on a lab PC)

For each attack class of both IDS datasets: the share of its rows that equal a normal row in every feature. On 5G-NIDD Offset, the
position in the recording file, is left out first. Also the share held by the largest single pattern. The reserved test is not opened."""
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np

CLASSES = {'5g-nidd': ['Benign', 'ICMPFlood', 'UDPFlood', 'SYNFlood', 'HTTPFlood', 'SlowrateDoS', 'SYNScan', 'TCPConnectScan', 'UDPScan'],
           'ton-iot': ['normal', 'backdoor', 'ddos', 'dos', 'injection', 'mitm', 'password', 'ransomware', 'scanning', 'xss']}
DATA, ROLES = 'E60D1B2-20261217-182114-984.zip', 'E60D1-Partitions-20261217-175847-376.zip'


def patterns(parts, keep):
    """One number per row; equal numbers mean equal rows (two 64-bit checksums)."""
    f = np.random.default_rng(0).integers(1, 2 ** 63, size=(len(keep), 2), dtype=np.uint64) | np.uint64(1)
    keys = [(np.ascontiguousarray(a[j:j + 20000][:, keep] + np.float32(0)).view(np.uint32).astype(np.uint64)[:, :, None] * f).sum(1)
            for a in parts for j in range(0, len(a), 20000)]
    return np.unique(np.concatenate(keys), axis=0, return_inverse=True)[1].reshape(-1)


def lines(name, train, y, dev, dy, keep, classes):
    g = patterns([train, dev], keep)
    groups, size = (g[:len(train)], g[len(train):]), g.max() + 1
    out = [f"{'':16}{'client training rows':>21}{'like normal':>12} |{'development rows':>17}{'like normal':>12}{'largest pattern':>16}{'normal rows in it':>18}"]
    normal = [np.bincount(a[b == 0], minlength=size) for a, b in zip(groups, (y, dy))]
    for k, label in enumerate(classes[1:], 1):
        n = [np.bincount(a[b == k], minlength=size) for a, b in zip(groups, (y, dy))]
        same = [100 * a[b > 0].sum() / max(a.sum(), 1) for a, b in zip(n, normal)]
        top = n[1].argmax()
        out.append(f'{label:16}{n[0].sum():>21,}{same[0]:>11.1f}% |{n[1].sum():>17,}{same[1]:>11.1f}%{100 * n[1][top] / max(n[1].sum(), 1):>15.1f}%{normal[1][top]:>18,}')
    return out


def main(folders):
    find = lambda name: next((p for r in folders if Path(r).is_dir() for p in Path(r).rglob(name)), None)
    data, roles = find(DATA), find(ROLES)
    if not data or not roles:
        raise SystemExit(f'Prepared data not found ({DATA}). Run this on a lab PC, PC01 to PC16')
    for name, classes in CLASSES.items():
        with ZipFile(data) as z, ZipFile(roles) as q:
            get = lambda f, n: np.load(io.BytesIO(f.read(f'{name}/{n}.npy')), allow_pickle=False)
            columns = list(json.loads(z.read(f'{name}/fit.json'))['N5']['columns'])
            clients = get(q, 'clients')
            train, y = get(z, 'train_features')[clients], get(z, 'train_labels').reshape(-1)[clients]
            dev, dy = get(z, 'development_features'), get(z, 'development_labels').reshape(-1)
        keep = [i for i in range(train.shape[1]) if i >= len(columns) or columns[i] != 'Offset']
        print(f"\n{name}, {len(keep)} of {train.shape[1]} features compared{', without Offset' if len(keep) < train.shape[1] else ''}")
        print('\n'.join(lines(name, train, y, dev, dy, keep, classes)), flush=True)


if __name__ == '__main__':
    main(sys.argv[1:] or [Path.home() / 'MHFL-results'])
