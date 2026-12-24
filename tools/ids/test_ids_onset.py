import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_onset as o  # noqa: E402
import ids_rounds as r  # noqa: E402


class Fake:
    """Damage in HS is 12 in every round, in HSM it is the round number, in HOMO 0. One HSM seed collapsed."""
    def damage(self, d, seed, condition, method, cell, window, **how):
        if condition == 'HSM' and seed == 42:
            return None
        return {'HS': 12, 'HOMO': 0}.get(condition, sum(window) / len(window))

    def level(self, d, seed, condition, method, cell, size, window, by_evasion=None):
        return None if seed == 42 else 100 - sum(window) / len(window)


class Onset(unittest.TestCase):
    def test_blocks_growth_onset(self):
        x = o.blocks(Fake(), 'x', 'sign_flip-20', 'ClusterFedAvg', 'HSM', 'HS')
        self.assertEqual([q[1] for q in x], [4.5, 36.5, 68.5, 64])
        self.assertIsNone(x[3][0])
        at = lambda s, c, limit: o.onset(Fake(), 'x', s, c, 'm', 'c', limit)
        self.assertEqual((at(211, 'HS', 10), at(211, 'HS', 20), at(211, 'HSM', 10), at(42, 'HSM', 10)), (1, None, 9, 'coll.'))
        self.assertEqual(o.learning(Fake(), 'x', 'HSM', 'm', 'c'), [None, -32, -32, -32, -32])

    def test_a_limit_must_hold_until_round_96(self):
        up_and_down = {1: 15, 9: 3}
        fake = mock.Mock(damage=lambda d, s, c, m, cell, w: up_and_down.get(w[0], 11))
        self.assertEqual(o.onset(fake, 'x', 42, 'HS', 'm', 'c', 10), 17)
        self.assertEqual([w[0] for w in o.EIGHTHS][-1], 89)
        self.assertEqual(sorted(n for w in o.THIRDS for n in w), list(range(1, 97)))


if __name__ == '__main__':
    unittest.main()
