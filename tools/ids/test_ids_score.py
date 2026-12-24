import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import ids_score as s  # noqa: E402
from test_ids_rounds import write  # noqa: E402


class Score(unittest.TestCase):
    def test_three_values_and_relation(self):
        with tempfile.TemporaryDirectory() as t:
            runs = r.Runs(write(t, stop=(('ton-iot', 42, 'HSM', 'HeteroFL', 'sign_flip-30'), 80)))
        for cell, want in (('sign_flip-30', (80, 10, 70)), ('label_toward_benign-30', (90, 10, 80))):
            for x, w in zip(s.three(runs, '5g-nidd', 'HS', 'FedAvg', cell), want):
                self.assertAlmostEqual(x[0], w)
        clean, damage, left = s.three(runs, 'ton-iot', 'HSM', 'HeteroFL', 'sign_flip-30')
        self.assertEqual((clean[0], damage[0], left[0]), (50, None, None))
        clean, damage, left = s.difference(runs, 'ton-iot', 'HSM', 'sign_flip-30', 'HeteroFL', 'ClusterFedAvg')
        self.assertIsNone(damage[0])
        self.assertAlmostEqual(clean[1] - damage[1], left[1])
        self.assertEqual(s.ranks([3, 1, 1]), [2, .5, .5])
        fake = {'a': (90, 50), 'b': (70, 40), 'c': (50, 30)}
        with mock.patch.object(s, 'METHODS', tuple(fake)), \
                mock.patch.object(s, 'score', lambda runs, d, seed, c, m, cell, *a, **k: fake[m][cell != 'clean']):
            damage, left = s.relation(None, 'x', 'HSM', 'sign_flip-30')
        self.assertAlmostEqual(damage[0], 1)                        # the weaker model loses less ...
        self.assertAlmostEqual(left[0], 1)                          # ... and still ends lower


if __name__ == '__main__':
    unittest.main()
