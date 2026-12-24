import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_lost as w  # noqa: E402
import ids_rounds as r  # noqa: E402


def data(own=100):
    """Classes: rare (1 %) and two common ones. The attackers own OWN % of 'mine' in the Small group. Small loses 'mine', all lose 60 of 'rare'."""
    x = w.Classes.__new__(w.Classes)
    n = {'rare': 1, 'mine': 49, 'other': 50}
    x.count = {('5g-nidd', s, split, c): [(z, 30.0, v * own if (c, z) == ('mine', 'small') else 0) for z in r.SIZES]
               + [(z, float('inf'), v * (100 - own) if (c, z) == ('mine', 'small') else v * 100) for z in r.SIZES]
               for s in r.SEEDS for split in ('IID', 'non-IID') for c, v in n.items()}
    recall = lambda cell, z, c: 90 if cell == 'clean' else {'rare': 30, 'other': 90, 'mine': 0 if z == 'small' else 90}[c]
    x.table = {('5g-nidd', s, 'HSM', 'ClusterFedAvg', cell, z): {c: dict(recall=recall(cell, z, c), precision=50.0) for c in n}
               for s in r.SEEDS for cell in ('clean', 'sign_flip-30') for z in r.SIZES}
    return x


ASK = ('5g-nidd', 'HSM', 'ClusterFedAvg', 'sign_flip-30')


class Lost(unittest.TestCase):
    def test_shares_and_ownership(self):
        x = data()
        self.assertEqual(x.classes('5g-nidd'), ['rare', 'mine', 'other'])
        self.assertAlmostEqual(x.share('5g-nidd', 'rare'), 1)
        self.assertEqual(x.owned('5g-nidd', 42, 'HSM', 'mine', 30, 'small'), 100)
        self.assertEqual(x.owned('5g-nidd', 42, 'HSM', 'mine', 20, 'small'), 0)          # these clients attack only at 30 %
        self.assertAlmostEqual(x.owned('5g-nidd', 42, 'HSM', 'mine', 30), 100 / 3)

    def test_two_reasons_are_kept_apart(self):
        got = w.reasons(data(), *ASK)
        self.assertEqual(got['rarity (both not owned)'], [60] * 5)
        self.assertEqual(got['ownership, common classes'], [90] * 5)
        self.assertEqual(got['ownership, rare classes'], [None] * 5)

    def test_lost_and_collapsed(self):
        x = data()
        self.assertEqual(w.lost(x, *ASK), (20, 45))
        self.assertEqual(w.lost(x, *ASK, rare=False, owned=True), (5, 5))
        del x.table['5g-nidd', 42, 'HSM', 'ClusterFedAvg', 'sign_flip-30', 'large']
        self.assertIsNone(w.records(x, *ASK, 42))
        self.assertEqual(w.lost(x, *ASK), (16, 36))

    def test_checks_added_later(self):
        x = data()
        self.assertEqual(w.rank([1, 2, 3], [5, 7, 9]), 1)
        self.assertIsNone(w.rank([1, 1], [2, 3]))
        self.assertEqual(w.everywhere(x, *ASK), (5, 10))                  # 'rare' in all sizes, 'mine' in Small only
        self.assertLess(w.relation(x, *ASK, 'share')[0], 0)                # the rare class falls everywhere
        self.assertEqual(w.line([1, None]), '1 -')


if __name__ == '__main__':
    unittest.main()
