"""Is N-BaIoT clean enough to be our third IDS dataset? Read only: trains nothing, changes nothing, never opens the test part.

  python check_nbaiot.py [--root DATAHUB_FOLDER] [--out FOLDER]

Uses the prepared DataHub files: device-traffic-v1, device-block-v1, standardised64-v1 and the sample natural9-500k-v1.
Limits, written on 28 December 2026 before the data were read:
  G1  every class has at least 3,000 training rows and 300 development rows
  G2  at most 5 % of the development rows of any attack class equal a Benign row in every feature
  G3  at most 5 % of the development rows of any class equal a row of another class in every feature
  G4  no row occurs in both training and development, also after scaling and rounding to float32
The nearest-neighbour table is a hint for classes that look alike. It has no limit: the clean runs decide that question.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOTS = ('E:/DataHub', 'D:/ResearchData/DataHub', 'D:/DataHub', 'F:/DataHub')
TRAFFIC, SPLIT = 'processed/n-baiot/device-traffic-v1', 'splits/n-baiot/device-block-v1'
SCALE, SAMPLE = 'processed/n-baiot/standardised64-v1', 'federated/n-baiot/natural9-500k-v1'
LIMIT, MIN_TRAIN, MIN_DEV = 5.0, 3000, 300


def fetch(features, ids, step=200000):
    """Rows by number, read in file order."""
    out = np.empty((len(ids), features.shape[1]))
    for start in range(0, len(features), step):
        a, b = np.searchsorted(ids, (start, start + step))
        if b > a:
            out[a:b] = np.asarray(features[start:start + step])[ids[a:b] - start]
    return out


def shared(groups, labels, k):
    """For every row: does an identical row carry the label Benign, or any other label?"""
    size = int(groups.max()) + 1
    seen = np.zeros((size, k), bool)
    seen[groups, labels] = True
    benign = seen[groups, 0] & (labels > 0)
    other = seen[groups].sum(1) > 1
    pairs = np.array([[int((seen[groups[labels == i], j]).sum()) if i != j else 0 for j in range(k)] for i in range(k)])
    return benign, other, pairs


def patterns(x):
    f = np.random.default_rng(0).integers(1, 2 ** 63, size=(x.shape[1], 2), dtype=np.uint64) | np.uint64(1)
    keys = np.concatenate([(np.ascontiguousarray(x[i:i + 20000] + np.float32(0)).view(np.uint32).astype(np.uint64)[:, :, None] * f).sum(1)
                           for i in range(0, len(x), 20000)])
    return np.unique(keys, axis=0, return_inverse=True)[1].reshape(-1)


def nearest(train, y, dev, dy, k, seed=0, n=60000, m=6000):
    """Label of the closest training row. Returns the confusion matrix."""
    rng = np.random.default_rng(seed)
    a, b = (np.sort(rng.permutation(len(q))[:c]) for q, c in ((train, n), (dev, m)))
    t, d = train[a].astype('f4'), dev[b].astype('f4')
    norm, said = (t * t).sum(1), np.empty(len(d), int)
    for i in range(0, len(d), 500):
        said[i:i + 500] = y[a][(norm - 2 * d[i:i + 500] @ t.T).argmin(1)]
    return np.bincount(dy[b] * k + said, minlength=k * k).reshape(k, k)


def f1(cm):
    return np.array([200 * cm[i, i] / max(cm[i].sum() + cm[:, i].sum(), 1) for i in range(len(cm))])


def order(z, files, rows, names):
    """Does a feature simply follow the position in its recording file? Median over the files of |rank correlation|."""
    rank = lambda v: np.argsort(np.argsort(v, axis=0, kind='stable'), axis=0, kind='stable').astype(float)
    out = []
    for f in np.unique(files):
        m = files == f
        if m.sum() < 100:
            continue
        a, b = rank(z[m]), rank(rows[m])
        a, b = a - a.mean(0), b - b.mean()
        out.append(np.abs((a * b[:, None]).sum(0) / np.sqrt((a * a).sum(0) * (b * b).sum() + 1e-12)))
    med = np.median(out, axis=0)
    return [(names[i], med[i]) for i in np.argsort(-med)[:5]]


def report(root):
    root = Path(root)
    npy = lambda folder, name, **k: np.load(root / folder / f'{name}.npy', allow_pickle=False, **k)
    schema = json.loads((root / TRAFFIC / 'feature_schema.json').read_text(encoding='utf-8'))
    scale = json.loads((root / SCALE / 'normalisation.json').read_text(encoding='utf-8'))
    classes, k = schema['classes'], len(schema['classes'])
    labels, devices = npy(TRAFFIC, 'labels').astype(int), npy(TRAFFIC, 'device_ids')
    groups = npy(SPLIT, 'group_ids').astype(np.int64)
    whole = {s: npy(SPLIT, f'{s}_ids') for s in ('train', 'development')}
    part = {s: npy(SAMPLE, f'{s}_ids') for s in ('train', 'development')}
    if any(not np.isin(part[s], whole[s]).all() for s in part):
        raise ValueError('The sample is not a part of the frozen split')
    out = ['N-BaIoT, prepared DataHub files. The test part was not opened.', '']
    ty, dy = (labels[part[s]] for s in part)
    n, d = np.bincount(ty, minlength=k), np.bincount(dy, minlength=k)
    # identical rows are searched in the whole training and development parts, not only in the sample
    every = np.concatenate(list(whole.values()))
    benign, other, pairs = shared(groups[every], labels[every], k)
    dev = np.arange(len(every)) >= len(whole['train'])
    y = labels[every]
    pct = lambda mask, i: 100 * mask[dev & (y == i)].mean()
    as_benign, as_other = [pct(benign, i) for i in range(k)], [pct(other, i) for i in range(k)]
    distinct = [len(np.unique(groups[part['train'][ty == i]])) for i in range(k)]
    print('Reading the feature rows of the sample. On an external drive this can take some minutes ...', flush=True)
    features = npy(TRAFFIC, 'features', mmap_mode='r')
    mean, sd = np.array(scale['mean']), np.array(scale['scale'])
    z = {s: ((fetch(features, part[s]) - mean) / sd).astype('f4') for s in part}
    if any(not np.isfinite(v).all() for v in z.values()):
        raise ValueError('Scaled features are not finite')
    p = patterns(np.concatenate(list(z.values())))
    a, b = p[:len(ty)], p[len(ty):]
    cross = int(np.isin(b, a).sum())
    same32 = shared(p, np.concatenate([ty, dy]), k)[1][len(ty):]
    print('Comparing development rows with their nearest training row ...', flush=True)
    cm = nearest(z['train'], ty, z['development'], dy, k)
    score = f1(cm)
    out += [f'Sample: {len(ty):,} training rows, {len(dy):,} development rows, {features.shape[1]} features, {len(np.unique(devices))} devices.', '',
            f"{'class':16}{'train':>9}{'distinct':>10}{'dev':>8} | {'dev rows equal to':^24} | {'nearest neighbour':^38}",
            f"{'':16}{'':>9}{'':>10}{'':>8} | {'Benign':>11}{'other class':>13} | {'F1':>6}   most confused with"]
    for i, c in enumerate(classes):
        wrong = cm[i].copy()
        wrong[i] = 0
        j = wrong.argmax()
        mix = f'{classes[j]} {100 * wrong[j] / max(cm[i].sum(), 1):.0f} %' if wrong[j] else '-'
        out.append(f'{c:16}{n[i]:>9,}{distinct[i]:>10,}{d[i]:>8,} | {as_benign[i]:>10.2f}%{as_other[i]:>12.2f}% | {score[i]:>6.1f}   {mix}')
    out += ['', f'Nearest neighbour, macro-F1: {score.mean():.1f} (a hint, not a trained model)']
    top = [(pairs[i, j], i, j) for i in range(k) for j in range(k) if pairs[i, j]]
    out += ['', 'Identical rows with different labels, training and development together:'] + (
        [f'  {classes[i]} rows equal to {classes[j]}: {c:,}' for c, i, j in sorted(top, reverse=True)[:8]] or ['  none'])
    files, rows = (npy(TRAFFIC, x, mmap_mode='r')[part['train']] for x in ('source_file_ids', 'source_row_ids'))
    out += ['', 'Features that follow the position in the recording file (1.00 = exactly):'] + [
        f'  {name:32}{v:.2f}' for name, v in order(z['train'], files, rows, schema['features'])]
    out += ['', 'Development rows equal to another class after scaling and float32: ' + (', '.join(
        f'{classes[i]} {100 * same32[dy == i].mean():.2f} %' for i in range(k) if same32[dy == i].any()) or 'none')]
    gates = {'G1 enough rows per class': n.min() >= MIN_TRAIN and d.min() >= MIN_DEV, 'G2 attacks equal to Benign': max(as_benign[1:]) <= LIMIT,
             'G3 rows equal to another class': max(as_other) <= LIMIT, 'G4 no row in training and development': cross == 0}
    out += ['', '=== LIMITS WRITTEN BEFORE THE DATA WERE READ ==='] + [f"{'PASS' if v else 'FAIL'}  {g}" for g, v in gates.items()]
    if cross:
        out.append(f'      {cross:,} development rows also exist in training after scaling and float32')
    return '\n'.join(out) + '\n', all(gates.values())


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--root')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IDS-ANALYSIS')
    args = p.parse_args(argv)
    root = next((r for r in ([args.root] if args.root else ROOTS) if (Path(r) / SAMPLE).is_dir() and (Path(r) / TRAFFIC / 'features.npy').is_file()), None)
    if root is None:
        raise SystemExit(f'N-BaIoT was not found in {args.root or ", ".join(ROOTS)}. Give the DataHub folder with --root')
    print('DataHub folder:', root, flush=True)
    page, _ = report(root)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / 'nbaiot-check.txt').write_text(page, encoding='utf-8')
    print('\n' + page + f"\nSaved: {args.out / 'nbaiot-check.txt'}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
