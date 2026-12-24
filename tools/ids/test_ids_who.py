import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import ids_who as w  # noqa: E402


class Who(unittest.TestCase):
    def test_only_data(self):
        x = {z: {1: 0, 2: 10} for z in r.SIZES}
        self.assertEqual(w.crossed(x), (0, 10))
        self.assertEqual([round(v) for v in w.parts(x)], [100, 0, 0])

    def test_only_size(self):
        x = {'small': {1: 0, 2: 0}, 'medium': {1: 3, 2: 3}, 'large': {1: 6, 2: 6}}
        self.assertEqual(w.crossed(x), (4, 0))
        self.assertEqual([round(v) for v in w.parts(x)], [0, 100, 0])

    def test_one_size_per_client(self):
        self.assertEqual(w.nested({'small': {1: 0, 2: 2}, 'medium': {3: 10, 4: 12}, 'large': {5: 10, 6: 12}})[0], 2)

    def test_prediction_and_collapse(self):
        c = w.Clients.__new__(w.Clients)
        k = ('ton-iot', 42, 'HSM', 'FedDF')
        c.accuracy = {(*k, cell, z): {i: v} for i, z in enumerate(r.SIZES) for cell, v in (('clean', 90), ('hit', 50))}
        c.recall = {(*k, cell, z): {'normal': 100, 'ddos': v} for z in r.SIZES for cell, v in (('clean', 80), ('hit', 0))}
        c.share = {('ton-iot', 42, 'non-IID', i): {'normal': 50, 'ddos': 50, 'xss': 0} for i in range(3)}
        guess = c.predicted(*k, 'hit')
        self.assertEqual(guess['small'], {0: 40, 1: 40, 2: 40})
        self.assertEqual(w.error(c.damage(*k, 'hit'), guess), 0)
        self.assertIsNone(c.damage(*k, 'other'))


if __name__ == '__main__':
    unittest.main()
