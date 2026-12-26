import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_pair as p  # noqa: E402

NAMES = ['Benign', 'UDPFlood', 'A', 'B']


def rows(level):
    """level(seed, condition, method, cell, size, class) gives recall and precision."""
    out = []
    for seed in p.SEEDS:
        for c, m in (('HOMO', 'FedAvg'), ('HS', 'FedAvg'), ('HSM', 'ClusterFedAvg')):
            for size in p.SIZES:
                for cell in ('clean', 'sign_flip-20'):
                    for name in NAMES:
                        x = level(seed, c, m, cell, size, name)
                        out.append({'dataset': '5g-nidd', 'seed': seed, 'condition': c, 'method': p.SAME[size] if m == 'FedAvg' else m, 'cell': cell,
                                    'size': size, 'class': name, 'recall': x, 'precision': x})
    return out


class Pair(unittest.TestCase):
    def test_pair_is_left_out_and_nothing_else(self):
        # In HS the attack costs 40 points in the pair and 10 in the other classes; in HSM 20 more for Large only.
        def level(seed, c, m, cell, size, name):
            if cell == 'clean' or c == 'HOMO':
                return 90
            return 90 - (40 if name in p.PAIR else 10) - (20 if c == 'HSM' and size == 'large' else 0)
        t = rows(level)
        nine, seven = p.scores(t), p.scores(t, p.PAIR)
        self.assertEqual([round(v, 6) for v in p.contrast(nine, 'sign_flip-20', p.DATA['HS - HOM'])], [25] * 5)
        self.assertEqual([round(v, 6) for v in p.contrast(seven, 'sign_flip-20', p.DATA['HS - HOM'])], [10] * 5)
        self.assertEqual([round(v, 6) for v in p.gap(seven, 'sign_flip-20')], [20] * 5)
        self.assertEqual(p.contrast(seven, 'sign_flip-30', p.DATA['HS - HOM']), [None] * 5)

    def test_report_names_what_changes(self):
        t = rows(lambda seed, c, m, cell, size, name: 90 if cell == 'clean' or c == 'HOMO' or name not in p.PAIR else 50 + seed % 7)
        page = p.report(p.scores(t), t)
        self.assertIn('no longer clear', page)
        self.assertIn('differs from the registered one by at most 0.0 points in a contrast', page)


if __name__ == '__main__':
    unittest.main()
