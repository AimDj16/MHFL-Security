import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import ids_sharing as c6  # noqa: E402
import image_base as b  # noqa: E402
import image_core as k  # noqa: E402
import image_sharing as g  # noqa: E402
from test_ids_rounds import write as write_ids  # noqa: E402
from test_image_trust import write  # noqa: E402


class Fake:
    """A run in which every size is given by hand: {(condition, method, cell): (small, medium, large)} of macro-F1, the same for every seed."""
    def __init__(self, v):
        self.v = v

    def level(self, d, q, condition, method, cell, z, window=r.IMPACT, fill=None, by_evasion=None):
        return self.v[condition, method, cell][r.SIZES.index(z)]

    damage = r.Runs.damage


class Sharing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = write(Path(folder.name) / 'img-results.zip')
        write_ids(folder.name)
        cls.ids = Path(folder.name) / 'ids-clients.zip'

    def test_same_as_the_ids_tool_and_the_parts_add_up(self):
        with b.images(self.path) as runs:
            for measure, old in (('mean', 'mean'), ('best size', 'best size'), ('worst size', 'worst size'), ('gap', 'spread'), ('macro-F1 under attack', 'macro-F1 under attack')):
                self.assertEqual(g.values(runs, 'cifar10', 'HSM', 'HeteroFL', 'sign_flip-20', measure), c6.values(runs, 'cifar10', 'HSM', 'HeteroFL', 'sign_flip-20', old))
                self.assertEqual(g.part(runs, 'cifar10', 'HM', 'separation', 'sign_flip-20', measure), c6.separation(runs, 'cifar10', 'HM', 'sign_flip-20', old))
            one, two = (g.part(runs, 'fashion-mnist', 'HSM', q, 'sign_flip-10', 'mean') for q in ('separation', 'FedRolex'))
            for u, v, w in zip(one, two, k.damage(runs, 'fashion-mnist', 'sign_flip-10', k.H1['HSM']['FedRolex'])):
                self.assertAlmostEqual(u + v, w, 9)
            left = g.values(runs, 'cifar10', 'HM', 'HeteroFL', 'sign_flip-20', 'left 161-192')
            self.assertAlmostEqual(left[0], runs.damage('cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-20', range(161, 193)))
            whole = g.full(runs, 'cifar10', 'HM', 'FedRolex', 'sign_flip-20', 'left 161-192')[2]
            self.assertAlmostEqual(whole[0], *(runs.damage('cifar10', 42, 'HM', 'FedRolex', 'sign_flip-20', range(129, 193)) - runs.damage('cifar10', 42, 'HM', 'ClusterFedAvg', 'sign_flip-20', range(129, 193)),))
            one = g.per_size(runs, 'cifar10', 'FedDF', 'sign_flip-20', 'small')
            self.assertAlmostEqual(one[0], runs.level('cifar10', 42, 'HSM', 'FedDF', 'sign_flip-20', 'small') - runs.level('cifar10', 42, 'HSM', 'ClusterFedAvg', 'sign_flip-20', 'small'))

    def test_gap_at_the_bottom_is_the_gap_of_the_clean_score(self):
        runs = Fake({('HSM', 'ClusterFedAvg', 'clean'): (30, 60, 80), ('HSM', 'ClusterFedAvg', 'x'): (3, 6, 8), ('HSM', 'HeteroFL', 'clean'): (60, 60, 60), ('HSM', 'HeteroFL', 'x'): (30, 54, 6)})
        self.assertEqual(g.value(runs, 'cifar10', 42, 'HSM', 'ClusterFedAvg', 'x', 'gap'), 45)
        self.assertAlmostEqual(g.value(runs, 'cifar10', 42, 'HSM', 'ClusterFedAvg', 'x', 'gap', relative=True), 0)
        self.assertEqual(g.bottom(runs, 'cifar10', 'HSM', 'ClusterFedAvg', 'x'), (5, 5))
        self.assertEqual(g.bottom(runs, 'cifar10', 'HSM', 'HeteroFL', 'x'), (0, 5))
        self.assertAlmostEqual(g.value(runs, 'cifar10', 42, 'HSM', 'HeteroFL', 'x', 'gap', relative=True), 80)
        self.assertEqual(g.who(runs, 'cifar10', 'HSM', 'ClusterFedAvg', 'x', 'mean'), (5, 0, 0))                         # Small loses least ...
        self.assertEqual(g.who(runs, 'cifar10', 'HSM', 'ClusterFedAvg', 'x', 'macro-F1 under attack'), (5, 0, 0))        # ... and keeps least
        self.assertEqual(g.who(runs, 'cifar10', 'HSM', 'HeteroFL', 'x', 'mean', most=True), (0, 0, 5))

    def test_claim_and_forced(self):
        up, down, none = [5, 5.1, 5.2, 4.9, 5], [-5, -5.1, -5.2, -4.9, -5], [1, 1, 1, 1, -1]
        self.assertEqual([g.claim(*q) for q in ((up,), (up, up), (up, none), (none, up), (up, up, down), (up, down, none), ([1, None, 1, 1, 1], up), (down, down, down))],
                         ['yes', 'yes', 'no: percent', '-', 'no: rotation', 'no: percent and rotation', 'collapsed runs', 'yes'])
        same = {('HOMO', 'FedAvg', 'clean'): (50, 60, 70), ('HOMO', 'FedAvg', 'x'): (45, 55, 65)}
        for clean, hit, want in (((50, 60, 70), (40, 50, 60), (True, True)), ((50, 65, 60), (40, 50, 50), (True, False)), ((60, 60, 70), (40, 50, 60), (False, False)), ((50, 60, 70), (46, 40, 50), (True, False))):
            runs = Fake({**same, ('HM', 'HeteroFL', 'clean'): clean, ('HM', 'HeteroFL', 'x'): hit})
            self.assertEqual(g.forced(runs, 'H1 HM - HOM', 'HeteroFL', 'cifar10', 'x', up), want)

    def test_the_whole_report_runs(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(g.main([str(self.path), str(self.ids)]), 0)
        with b.images(self.path) as runs:
            page = g.page(runs)
            for condition in c6.PAIRS:
                self.assertTrue(all(q[3] <= q[1] and q[4] <= q[2] and q[1] + q[2] <= q[0] <= 14 for q in g.tally(runs, condition, [x for x in b.CELLS if not b.targeted(x)]).values()))
        self.assertEqual({q: len(v) - 2 for q, v in page.items()}, {'counts': 4, 'sign HSM': 42, 'others': 26, 'gaps': 36, 'who': 36, 'sharing per size': 18, 'wide': 8})
        for lines in page.values():
            self.assertEqual({q.count('|') for q in lines[1:]}, {lines[0].count('|')})
        self.assertIn('IDS, for the comparison only', said.getvalue())
        with b.images(self.path) as runs:
            lines = g.four(runs, r.Runs(self.ids))
        self.assertEqual((len(lines), sum('31.5' in q for q in lines), sum('5G-NIDD |' in q for q in lines[2:])), (14, 1, 3))
        self.assertEqual(r.DATASETS, ('5g-nidd', 'ton-iot'))


if __name__ == '__main__':
    unittest.main()
