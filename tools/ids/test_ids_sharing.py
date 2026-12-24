import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import ids_sharing as h  # noqa: E402
from test_ids_rounds import write  # noqa: E402


class Fake:
    """Damage per size: HS 5 5 5, ClusterFedAvg 0 10 80, HeteroFL 30 30 45. ClusterFedAvg seed 42 collapsed."""
    def damage(self, d, seed, condition, method, cell, window=None, sizes=r.SIZES, **how):
        if (method, seed) == ('ClusterFedAvg', 42):
            return None
        x = {'FedAvg': (5, 5, 5), 'ClusterFedAvg': (0, 10, 80), 'HeteroFL': (30, 30, 45)}[method]
        return x[r.SIZES.index(sizes[0])]


class Sharing(unittest.TestCase):
    def test_parts_add_up_to_h1(self):
        with tempfile.TemporaryDirectory() as t:
            runs = r.Runs(write(t))
        a = h.separation(runs, '5g-nidd', 'HSM', 'sign_flip-20', 'mean')
        b = h.sharing(runs, '5g-nidd', 'HSM', 'HeteroFL', 'sign_flip-20', 'mean')
        for x, y, z in zip(a, b, runs.contrast('HSM-HS', '5g-nidd', 'sign_flip-20', ('HeteroFL',))):
            self.assertAlmostEqual(x + y, z)

    def test_best_worst_spread(self):
        self.assertIsNone(h.extremes(Fake(), 'd', 42, 'HSM', 'ClusterFedAvg', 'c'))
        self.assertEqual(h.extremes(Fake(), 'd', 211, 'HSM', 'ClusterFedAvg', 'c'), ('small', 'large'))
        got = {m: h.sharing(Fake(), 'd', 'HSM', 'HeteroFL', 'c', m) for m in ('mean', 'best size', 'worst size', 'spread')}
        self.assertEqual([got[m][1] for m in got], [5, 30, -35, -65])
        self.assertIsNone(got['mean'][0])
        self.assertEqual(h.separation(Fake(), 'd', 'HSM', 'c', 'worst size')[1], 75)


if __name__ == '__main__':
    unittest.main()
