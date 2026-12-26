import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_lost as lost  # noqa: E402
import ids_rounds as r  # noqa: E402
import image_base as b  # noqa: E402
import image_trust as t  # noqa: E402
import image_who as w  # noqa: E402
from test_image_trust import loss, write  # noqa: E402


class Who(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = write(Path(folder.name) / 'img-results.zip')
        cls.tables = t.Tables(cls.path)
        cls.data = w.Images(cls.tables)

    def test_small_minus_large(self):
        with b.images(self.path) as runs:
            x, y, whole = w.small_large(runs, 'cifar10', ('HM', 'HeteroFL'), 'sign_flip-20')
            self.assertAlmostEqual(x[0], -2, 3)                                                   # in the made-up data Large loses 2 points more than Small
            low = loss(('cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-20'), 'small')
            self.assertAlmostEqual(y[0], 100 * (low / 60 - (low + 2) / 70), 2)
            self.assertIsNone(whole)
            self.assertIsNotNone(w.small_large(runs, 'cifar10', ('HM', 'FedRolex'), 'sign_flip-20')[2])
            self.assertIsNone(w.small_large(runs, 'cifar10', ('HM', 'HeteroFL'), 'label_targeted-30')[1])
            self.assertAlmostEqual(w.gap(runs, 'cifar10', ('HM', 'HeteroFL'), 'sign_flip-20')[0], 2, 3)
        up, down, none = [5, 5.1, 5.2, 4.9, 5], [-5, -5.1, -5.2, -4.9, -5], [1, 1, 1, 1, -1]
        self.assertEqual([w.verdict(*q) for q in ((up, up, None), (down, down, None), (up, none, None), (none, up, None), (up, up, down), ([1, None, 1, 1, 1], up, None))],
                         ['small', 'large', 'one scale', '-', 'one scale', 'collapsed runs'])

    def test_the_data_of_the_groups(self):
        # every client has two classes with 675 rows. Small: clients 0 to 9 hold classes i and i + 1; attackers at 30 %: clients 0, 1, 2
        self.assertEqual(w.equal_rows(self.data, 'cifar10'), {10: {10.0}, 20: {20.0}, 30: {30.0}})
        own, n = w.ownership(self.data, 'cifar10', 42, 'small', 30)                               # classes 1 and 2 completely, 0 and 3 half
        self.assertAlmostEqual(own, (50 + 100 + 100 + 50) / 10)
        self.assertEqual(n, 2)
        self.assertEqual(w.ownership(self.data, 'cifar10', 42, 'small', 10), (10, 0))
        low, high, inside = w.room(self.data, 'cifar10', 10)
        self.assertEqual((low, high, inside), (10, 10, 0))                                        # every client holds half of two classes in its group
        with b.images(self.path) as runs:
            x = w.groups(runs, self.data, 'cifar10', 'sign_flip-10')
            self.assertEqual((len(x), {v['size'] for v in x}), (15, set(r.SIZES)))
            self.assertAlmostEqual(x[0]['points'], loss(('cifar10', 42, 'HSM', 'ClusterFedAvg', 'sign_flip-10'), 'small'), 3)
            self.assertEqual(len(w.groups(runs, self.data, 'cifar10', 'sign_flip-30')), 12)      # one collapsed run

    def test_follows_and_the_rule(self):
        rows = [dict(seed=q, size=z, ownership=i, points=2 * i, percent=-i, left=9 - i, tie=1) for q in r.SEEDS for i, z in enumerate(r.SIZES)]
        self.assertEqual((w.follows(rows, 'ownership'), w.follows(rows, 'ownership', 'percent'), w.follows(rows, 'ownership', 'left')), ((5, 5), (0, 5), (5, 5)))
        self.assertAlmostEqual(w.follows(rows, 'tie')[0], 5 / 3)
        self.assertEqual((w.inside(rows, 'ownership'), w.inside(rows, 'tie')), ([1] * 5, [None] * 5))
        self.assertEqual(w.follows(rows[:-1], 'ownership'), (4, 4))
        other = [{**v, 'points': v['points'] * (1 if v['seed'] < 400 else -1)} for v in rows]
        self.assertEqual((w.agree(rows, other), w.agree(rows, other[:-1]), w.agree(rows, other, 'left')), ((3, 5), (3, 4), (5, 5)))
        self.assertEqual((w.shown({1: 5, 2: 4}), w.shown({1: 5, 2: 3})), (True, False))

    def test_lost_classes_use_the_ids_code(self):
        x = lost.records(self.data, 'cifar10', 'HSM', 'ClusterFedAvg', 'sign_flip-20', 42)
        self.assertEqual((len(x), any(q['rare'] for q in x)), (30, False))
        own = {(q['size'], q['name']): q['owned'] for q in x}
        self.assertEqual(sum(v for (z, _), v in own.items() if z == 'small'), 1)                  # at 20 % clients 0 and 1 hold class 1 completely
        self.assertIsNone(lost.records(self.data, 'cifar10', 'HSM', 'ClusterFedAvg', 'sign_flip-30', 701))
        self.assertEqual(lost.lost(self.data, 'cifar10', 'HM', 'ClusterFedAvg', 'sign_flip-20')[0], 0)

    def test_the_whole_report_runs(self):
        said = io.StringIO()
        with b.images(self.path) as runs, contextlib.redirect_stdout(said):
            fake = w.Images(self.tables)                                                         # the image data stand in for IDS under its names
            for x in (fake.table, fake.count):
                for key in list(x):
                    x[('5g-nidd' if key[0] == 'cifar10' else 'ton-iot', *key[1:])] = x[key]
            old = b.Images(self.path)
            old.v = {('5g-nidd' if key[0] == 'cifar10' else 'ton-iot', *key[1:]): v for key, v in old.v.items()}
            page = w.page(runs, self.tables, old, fake)
        self.assertEqual(len(page.pop('claims')) - 2, sum(line.count('**') // 2 for line in page['small minus large']))
        self.assertEqual({q: len(v) - 2 for q, v in page.items()},
                         {'small minus large': 16, 'size counts': 5, 'gap': 14, 'worst': 36, 'group test': 42, 'group test IDS': 42, 'groups sign_flip-10': 10, 'groups label_random-30': 10,
                          'rule': 5, 'agree': 7, 'room': 3, 'ownership': 3, 'lost': 14, 'ownership effect': 28, 'everywhere': 14})
        for name, lines in page.items():
            self.assertEqual({q.count('|') for q in lines[1:]}, {lines[0].count('|')}, name)
        self.assertEqual(r.DATASETS, ('5g-nidd', 'ton-iot'))


if __name__ == '__main__':
    unittest.main()
