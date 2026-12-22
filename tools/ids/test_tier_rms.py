import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import tier_rms as t


def rec(r, scale):
    return dict(round=r, clients=[dict(id=i, width=w, rms=scale[w]) for i, w in enumerate([4] * 2 + [8] * 2 + [16] * 2)])


class TierRms(unittest.TestCase):
    def archive(self, tmp, make):
        path = Path(tmp) / 'a.zip'
        with ZipFile(path, 'w') as z:
            make(z)
        return path

    def test_checkpoints_give_per_tier_medians_inside_the_window_only(self):
        def make(z):
            for r in range(0, 6):
                buf = io.BytesIO()
                scale = {4: 4.0 * (100 if r == 0 else 1), 8: 2.0, 16: 1.0}
                np.savez(buf, w=np.zeros(1), record=json.dumps(rec(r, scale)))
                z.writestr(f'tr/round-{r:03d}.npz', buf.getvalue())
        with tempfile.TemporaryDirectory() as tmp:
            rows, notes = t.summarise(self.archive(tmp, make), 1, 5)
        self.assertEqual(rows['tr'], {'4': 4.0, '8': 2.0, '16': 1.0, 'rounds': 5})

    def test_history_json_with_l2_and_dimension(self):
        def make(z):
            h = [dict(round=r, clients=[dict(width=w, update_l2=d ** 0.5 * v, dimension=d) for w, d, v in
                                        ((4, 100, 3.0), (8, 400, 2.0))]) for r in range(1, 4)]
            z.writestr('tr/history.json', json.dumps(h))
        with tempfile.TemporaryDirectory() as tmp:
            rows, _ = t.summarise(self.archive(tmp, make), 1, 3)
        self.assertAlmostEqual(rows['tr']['4'], 3.0)
        self.assertAlmostEqual(rows['tr']['8'], 2.0)

    def test_missing_fields_are_reported_not_guessed(self):
        def make(z):
            z.writestr('tr/history.json', json.dumps([dict(round=1, clients=[dict(id=0, loss=1.0)])]))
        with tempfile.TemporaryDirectory() as tmp:
            rows, notes = t.summarise(self.archive(tmp, make), 1, 3)
        self.assertEqual(rows, {})
        self.assertIn('loss', notes['tr'])


if __name__ == '__main__':
    unittest.main()
