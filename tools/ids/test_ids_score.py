import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import ids_score as s  # noqa: E402
from test_ids_rounds import write  # noqa: E402


class Score(unittest.TestCase):
    def test_three_values_and_relation(self):
        with tempfile.TemporaryDirectory() as t:
            runs = r.Runs(write(t, stop=(('ton-iot', 42, 'HSM', 'HeteroFL', 'sign_flip-30'), 80)))
        for cell, want in (('sign_flip-30', (80, 10, 70)), ('label_toward_benign-30', (90, 10, 80))):
            for x, w in zip(s.three(runs, '5g-nidd', 'HS', 'FedAvg', cell), want):
                self.assertAlmostEqual(x[0], w)
        clean, damage, left = s.three(runs, 'ton-iot', 'HSM', 'HeteroFL', 'sign_flip-30')
        self.assertEqual((clean[0], damage[0], left[0]), (50, None, None))
        clean, damage, left = s.difference(runs, 'ton-iot', 'HSM', 'sign_flip-30', 'HeteroFL', 'ClusterFedAvg')
        self.assertIsNone(damage[0])
        self.assertAlmostEqual(clean[1] - damage[1], left[1])
        self.assertEqual(s.ranks([3, 1, 1]), [2, .5, .5])
        fake = {'a': (90, 50), 'b': (70, 40), 'c': (50, 30)}
        with mock.patch.object(s, 'METHODS', tuple(fake)), \
                mock.patch.object(s, 'score', lambda runs, d, seed, c, m, cell, *a, **k: fake[m][cell != 'clean']):
            damage, left = s.relation(None, 'x', 'HSM', 'sign_flip-30')
        self.assertAlmostEqual(damage[0], 1)                        # the weaker model loses less ...
        self.assertAlmostEqual(left[0], 1)                          # ... and still ends lower

    def test_false_alarms(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'ids-deep.zip'
            line = '5g-nidd,{},HS,FedAvg-{},clean,{},{},{}\n'
            with zipfile.ZipFile(p, 'w') as z:
                z.writestr('ids-classes.csv', 'dataset,seed,condition,method,cell,size,class,recall\n' + ''.join(
                    line.format(q, k.title(), k, name, v) for q in (42, 211) for k in r.SIZES[:3 if q == 42 else 2]
                    for name, v in (('Benign', 90), ('UDPFlood', 10))))
            table = s.alarms(p)
        self.assertEqual(len(table), 5)
        with mock.patch.object(s, 'score', lambda *a, **k: 50):
            x = s.measures(None, table, '5g-nidd', 'HS', 'FedAvg', 'clean')
        self.assertEqual(x['false alarms'], [10, None, None, None, None])

    def test_wins(self):
        base = {'HeteroFL': 50, 'FedRolex': 40, 'ClusterFedAvg': 50, 'FedDF': 60, 'DCFL-S4': 50}
        fake = lambda runs, table, d, c, m, cell: {'macro-F1': [base[m] + (i if m == 'FedDF' else 0) for i in range(5)]}
        with mock.patch.object(s, 'measures', fake):
            self.assertEqual(s.wins(None, None, 'x', 'HM', 'FedDF', ['a'])['MORE'], 4)
            self.assertEqual(s.wins(None, None, 'x', 'HM', 'FedRolex', ['a'])['LESS'], 4)


if __name__ == '__main__':
    unittest.main()
