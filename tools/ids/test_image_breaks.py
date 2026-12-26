import contextlib
import csv
import io
import math
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import image_analysis as raw  # noqa: E402
import image_base as b  # noqa: E402
import image_breaks as w  # noqa: E402
import image_trust as t  # noqa: E402
from test_image_trust import STOPPED, loss, write  # noqa: E402

FEDDF = ('cifar10', 42, 'HSM', 'FedDF', w.CELL)


def blow_up(path):
    """In the made-up data every model has length 1. Here the collapsed run grows: Large from round 60, Medium from round 70. FedDF in seed 42 grows to 100 and lives."""
    with ZipFile(path) as z:
        files = {n: z.read(n).decode() for n in z.namelist()}
    lines = list(csv.reader(io.StringIO(files['img-rounds.csv'])))
    at = lines[0].index('norm_000')
    for q in lines[1:]:
        key = q[0], int(q[1]), *q[2:5]
        for size, start in (('large', 60), ('medium', 70)):
            if key == STOPPED and q[5] == size:
                for i in range(start, int(q[6]) + 1):
                    q[at + i] = str(10. ** (i - start + 2))
        if key == FEDDF and q[5] == 'small':
            for i in range(50, 193):
                q[at + i] = '100'
    said = io.StringIO()
    csv.writer(said, lineterminator='\n').writerows(lines)
    files['img-rounds.csv'] = said.getvalue()
    with ZipFile(path, 'w') as z:
        for n, v in files.items():
            z.writestr(n, v)
    return path


class Breaks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = blow_up(write(Path(folder.name) / 'img-results.zip'))
        cls.data, cls.tables = raw.Runs(cls.path), t.Tables(cls.path)

    def test_first_size_and_spread(self):
        self.assertEqual([w.since(x, 10) for x in ([], [1, 11, 12], [1, 11, 1, 12, 13], [11, 12], [11, 1], [1, 1])], [None, 2, 4, 1, None, None])
        self.assertEqual(w.stopped(self.data), [STOPPED])
        found = w.explode(self.data, STOPPED)
        self.assertEqual((found, w.first(found), w.first({}), w.first({'small': 3, 'large': 3})), ({'large': 60, 'medium': 70}, ['large'], [], ['small', 'large']))
        self.assertEqual(w.explode(self.data, STOPPED, 10 ** 12), {'large': 71})
        self.assertAlmostEqual(math.log10(w.final(self.data, STOPPED)), 21)                      # round 79 is the last one
        self.assertEqual(w.lived(self.data, FEDDF), 100)

    def test_pairs(self):
        x, at, when = w.faster(self.data, 'cifar10', 'FedDF')
        self.assertEqual(at, [96, 96, 96, 96, 79])
        self.assertAlmostEqual(x[0], 2)
        self.assertAlmostEqual(x[4], -21)
        self.assertEqual((when[0], when[4]), ((50, None), (None, 60)))

    def test_push(self):
        # every client holds 675 rows of two classes, i and i + 1. Attackers at 30 %: clients 0, 1 and 2 in Small. They hold classes 1 and 2 alone (1,350 rows of 13,500)
        x = w.push(self.tables.held, 'cifar10', 42, 'small')
        self.assertAlmostEqual(x[0], 10)
        self.assertEqual(x[2], 100)
        self.assertLess(w.push(self.tables.held, 'cifar10', 42, None)[0], 10)
        rows, i = w.wider(self.data, self.tables.held, 'cifar10')
        self.assertEqual((len(rows), i), (15, 79))
        self.assertAlmostEqual(max(rows, key=lambda v: v[3])[3], 21)

    def test_splits_and_growth(self):
        rows = self.tables.held
        self.assertEqual((len(w.held(rows, 'cifar10', 42)), sum(map(sum, w.held(rows, 'cifar10', 42)))), (10, 40500))
        self.assertAlmostEqual(w.alike((rows, 'cifar10'), (rows, 'fashion-mnist'), 42, 211), 1)
        self.assertEqual(w.marks(rows, 'cifar10', 42)[1], ('small', 20))
        with b.images(self.path) as runs, w.late.windows():
            x = w.bins(self.data, runs, 'cifar10', (('HSM', 'FedDF'),))
            self.assertEqual({k: len(v) for k, v in x.items()}, {'below 5': 44, '5 to 10': 0, '10 to 30': 0, '30 and more': 1})

    def test_low_and_high(self):
        with b.images(self.path) as runs:
            low, high = (w.k.damage(runs, 'cifar10', w.CELL, {('HSM', 'ClusterFedAvg'): 1}, fill=v)[4] for v in ('low', 'high'))
            size = [loss(STOPPED, z) for z in r.SIZES]
            self.assertAlmostEqual(low, sum(size) / 3, 2)                                         # the last score is carried forward
            clean = [60, 65, 70]
            self.assertAlmostEqual(high, sum((15 * v + 17 * c) / 32 for v, c in zip(size, clean)) / 3, 2)     # rounds 65-79 measured, 80-96 zero
        self.assertIn('undecided', w.both([[-1, -1.1, -1, -1, -1], [1, 1.1, 1, 1, 1]]))
        self.assertNotIn('undecided', w.both([[2, 1.1, 1, 1, 1], [1, 1.1, 1, 1, 1]]))

    def test_the_whole_report_runs(self):
        with b.images(self.path) as runs, contextlib.redirect_stdout(io.StringIO()):
            other = {('ton-iot' if k[0] == 'cifar10' else '5g-nidd', *k[1:]): v for k, v in self.tables.held.items()}
            page = w.page(self.data, runs, self.tables, other)
        self.assertEqual({k: len(v) - 2 for k, v in page.items() if k != 'prediction'},
                         {'where': 16, 'rounds': 10, 'grown': 32, 'first': 1, 'spread': 6, 'push': 5, 'outcome': 5, 'wider': 6, 'groups cifar10': 5, 'groups fashion-mnist': 5, 'levels low and high': 2,
                          'sizes low and high': 2, 'contrasts low and high': 12, 'others low and high': 3, 'pairs': 2, 'faster': 4, 'length': 10, 'survived': 5, 'stop length': 2, 'splits': 6, 'push of four': 5, 'growth and recovery': 6})
        self.assertIn('| 150 | 1.00 |', page['splits'][2])
        for name, lines in page.items():
            if name != 'prediction':
                self.assertEqual({v.count('|') for v in lines[1:]}, {lines[0].count('|')}, name)
        self.assertIn('"what_would_refute_it"', '\n'.join(page['prediction']))


if __name__ == '__main__':
    unittest.main()
