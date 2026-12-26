import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import image_attacks as a  # noqa: E402
import image_base as b  # noqa: E402
import image_core as k  # noqa: E402
import image_trust as t  # noqa: E402
from test_image_trust import CLASSES, loss, write  # noqa: E402


class Attacks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = write(Path(folder.name) / 'img-results.zip')
        cls.tables = t.Tables(cls.path)

    def test_works_and_strongest(self):
        with b.images(self.path) as runs:
            x, whole, word = a.works(runs, 'cifar10', ('HM', 'HeteroFL'), 'sign_flip-30')
            self.assertAlmostEqual(x[0], sum(loss(('cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-30'), z) for z in t.SIZES) / 3, 3)
            self.assertEqual((whole, word), (None, 'works'))
            self.assertIsNotNone(a.works(runs, 'cifar10', ('HM', 'FedRolex'), 'sign_flip-30')[1])
            self.assertEqual(a.works(runs, 'cifar10', ('HSM', 'ClusterFedAvg'), 'sign_flip-30')[2], 'collapsed runs')
            self.assertEqual(sum(sum(q.values()) for q in a.tally(runs, 'sign_flip-30').values()), 24)
            n = a.strongest(runs, 'HSM', 'cifar10')
            self.assertEqual(sum(n.values()), 25)
            self.assertGreaterEqual(n['sign_flip-30'], 1)                                        # the collapsed run
            y = a.works(runs, 'cifar10', ('HM', 'HeteroFL'), a.FLIP, macro=True)[0]
            self.assertAlmostEqual(y[0], sum(loss(('cifar10', 42, 'HM', 'HeteroFL', a.FLIP), z) for z in t.SIZES) / 3, 3)

    def test_targeted_flip_and_the_second_value(self):
        key = ('cifar10', 42, 'HM', 'HeteroFL', a.FLIP)
        with b.images(self.path) as runs:
            x = dict(zip(a.NAMES, a.model(runs, self.tables, 'cifar10', 42, ('HM', 'HeteroFL'), 'small')))
            self.assertAlmostEqual(x['rate before'], 5)
            for name in ('rise', 'fall', 'damage'):
                self.assertAlmostEqual(x[name], loss(key, 'small'), 3)
            self.assertAlmostEqual(x['two classes'], .2 * loss(key, 'small'), 3)                 # in the made-up data every class loses the same
            self.assertAlmostEqual(x['two classes'] + x['other eight'], x['damage'], 3)
            y = a.arm_values(runs, self.tables, 'cifar10', ('HM', 'HeteroFL'))
            self.assertAlmostEqual(a.goes(y), 100, 6)
            self.assertIsNone(a.goes({'rise': [4] * 5, 'fall': [4] * 5}))
            terms = k.H1['HSM']['HeteroFL']
            lost = {('cifar10', 42, 'HSM', 'HeteroFL', 'large')}
            z, w = a.contrast(runs, 'cifar10', terms), a.contrast(runs, 'cifar10', terms, lost)
            self.assertEqual(z[1:], w[1:])
            self.assertAlmostEqual(w[0], sum(runs.damage('cifar10', 42, *arm, a.FLIP, sizes=('small', 'medium')) * v for arm, v in terms.items()), 6)
            self.assertEqual((a.touched(lost, 'cifar10', terms), a.touched(lost, 'fashion-mnist', terms)), ([42], []))
            self.assertAlmostEqual(z[2], k.damage(runs, 'cifar10', a.FLIP, terms)[2], 6)
        self.assertEqual([a.quiet({'rise': [12, 12, 6, 30, 9], 'damage': [1, 7, 1, 4, 0]}, q) for q in a.LIMITS], [2, 4, 1, 3])

    def test_share_of_the_source_class(self):
        self.assertAlmostEqual(a.share(self.tables, 'cifar10', 42, 'HOMO'), 30)
        own = [i for i in (0, 1, 2, 10, 11, 12, 25, 26, 27) if 1 in (i % 10, (i + 1) % 10)]                          # automobile is class 1
        self.assertAlmostEqual(a.share(self.tables, 'cifar10', 42, 'HSM'), 100 * len(own) / 6)
        self.assertEqual(a.share(self.tables, 'cifar10', 42, 'HSM', 'large'), 0)
        self.assertEqual(CLASSES['cifar10'][1], t.SOURCE['cifar10'])
        with b.images(self.path) as runs:
            x = a.groups(runs, self.tables, 'cifar10')
            self.assertEqual((len(x), {v[3] for v in x if v[2] == 0}), (15, {0}))
            self.assertEqual(a.empty(self.tables, 'cifar10'), [(q, 'large') for q in r.SEEDS])
            self.assertEqual([a.part_of(v) for v in (0, .4, 12.6)], ['0 %', '0.4 %', '13 %'])
            self.assertEqual(len(a.groups(runs, self.tables, 'cifar10', {('cifar10', 42, 'HSM', 'ClusterFedAvg', 'small')})), 14)
            rise, most, name = a.drift(runs, self.tables, 'cifar10', 42, ('HSM', 'FedDF'), 'large')
            self.assertAlmostEqual(rise, loss(('cifar10', 42, 'HSM', 'FedDF', a.FLIP), 'large'), 3)
            self.assertAlmostEqual(most, rise, 3)                                                                    # every class falls by the same in the made-up data
            self.assertNotIn(name, ('automobile', 'truck'))
        self.assertEqual(a.same_split(self.tables), (0, 0, 0, 0))
        rows = [(q, z, i, i * 2, 0) for q in r.SEEDS for i, z in enumerate(r.SIZES)]
        self.assertEqual((a.order(rows), a.order([(*v[:3], -v[3], 0) for v in rows])), ((5, 5), (0, 0)))
        self.assertEqual((a.correlation([1, 2, 3], [2, 5, 9]), a.correlation([1, 1, 1], [2, 5, 9])), (1, None))

    def test_the_whole_report_runs(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(a.main([str(self.path)]), 0)
        with b.images(self.path) as runs:
            page = a.page(runs, self.tables)
        self.assertEqual({q: len(v) - 2 for q, v in page.items()},
                         {'works': 18, 'tally': 9, 'strongest': 8, 'targeted': 24, 'quiet': 4, 'contrasts': 28, 'share per seed': 10, 'share per group': 10, 'correlation': 13, 'empty groups': 10, 'drift': 11, 'gap': 6})
        for lines in page.values():
            self.assertEqual({q.count('|') for q in lines[1:]}, {lines[0].count('|')})
        self.assertNotIn('boosted', said.getvalue().lower())


if __name__ == '__main__':
    unittest.main()
