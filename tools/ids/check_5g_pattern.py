"""Read only. Trains nothing, changes nothing. python check_5g_pattern.py FOLDER [FOLDER ...]
A. Rows of 5G-NIDD that are equal once Offset is ignored, in the exact files MHFL-Security trained on.
B. Clean runs: UDPFlood called Benign in the final round (256), per seed."""
import gzip, io, json, sys, zipfile
from pathlib import Path
import numpy as np

roots = [Path(p) for p in sys.argv[1:] if Path(p).is_dir()]
find = lambda name: next((p for r in roots for p in r.rglob(name)), None)
FLOOD, BENIGN = 2, 0
b2, roles = find('E60D1B2-20261217-182114-984.zip'), find('E60D1-Partitions-20261217-175847-376.zip')
if b2 and roles:
    get = lambda z, n: np.load(io.BytesIO(z.read(f'5g-nidd/{n}.npy')), allow_pickle=False)
    with zipfile.ZipFile(b2) as z:
        fit = json.loads(z.read('5g-nidd/fit.json'))
        x = {p: get(z, p + '_features') for p in ('train', 'development')}
        y = {p: get(z, p + '_labels').reshape(-1) for p in x}
    with zipfile.ZipFile(roles) as z:
        part = {r: get(z, r) for r in ('clients', 'kd', 'validation')}
    names = next(v for v in fit['N5'].values() if isinstance(v, (list, tuple)) and 'Offset' in v)
    names, i = list(names), list(names).index('Offset')
    off = [names[k] for k in fit['masked_positions']]
    print('A. Features set to zero:', off, '| Offset kept:', bool(np.ptp(x['train'][:, i]) > 0), '|', b2.name)
    keep = [k for k in range(len(names)) if k != i]
    f = np.random.default_rng(0).integers(1, 2 ** 63, size=(len(keep), 2), dtype=np.uint64) | np.uint64(1)
    key = lambda a: np.concatenate([(np.ascontiguousarray(a[j:j + 50000][:, keep] + np.float32(0)).view(np.uint32).astype(np.uint64)[:, :, None] * f).sum(1)
                                    for j in range(0, len(a), 50000)])      # two 64-bit checksums per row
    _, g = np.unique(np.concatenate([key(x['train']), key(x['development'])]), axis=0, return_inverse=True)
    n = len(x['train']); g = g.reshape(-1); size = g.max() + 1
    where = {**{f'training, {r}': (g[:n][ix], y['train'][ix]) for r, ix in part.items()}, 'development': (g[n:], y['development'])}
    count = {k: (np.bincount(a[b == FLOOD], minlength=size), np.bincount(a[b == BENIGN], minlength=size)) for k, (a, b) in where.items()}
    seen = np.zeros(size, bool); seen[g[:n]] = True; client = np.zeros(size, bool); client[where['training, clients'][0]] = True
    for k, (u, b) in count.items():
        shared = (u > 0) & (b > 0)
        print(f'{k:22} UDPFlood {u.sum():7,} rows, {u[shared].sum():7,} in patterns that Benign has too | Benign {b.sum():7,} rows, {b[shared].sum():7,} in patterns that UDPFlood has too')
    u, b = count['development']
    print(f'development UDPFlood rows whose pattern is in client training data: {u[client].sum():,} of {u.sum():,}; Benign: {b[client].sum():,} of {b.sum():,}')
    print('largest UDPFlood patterns of the development split: UDPFlood rows, Benign rows, training rows (any class)')
    total = np.bincount(g[:n], minlength=size)
    for k in np.argsort(-u)[:5]:
        print(f'  {u[k]:7,} {b[k]:7,} {total[k]:7,}')
else:
    print('A. Prepared data not found in these folders:', 'E60D1B2-20261217-182114-984.zip')
runs = sorted({p.name: p for r in roots for p in r.rglob('IDS-ATK-5g-nidd-*-clean-results.zip')}.values(), key=lambda p: p.name)
print(f'\nB. {len(runs)} clean 5G-NIDD runs, UDPFlood called Benign in round 256, percent')
for p in runs:
    with zipfile.ZipFile(p) as z:
        rows = [json.loads(s) for s in gzip.decompress(z.read('delivered.jsonl.gz')).decode().splitlines()]
    last = {r['capacity']: r['confusion'][FLOOD] for r in rows if r['round'] == 256}
    print(f"  {p.name[16:-18]:32}" + '  '.join(f'{k} {100 * v[BENIGN] / sum(v):5.1f}' for k, v in last.items()))
