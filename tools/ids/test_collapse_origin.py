import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collapse_origin as c  # noqa: E402


def archive(path, rounds):
    with ZipFile(path, 'w') as z:
        for r, arrays in enumerate(rounds):
            b = io.BytesIO()
            np.savez(b, record='{}', **arrays)
            z.writestr(f'run/round-{r:03}.npz', b.getvalue())


class Origin(unittest.TestCase):
    def test_separate_models(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'IDS-ATK-ton-iot-42-HSM-ClusterFedAvg-sign_flip-30-PC06.zip'
            archive(p, [{f'{w}/0.weight': np.full((w, 3), 100. ** max(0, r - d), 'f4') for w, d in ((32, 4), (64, 2), (128, 6))}
                        for r in range(9)])
            track = c.history(p)
            self.assertEqual({s: c.start(track, s) for s in c.SIZES}, dict(small=5, medium=3, large=7))
            self.assertEqual(c.main([t]), 0)

    def test_parts_of_one_model(self):
        base = {'0.weight': np.ones((8, 5), 'f4'), '0.bias': np.ones(8, 'f4'), '2.weight': np.ones((8, 8), 'f4'),
                '4.weight': np.ones((3, 8), 'f4')}
        for key, at, size in (('0.weight', (1, 4), 'small'), ('0.weight', (3, 0), 'medium'), ('0.weight', (7, 0), 'large'),
                              ('2.weight', (0, 5), 'large'), ('2.weight', (3, 1), 'medium'), ('4.weight', (2, 1), 'small'),
                              ('4.weight', (0, 4), 'large')):
            a = {k: v.copy() for k, v in base.items()}
            a[key][at] = -50
            b = io.BytesIO()
            np.savez(b, **a)
            got = c.slices(np.load(io.BytesIO(b.getvalue())))
            self.assertEqual([s for s in c.SIZES if got[s] == 50], [size])


if __name__ == '__main__':
    unittest.main()
