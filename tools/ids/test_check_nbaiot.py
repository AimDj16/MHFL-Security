import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_nbaiot as c  # noqa: E402

K, PER = 4, 5000


def build(root, twin=0, leak=False):
    """Four classes. `twin` development rows of class 2 copy a Benign training row; `leak`: a development row copies a training row."""
    rng = np.random.default_rng(3)
    y = np.repeat(np.arange(K), PER)
    x = rng.normal(size=(K * PER, 6)) + 8 * np.eye(K, 6)[y] * [1, 1, 1, 1, 1, 1]
    row = np.tile(np.arange(PER), K)
    x[:, 5] = row * 100.                                                     # follows the position in the file
    train, dev, test = (np.flatnonzero((row >= a) & (row < b)) for a, b in ((0, 3500), (3500, 4000), (4000, PER)))
    x[2 * PER + 3500:2 * PER + 3500 + twin] = x[7]
    if leak:
        x[3500] = x[8] + 1e-12                                               # equal only after float32
    _, g = np.unique(x, axis=0, return_inverse=True)
    x[test] = np.nan                                                         # opening the test part would stop the check
    save = lambda folder, **k: [(Path(root) / folder).mkdir(parents=True, exist_ok=True)] + [np.save(Path(root) / folder / f'{n}.npy', v) for n, v in k.items()]
    save(c.TRAFFIC, features=x, labels=y.astype('u1'), device_ids=(y % 2).astype('u1'), source_file_ids=y.astype('u2'), source_row_ids=row)
    save(c.SPLIT, group_ids=g.reshape(-1).astype('u4'), train_ids=train, development_ids=dev, test_ids=test)
    save(c.SAMPLE, train_ids=train, development_ids=dev, test_ids=test)
    (Path(root) / c.SCALE).mkdir(parents=True)
    (Path(root) / c.SCALE / 'normalisation.json').write_text(json.dumps(dict(mean=x[train].mean(0).tolist(), scale=x[train].std(0).tolist())))
    (Path(root) / c.TRAFFIC / 'feature_schema.json').write_text(json.dumps(dict(classes=['benign', 'a', 'b', 'c'], features=[f'f{i}' for i in range(6)])))


class Check(unittest.TestCase):
    def run_it(self, **k):
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
            build(t, **k)
            before = {p: p.stat().st_mtime_ns for p in Path(t).rglob('*') if p.is_file()}
            page, ok = c.report(t)
            self.assertEqual(before, {p: p.stat().st_mtime_ns for p in Path(t).rglob('*') if p.is_file()})
        return page, ok

    def test_clean_data_pass(self):
        page, ok = self.run_it()
        self.assertTrue(ok, page)
        self.assertEqual(page.count('PASS'), 4)
        self.assertRegex(page, r'f5 +1\.00')
        self.assertRegex(page, r'macro-F1: (9\d|100)')
        self.assertIn('none', page)

    def test_attack_like_benign_fails(self):
        page, ok = self.run_it(twin=50)                                       # 50 of 500 development rows
        self.assertFalse(ok)
        self.assertRegex(page, r'\nb .*10\.00% +10\.00%')
        for g in ('G2', 'G3', 'G4'):
            self.assertIn(f'FAIL  {g}', page)
        self.assertIn('b rows equal to benign: 50', page)

    def test_equal_after_float32_is_found(self):
        page, ok = self.run_it(leak=True)
        self.assertFalse(ok)
        self.assertIn('FAIL  G4', page)
        self.assertIn('1 development rows also exist', page)

    def test_missing_folder(self):
        with self.assertRaisesRegex(SystemExit, 'not found'):
            c.main(['--root', '/no/such'])


if __name__ == '__main__':
    unittest.main()
