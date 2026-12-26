import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_full as f  # noqa: E402
import image_base as b  # noqa: E402
import image_clean as c  # noqa: E402
import image_trust as t  # noqa: E402
from test_image_trust import loss, write  # noqa: E402


def change(name, lines):
    """One clean model that calls 60 % of the source class the target, and one that never recognises a class."""
    key = ['cifar10', 307, 'HS', 'FedAvg-Small', 'clean', 'small']
    if name == 'img-rounds.csv':
        line = next(q for q in lines if q[:6] == key)
        line[7 + 193:7 + 2 * 193] = [60.] * 193
    if name == 'img-classes.csv':
        line = next(q for q in lines if q[:8] == [*key, 'impact', 'truck'])
        line[8:] = [0., 0.]


class Clean(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = write(Path(folder.name) / 'img-results.zip', change)
        lines = ['dataset,seed,condition,method,round,phase,size,macro_f1,used']
        for d in b.DATASETS:
            for q in t.SEEDS:
                for k in ('HM', 'HSM'):
                    for n in (96, 192):
                        for z in t.SIZES:
                            lines += [f'{d},{q},{k},FedRolex,{n},{p},{z},{30 + p},{p == n % 64}' for p in range(64)]
        with ZipFile(cls.path, 'a') as z:
            z.writestr('img-positions.csv', '\n'.join(lines))
        cls.tables = t.Tables(cls.path)

    def test_clean_cost_weak_and_unstable(self):
        with b.images(self.path) as runs:
            cost = dict(c.COST)
            for name, want in (('HS - HOM', 0), ('HSM FedRolex - HS', -35 / 3), ('both kinds, FedRolex', -35 / 3), ('HM FedDF - ClusterFedAvg', 0)):
                for v in c.cost(runs, 'cifar10', cost[name]):
                    self.assertAlmostEqual(v, want, 9)
            self.assertAlmostEqual(c.cost(runs, 'cifar10', cost['HSM FedRolex - HS'], sizes=('small',))[0], -35)
            self.assertEqual(c.word([-5, -5.1, -5.2, -4.9, -5]), 'LOWER')
            self.assertEqual(set(c.weak(runs)), {(d, 'HSM', 'FedRolex', 'small') for d in b.DATASETS})
            self.assertEqual(c.unstable(runs), [('cifar10', 307, 'HS', 'FedAvg', 'small', 60.)])
        got = c.without_weak(self.tables)
        self.assertEqual({(q[0], q[3], q[4]) for q in got}, {(k, 'FedRolex', ('medium', 'large')) for k in ('H1, HSM', 'Both kinds')})
        self.assertEqual(len(got), 2 * 2 * 8)

    def test_classes_and_positions(self):
        x = c.by_class(self.tables, 'cifar10', 'HS', 'FedAvg')
        self.assertAlmostEqual(x['truck'][2], (0 + 65 + 70) / 3)
        self.assertAlmostEqual(x['truck'][0], 65)
        self.assertEqual(c.never(self.tables), [(('cifar10', 307, 'HS', 'FedAvg-Small', 'small'), 'truck')])
        values, used = c.positions(self.path)['cifar10', 42, 'HM', 96, 'small']
        self.assertEqual((len(values), max(values), used), (64, 93, 62))

    def test_under_attack_and_the_fedrolex_rule(self):
        with b.images(self.path) as runs:
            key = 'cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-30'
            low, high = c.spread(runs, 'cifar10', 'HM', 'HeteroFL', 'sign_flip-30')
            each = [[60 + 5 * i - loss((*key[:1], q, *key[2:]), z) for i, z in enumerate(t.SIZES)] for q in t.SEEDS]
            self.assertAlmostEqual(low, sum(map(min, each)) / 5, 3)
            self.assertAlmostEqual(high, sum(map(max, each)) / 5, 3)
            self.assertEqual(c.spread(runs, 'cifar10', 'HSM', 'ClusterFedAvg', 'sign_flip-30')[0] > 0, True)      # the collapsed seed is left out
            x = c.rolex(runs, 'cifar10', 'HM', 'HeteroFL', 'gaussian-30')
            for damage, left in x.values():                                              # same clean score, so what is lost more is missing later
                self.assertAlmostEqual(damage[0], -left[0], 6)
            self.assertEqual(len(c.rule(runs)), 48)
            before, damage, left = c.split(runs, 'cifar10', 'FedRolex', 'gaussian-30')
            self.assertAlmostEqual(before[0], -35 / 3)
            self.assertAlmostEqual(before[0] - damage[0], left[0], 6)
            place = c.positions(self.path)
            key = 'cifar10', 42, 'HM', 96, 'small'
            want = max(abs(30 + n % 64 - (60 + 5 * i - (35 if k == 'HSM' and i == 0 else 0))) for n in (96, 192) for i in range(3) for k in ('HM', 'HSM'))
            self.assertAlmostEqual(c.placed(runs, place), want)
            self.assertAlmostEqual(c.placed(runs, {key: ([60.], 60.)}), 0)
            page = c.page(runs, self.tables)
            self.assertEqual({k: len(v) for k, v in page.items() if k != 'weak'}, {'clean': 14, **{f'{k} {d}': n for d in b.DATASETS for k, n in (('cost', 22), ('classes', 12), ('scores', 14))}})
            self.assertIn('1 coll.', next(q for q in page['scores cifar10'] if q.startswith('| HSM ClusterFedAvg')))
            self.assertIn('25.0 (25.0)*', next(q for q in page['clean'] if q.startswith('| HSM FedRolex')))
        up, down, none = [5, 5.1, 5.2, 4.9, 5], [-5, -5.1, -5.2, -4.9, -5], [1, 1, 1, 1, -1]
        self.assertEqual([c.carries(*q) for q in ((up, up), (up, down), (up, none), (none, up), (none, none), (down, down))], [True, False, False, False, False, True])

    def test_the_whole_report_runs(self):
        said = io.StringIO()
        equal = mock.patch.object(c.s, 'relation', lambda *a: [[0.] * 5] * 2)              # the made-up clean models are all equal, so no ranks
        with equal, contextlib.redirect_stdout(said):
            self.assertEqual(c.main([str(self.path)]), 0)
        self.assertIn('B1 clean models that never recognise a class in rounds 65-96: 1 models, 1 cases', said.getvalue())
        self.assertIn('1 collapsed', said.getvalue())
        self.assertEqual(f.CELLS[0], 'sign_flip-30')
        self.assertIn('label_toward_benign-30', f.CELLS)                                  # the IDS settings are back


if __name__ == '__main__':
    unittest.main()
