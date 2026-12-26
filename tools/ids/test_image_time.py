import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_onset as o  # noqa: E402
import ids_recovery as q  # noqa: E402
import ids_rounds as r  # noqa: E402
import image_base as b  # noqa: E402
import image_time as w  # noqa: E402
from test_image_trust import loss, write  # noqa: E402

ARM = ('HM', 'HeteroFL')


class Time(unittest.TestCase):
    """In the made-up data the damage is constant in rounds 1-96 and half of it is left afterwards."""
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = write(Path(folder.name) / 'img-results.zip')

    def test_windows_are_put_back(self):
        before = q.RESIDUAL, q.WHOLE, q.AFTER
        with w.windows():
            self.assertEqual((q.RESIDUAL, q.WHOLE, q.AFTER[0], q.AFTER[-1], len(q.AFTER)), (range(161, 193), range(129, 193), range(97, 105), range(185, 193), 12))
        self.assertEqual(before, (q.RESIDUAL, q.WHOLE, q.AFTER))
        self.assertEqual(q.RESIDUAL, range(225, 257))

    def test_phases_and_growth(self):
        with b.images(self.path) as runs, w.windows():
            x = [loss(('cifar10', 42, *ARM, 'sign_flip-20'), z) for z in r.SIZES]
            impact, stop, left, back = w.phases(runs, 'cifar10', ARM, 'sign_flip-20')
            mean = sum(x) / 3
            for got, want in zip((impact, stop, left, back), (mean, mean, mean / 2, mean / 2)):
                self.assertAlmostEqual(got[0], want, 2)
            self.assertAlmostEqual(w.phases(runs, 'cifar10', ARM, 'sign_flip-20', True, ('small',))[2][0], 100 * x[0] / 2 / 60, 2)      # clean score 60 in the same rounds
            for part in w.phases(runs, 'cifar10', w.ALONE, 'sign_flip-30'):
                self.assertEqual([v is None for v in part], [False] * 4 + [True])                 # one collapsed run
            got = w.growth(runs, 'cifar10', 'sign_flip-20', 'HeteroFL', 'HM')
            self.assertAlmostEqual(got[3][0][0], 0, 2)
            self.assertEqual((len(got), got[0][2], w.growth(runs, 'cifar10', 'label_targeted-30', 'HeteroFL', 'HM')[0][1]), (4, 'yes', None))
            self.assertEqual(w.message(runs, 'cifar10', 'sign_flip-20')[1], False)               # no growth in the made-up data
            for v, u in zip(w.early_clean(runs, 'cifar10', ARM, 'sign_flip-20'), left):
                self.assertAlmostEqual(v, u, 2)                                                   # the made-up clean model does not learn

    def test_outcomes(self):
        self.assertEqual([w.outcome(*v) for v in ((None, 1), (1, None), (4.9, 4), (5, 4.9), (30, 5), (30, 9.9), (30, 10), (3, 12), (3, -8))],
                         [None, None, 'not hit', 'recovered', 'partly', 'partly', 'not recovered', 'not recovered', 'not hit'])
        self.assertEqual(w.count(['recovered', 'partly', None, 'not hit', 'recovered']), '2 / 1 / 0; not hit 1; collapsed 1')
        with b.images(self.path) as runs, w.windows():
            x = w.fully(runs, 'cifar10', w.ALONE, 'sign_flip-30')
            self.assertIsNone(x[4])
            for i, s in enumerate(r.SEEDS[:4]):
                size = [loss(('cifar10', s, *w.ALONE, 'sign_flip-30'), z) for z in r.SIZES]
                if min(size) >= 10:
                    self.assertFalse(x[i])
            self.assertEqual(set(w.fully(runs, 'cifar10', ARM, 'label_targeted-30')) <= {True, False, 'not hit'}, True)

    def test_contrast_of_what_is_left(self):
        with b.images(self.path) as runs, w.windows():
            x, y, whole, word = w.left_contrast(runs, 'cifar10', 'sign_flip-20', 'HM', 'FedDF', 'HM', 'ClusterFedAvg')
            want = [sum(loss(('cifar10', s, 'HM', m, 'sign_flip-20'), z) * sign for z in r.SIZES for m, sign in (('FedDF', 1), ('ClusterFedAvg', -1))) / 6 for s in r.SEEDS]
            for u, v in zip(x, want):
                self.assertAlmostEqual(u, v, 2)
            self.assertIsNone(whole)
            self.assertIsNotNone(w.left_contrast(runs, 'cifar10', 'sign_flip-20', 'HM', 'FedRolex', 'HOMO', 'FedAvg')[2])

    def test_fate(self):
        with b.images(self.path) as runs, w.windows():
            x = w.fate(runs, 'cifar10', w.ALONE, ('sign_flip-30',))
            self.assertEqual((sum(map(len, x.values())), list(x)), (12, list(w.BINS)))            # one run of five collapsed
            self.assertEqual(w.fate(runs, 'cifar10', w.ALONE, ('sign_flip-30',), range(96, 97)), x)       # constant damage: every window gives the same
            self.assertEqual(len(x[20, 101]), 12)                                                 # the made-up models keep 40 % and more
            y = w.fate(runs, 'cifar10', ('HSM', 'FedRolex'), ('sign_flip-30',))                    # Small starts at 25 % and falls below 20 %
            low = [loss(('cifar10', s, 'HSM', 'FedRolex', 'sign_flip-30'), 'small') for s in r.SEEDS]
            self.assertAlmostEqual(sum(y[10, 20]), sum(v / 2 for v in low if 10 <= 25 - v < 20), 2)

    def test_the_whole_report_runs(self):
        with b.images(self.path) as runs, w.windows(), contextlib.redirect_stdout(io.StringIO()):
            page = w.page(runs)
        self.assertEqual({k: len(v) - 2 for k, v in page.items()},
                         {'clean': 24, 'level': 16, 'level in percent': 14, 'growth sign flip': 30, 'growth others': 30, 'message': 6, 'onset 10': 10, 'onset 5': 10, 'onset 20': 10, 'own score': 12,
                          'sizes over time': 12, 'left sign flip': 72, 'left all': 16, 'outcomes in points': 16, 'outcomes in percent': 14, 'fully recovered': 16, 'sizes left': 36, 'size models': 18,
                          'left contrasts': 66, 'left claims': 11, 'separation per size': 6, 'similar damage': 8, 'time 5': 10, 'time 2': 10, 'time 10': 10, 'same rounds': 4, 'like with like': 12, 'ten left': 16, 'fate': 12, 'fate check': 6, 'course after the stop': 10})
        for name, lines in page.items():
            self.assertEqual({v.count('|') for v in lines[1:]}, {lines[0].count('|')}, name)
        self.assertEqual((r.DATASETS, q.RESIDUAL), (('5g-nidd', 'ton-iot'), range(225, 257)))
        self.assertEqual(o.THIRDS[0], range(1, 33))


if __name__ == '__main__':
    unittest.main()
