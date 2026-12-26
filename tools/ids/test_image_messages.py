import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import image_base as b  # noqa: E402
import image_messages as w  # noqa: E402

LOSS = {('HS', 'FedAvg'): 20., ('HOMO', 'FedAvg'): 5., ('HSM', 'ClusterFedAvg'): 40.}


def made_up(cls, last, datasets, gone=()):
    """Clean 80. Attacked: 80 minus LOSS, Small 6 more and Large 6 less, and a little per seed. Halved in the late rounds. GONE: collapsed keys."""
    runs = cls.__new__(cls)
    runs.v = {}
    for d in datasets:
        for i, q in enumerate(r.SEEDS):
            for (k, m), loss in LOSS.items():
                for z, more in (('small', 6.), ('medium', 0.), ('large', -6.)):
                    name = r.SAME[z] if m == 'FedAvg' else m
                    hit = [80 - (loss + more + i * .1) * (1 if n <= 128 else .5) for n in range(last + 1)]
                    stop = 80 if (d, q, k, m) in gone else last
                    runs.v[d, q, k, name, 'clean', z] = last, [80.] * (last + 1), [0.] * (last + 1)
                    runs.v[d, q, k, name, 'sign_flip-20', z] = stop, hit[:stop + 1] + [None] * (last - stop), [0.] * (last + 1)
    return runs


class Messages(unittest.TestCase):
    def setUp(self):
        self.all = w.Four.__new__(w.Four)
        self.all.img = made_up(b.Images, 192, b.DATASETS, {('cifar10', 42, 'HSM', 'ClusterFedAvg')})
        self.all.ids = made_up(r.Runs, 256, r.DATASETS)
        self.all.seven = {(q, k, r.SAME[z] if m == 'FedAvg' else m, cell, z): 50. if cell == 'clean' else 50 - v / 2
                          for q in r.SEEDS for (k, m), v in LOSS.items() for z in r.SIZES for cell in ('clean', 'sign_flip-20')}

    def test_values_and_windows(self):
        for d in ('5g-nidd', 'fashion-mnist'):
            x, y, z = self.all.values(d, 'sign_flip-20', w.HS)
            self.assertTrue(all(abs(v - 15) < 1e-9 for v in x) and all(abs(v - 18.75) < 1e-9 for v in y) and z is None)
            self.assertTrue(all(abs(v - 7.5) < 1e-9 for v in self.all.values(d, 'sign_flip-20', w.HS, 'left')[0]))
            self.assertTrue(all(abs(v) < 1e-9 for v in self.all.values(d, 'sign_flip-20', w.HS, what='gap')[0]))
        self.assertEqual(r.DATASETS, ('5g-nidd', 'ton-iot'))                                   # nothing of the images is left behind

    def test_scores_and_left(self):
        self.assertAlmostEqual(self.all.score('ton-iot', 'sign_flip-20', ('HS', 'FedAvg'))[0], 59.8)
        self.assertEqual(self.all.score('cifar10', 'sign_flip-20', ('HSM', 'ClusterFedAvg'))[1], 4)
        self.assertEqual(self.all.left('ton-iot', ('HSM', 'ClusterFedAvg'), 'sign_flip-20'), (5, 5))
        self.assertEqual(self.all.left('cifar10', ('HSM', 'ClusterFedAvg'), 'sign_flip-20'), (4, 4))
        self.assertEqual(self.all.left('cifar10', ('HOMO', 'FedAvg'), 'sign_flip-20'), (0, 5))
        self.assertEqual(self.all.collapsed('cifar10', ('HSM', 'ClusterFedAvg'), 'sign_flip-20'), 1)

    def test_without_pair(self):
        x, y, _ = self.all.without('sign_flip-20', w.HS)
        self.assertEqual((x, y), ([7.5] * 5, [15.] * 5))
        self.assertEqual(self.all.without('sign_flip-20', w.HS, 'gap')[0], [0.] * 5)

    def test_lines(self):
        got = w.line(self.all, 'a', '5g-nidd', 'sign_flip-20', w.HS)
        self.assertEqual(len(got), 2)
        self.assertIn('without the pair', got[1])
        self.assertIn('**+15.0** [15.0, 15.0] strong', got[0])
        self.assertIn('| yes | 59.8 and 74.8 |', got[0])
        sep = w.H1S['ClusterFedAvg']
        self.assertEqual(w.short(self.all, 'cifar10', 'sign_flip-20', sep), '1 seeds collapsed')
        self.assertIn('n = 4', w.line(self.all, 'a', 'cifar10', 'sign_flip-20', sep)[0])

    def test_tally(self):
        self.assertEqual([round(v, 6) for v in w.tally(self.all, [('sign_flip-20', w.HS)], ('ton-iot', 'cifar10'))], [2, 2, 2, 2, 15., 15.])


if __name__ == '__main__':
    unittest.main()
