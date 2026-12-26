import contextlib
import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_full as f  # noqa: E402
import ids_rounds as r  # noqa: E402
import image_base as b  # noqa: E402
import image_core as k  # noqa: E402
import image_share as h  # noqa: E402
import image_trust as t  # noqa: E402
from test_ids_rounds import write as write_ids  # noqa: E402
from test_image_trust import loss, write  # noqa: E402


class Share(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        cls.path = write(cls.folder / 'img-results.zip')
        write_ids(folder.name)
        cls.ids = cls.folder / 'ids-clients.zip'

    def test_rule_of_two_scales(self):
        up, down, none = [5, 5.1, 5.2, 4.9, 5], [-5, -5.1, -5.2, -4.9, -5], [1, 1, 1, 1, -1]
        self.assertEqual([h.holds(*q) for q in ((up, up), (down, down), (up, down), (down, up), (up, none), (none, up), (none, none), ([1, None, 1, 1, 1], up))],
                         [True, True, False, False, False, False, False, False])
        with b.images(self.path) as runs:
            rows = h.both_scales(runs, b.CELLS)
        self.assertTrue(all(not b.targeted(q[3]) and r.verdict(q[4]) in f.CLEAR for q in rows))
        self.assertIn('H2 HM', {q[0] for q in rows})
        self.assertEqual(len(h.failing(rows)) - 2, sum(not h.holds(q[4], q[5]) for q in rows))
        x = next(q for q in rows if q[:4] == ('H1 HM - HOM', 'HeteroFL', 'cifar10', 'gaussian-30'))
        part = lambda c, m, z, i: loss(('cifar10', 42, c, m, 'gaussian-30'), z) / (60 + 5 * i)
        self.assertAlmostEqual(x[5][0], sum(100 * (part('HM', 'HeteroFL', z, i) - part('HOMO', f'FedAvg-{z.title()}', z, i)) for i, z in enumerate(t.SIZES)) / 3, 3)

    def test_shares_sizes_and_models(self):
        with b.images(self.path) as runs:
            z = h.scores(runs, 'cifar10', 'HS', 'FedAvg', 'sign_flip', ('large',))
            self.assertAlmostEqual(z[0][0], 70)
            self.assertAlmostEqual(z[10][0], 70 - loss(('cifar10', 42, 'HS', 'FedAvg-Large', 'sign_flip-10'), 'large'), 3)
            x = h.grid(runs, 'cifar10', 'HeteroFL', 'sign_flip-10')
            whole = k.damage(runs, 'cifar10', 'sign_flip-10', k.H1['HSM']['HeteroFL'])
            left = h.without_size(runs, 'cifar10', 'HeteroFL', 'sign_flip-10')
            for i in range(5):
                self.assertAlmostEqual(sum(q[i] for q in x.values()) / 3, whole[i], 6)
                self.assertAlmostEqual((x['small'][i] + x['large'][i]) / 2, left['medium'][i], 6)
            rows = list(h.models(runs))
            self.assertEqual(len(rows), 2 * 2 * 3 * 8 * 15)
            self.assertEqual(sum(q[8] is None for q in rows), 3)                          # the three sizes of the collapsed run
            page = h.page(runs)
        self.assertEqual({q: len(v) - 2 for q, v in page.items() if 'sign' in q}, {'share sign_flip': 16, 'steps sign_flip': 32, 'sizes sign_flip': 16, 'HSM - HS sign_flip': 18})
        self.assertEqual((len(page['ten percent']), len(page['twenty points']), len(page['limits'])), (20, 6, 6))
        self.assertIn('1 coll.', '\n'.join(page['share sign_flip']))
        self.assertEqual(h.carried({'small': [1, 2, None], 'medium': [5, 5.1, 5.2, 4.9, 5]}), (7, 7, 1))
        self.assertEqual(h.reached({10: [1, 12, None], 20: [21, 5, 6], 30: [0, 0, 0]}, 10), {10: 2, 20: 1, 30: 0})

    def test_the_whole_report_runs(self):
        said, table = io.StringIO(), self.folder / 'image-share.csv'
        with contextlib.redirect_stdout(said):
            self.assertEqual(h.main([str(self.path), str(self.ids), str(table)]), 0)
        self.assertIn('Two scales, IDS', said.getvalue())
        with table.open(newline='') as q:
            self.assertEqual(len(list(csv.DictReader(q))), 1440)
        self.assertEqual(r.DATASETS, ('5g-nidd', 'ton-iot'))


if __name__ == '__main__':
    unittest.main()
