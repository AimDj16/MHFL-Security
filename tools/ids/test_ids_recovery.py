import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_recovery as q  # noqa: E402
import ids_rounds as r  # noqa: E402


class Fake:
    """HS: 20 points until round 96, then 20 minus one point per 8-round block. HSM: 30, stays at 15. HOMO: 1. HSM seed 42 collapsed after 70."""
    def damage(self, d, seed, condition, method, cell, window, **how):
        if condition == 'HSM' and seed == 42 and max(window) > 70:
            return None
        after = max(0, (window[0] - 89) // 8)
        return {'HS': 20 - after, 'HSM': 15 if after else 30, 'HOMO': 1}[condition]

    def level(self, d, seed, condition, method, cell, size, window, by_evasion=None):
        if condition == 'HSM' and seed == 42 and cell != 'clean':
            return None
        return 90 if cell == 'clean' else 2 if (condition, seed, size) == ('HSM', 211, 'large') else 85


class Recovery(unittest.TestCase):
    def test_known_answers(self):
        impact, stop, left, gain = q.phases(Fake(), 'x', 'sign_flip-20', 'm', 'HSM')
        self.assertEqual((impact, stop, left, gain), ([None, 30, 30, 30, 30], [None, 30, 30, 30, 30], [None, 15, 15, 15, 15], [None, 15, 15, 15, 15]))
        self.assertEqual(q.left_share(impact, left), 50)
        self.assertIsNone(q.left_share([1] * 5, [1] * 5))
        need = lambda s, c, limit: q.rounds_needed(Fake(), 'x', s, c, 'm', 'c', limit)
        self.assertEqual(need(211, 'HOMO', 5), 0)
        self.assertEqual(need(211, 'HS', 5), 120)                   # 5 points in block 15 (rounds 209-216), 4 in block 16
        self.assertIsNone(need(211, 'HSM', 5))
        self.assertEqual(need(42, 'HSM', 5), 'coll.')
        self.assertEqual(q.remaining(Fake(), 'x', 'c', 'm', 'HSM', 'HS')[0], None)

    def test_outcomes(self):
        self.assertEqual(q.outcomes(Fake(), ['c'], 'HSM', ['m'], ['x']), (1, 4, 0, 0))
        self.assertEqual(q.outcomes(Fake(), ['c'], 'HS', ['m'], ['x']), (0, 0, 0, 5))

    def test_one_failed_size_is_seen(self):
        x = q.size_models(Fake(), ['c'], ('HSM',), ('FedDF',), ('x',))
        self.assertEqual((len(x), sum(v is None for _, v in x), q.lost(x, 50), q.lost(x, 5)), (15, 3, 1, 12))
        self.assertEqual(q.size_model(Fake(), 'x', 211, 'HSM', 'm', 'c', 'large'), (90, 2, 88, 2))

    def test_windows(self):
        self.assertEqual((q.AFTER[0][0], q.AFTER[-1][-1], len(q.AFTER)), (97, 256, 20))
        self.assertEqual((min(q.RESIDUAL), max(q.RESIDUAL), len(q.WHOLE)), (225, 256, 128))


if __name__ == '__main__':
    unittest.main()
