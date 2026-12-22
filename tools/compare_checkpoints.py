"""Read-only: compare the model checkpoints of two archives tensor by tensor.

Usage:  python -B -E -s compare_checkpoints.py FIRST.zip SECOND.zip

For every round-NNN.npz member present in both archives, compares each array byte for byte
(dtype, shape and values) and the stored record with timing and memory fields removed.
File bytes are not compared, because checkpoints embed run times and ZIP timestamps.
"""
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np

# 'checksum' is a SHA-256 over every stored array including the record's timing and host fields, so it
# differs between machines even when everything else is byte-identical. It is not compared directly:
# the other arrays are compared byte for byte and the record with noise removed.
NOISE_NAMES = {'peak_gpu_bytes', 'seconds', 'elapsed', 'host', 'time', 'timestamp', 'context'}


def is_noise(key):
    return key in NOISE_NAMES or key.endswith('_s') or key.endswith('_seconds')


def stable(value):
    if isinstance(value, dict):
        return {k: stable(v) for k, v in value.items() if not is_noise(k)}
    if isinstance(value, list):
        return [stable(v) for v in value]
    return value


def first_difference(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                return f'{path}/{k} present in one only'
            found = first_difference(a[k], b[k], f'{path}/{k}')
            if found:
                return found
        return None
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return f'{path} length {len(a)} vs {len(b)}'
        for i, (x, y) in enumerate(zip(a, b)):
            found = first_difference(x, y, f'{path}[{i}]')
            if found:
                return found
        return None
    return None if a == b else f'{path}: {a!r} vs {b!r}'


def compare_member(blob_a, blob_b):
    with np.load(io.BytesIO(blob_a), allow_pickle=False) as a, np.load(io.BytesIO(blob_b), allow_pickle=False) as b:
        if set(a.files) != set(b.files):
            return dict(arrays_identical=False, record_identical=False, note='different array names')
        names = sorted(n for n in a.files if n not in ('record', 'checksum'))
        worst, same, why = 0.0, True, {}
        for n in names:
            x, y = a[n], b[n]
            if x.dtype != y.dtype or x.shape != y.shape:
                same = False
                why[n] = f'dtype/shape {x.dtype}{x.shape} vs {y.dtype}{y.shape}'
            elif x.tobytes() != y.tobytes():
                same = False
                diff = 0.0
                if x.size and np.issubdtype(x.dtype, np.number):
                    diff = float(np.max(np.abs(x.astype(float) - y.astype(float))))
                    worst = max(worst, diff)
                why[n] = f'values differ, largest difference {diff}'
        record = None
        if 'record' in a.files:
            ra, rb = stable(json.loads(str(a['record']))), stable(json.loads(str(b['record'])))
            record = first_difference(ra, rb)
        return dict(arrays_identical=same, max_abs_difference=worst, record_identical=record is None,
                    record_difference=record, array_differences=why)


def compare_archives(first, second):
    rows = {}
    with ZipFile(first) as za, ZipFile(second) as zb:
        a = {n for n in za.namelist() if n.endswith('.npz')}
        b = {n for n in zb.namelist() if n.endswith('.npz')}
        for name in sorted(a & b):
            rows[name] = compare_member(za.read(name), zb.read(name))
    return rows, sorted(a - b), sorted(b - a)


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    rows, only_first, only_second = compare_archives(argv[0], argv[1])
    bad = {n: r for n, r in rows.items() if not (r['arrays_identical'] and r['record_identical'])}
    worst = max([r.get('max_abs_difference', 0.0) for r in rows.values()] or [0.0])
    print(f'{Path(argv[0]).name} vs {Path(argv[1]).name}')
    print(f'{len(rows)} checkpoints compared: {len(rows) - len(bad)} identical in tensors and record, '
          f'{len(bad)} differ; largest weight difference {worst}')
    print(f'only in first: {len(only_first)}; only in second: {len(only_second)}')
    names = {}
    for r in rows.values():
        for n, text in r.get('array_differences', {}).items():
            names.setdefault(n, []).append(text)
    for n, texts in sorted(names.items()):
        print(f'  array {n}: differs in {len(texts)} of {len(rows)} checkpoints, e.g. {texts[0]}')
    for name in list(bad)[:3]:
        print('  first differing record:', name, bad[name].get('record_difference'))


if __name__ == '__main__':
    main(sys.argv[1:])
