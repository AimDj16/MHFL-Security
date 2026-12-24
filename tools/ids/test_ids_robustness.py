import unittest

import ids_robustness as r


class Robustness(unittest.TestCase):
    def test_known_values(self):
        v = {}
        for i, seed in enumerate(r.SEEDS):
            for c, m, loss in (('HS', 'FedAvg', 5), ('HSM', 'HeteroFL', 20 + i)):
                for size in r.SIZES:
                    name = r.SAME[size] if m == 'FedAvg' else m
                    v['x', seed, c, name, 'clean', size] = dict(macro_f1_impact=90, evasion_impact=0)
                    v['x', seed, c, name, 'sign_flip-20', size] = dict(macro_f1_impact=90 - loss, evasion_impact=0)
        terms = [(1, 'HSM', 'HeteroFL'), (-1, 'HS', 'FedAvg')]
        x = r.combine(v, 'x', 'sign_flip-20', terms)
        self.assertEqual(x, [15, 16, 17, 18, 19])
        self.assertIn('CLEAR, 5/5', r.text(x))
        del v['x', 42, 'HSM', 'HeteroFL', 'sign_flip-20', 'small']
        self.assertIn('4 seeds only', r.text(r.combine(v, 'x', 'sign_flip-20', terms)))
        self.assertIn('no clear', r.text([-1, 2, 3, 4, 5]))
        self.assertEqual((r.needed([15, 16, 17, 18, 19]), r.blocking([15, 16, -1, 18, 19])), ([], [307]))
        self.assertEqual(r.needed([1.1, 2.1, .1, 2.1, .5]), [42, 211, 509, 701])      # only 307 can be left out
        self.assertEqual(len(r.contrasts()), 14)


if __name__ == '__main__':
    unittest.main()
