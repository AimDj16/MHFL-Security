import unittest

import numpy as np

from analyse import flags
from pilot import allocate


class PilotTests(unittest.TestCase):
    def test_balanced_reproducible(self):
        y = np.arange(147701) % 10
        groups = np.arange(len(y))
        groups[:4000] //= 4
        for skew in (False, True):
            ids, report = allocate(y, groups, 42, skew, "group")
            np.testing.assert_array_equal(ids, allocate(y, groups, 42, skew, "group")[0])
            self.assertLessEqual(np.ptp(np.bincount(ids)), 1)
            self.assertEqual(np.ptp(ids[:4000].reshape(-1, 4), axis=1).max(), 0)
            self.assertEqual(report["mean_tv"] > .1, skew)

    def test_reject_oversized_group(self):
        with self.assertRaises(ValueError):
            allocate(np.arange(300)%10, np.zeros(300, int), 42, False, "group")

    def test_observation(self):
        totals = [34233, 14118, 14219, 14256, 14228, 744, 13992, 13935, 13995, 13981]
        y = np.repeat(np.arange(10), totals)
        groups = np.arange(len(y))
        groups[:3361] = 0
        for seed in (42, 211):
            for skew in (False, True):
                ids, r = allocate(y, groups, seed, skew)
                np.testing.assert_array_equal(ids, allocate(y, groups, seed, skew)[0])
                np.testing.assert_array_equal(np.sum(r["counts"], axis=0), totals)
                self.assertEqual(r["shared_feature_groups"], 1)
                self.assertEqual(r["rows_in_shared_groups"], 3361)
                self.assertEqual(np.ptp(np.bincount(ids)), 1)
                if skew:
                    self.assertGreater(r["mean_tv"], .105)
                else:
                    self.assertLessEqual(r["max_tv"], .005)
                    self.assertEqual(max(r["class_count_spread"]), 1)
                    self.assertFalse(any(r["missing_classes"]))

    def test_missing_rare_class(self):
        with self.assertRaisesRegex(ValueError, "IID qualification"):
            allocate(np.arange(290)%10, np.arange(290), 42, False)

    def test_equal_scores(self):
        np.testing.assert_allclose(flags(np.ones(30)), .1)
        self.assertAlmostEqual(flags(np.arange(30)).sum(), 3)


if __name__ == "__main__":
    unittest.main()
