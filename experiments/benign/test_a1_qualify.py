"""Selection tests do not need image files, GPU or PyTorch."""
import unittest

from a1_qualify import FRACTIONS, SEEDS, mean_metrics, select


def cells(gaps):
    return [dict(fraction=fraction, seed=seed, degradation_pp=gap)
            for fraction, pair in zip(FRACTIONS, gaps)
            for seed, gap in zip(SEEDS, pair)]


class QualificationTests(unittest.TestCase):
    def test_both_seeds_and_smallest_tie(self):
        self.assertEqual(select(cells(((1, 2), (3, 4), (3, 4)))), .5)

    def test_single_seed_harm_cannot_select(self):
        self.assertEqual(select(cells(((10, -1), (2, 1), (3, 2)))), 1.0)
        self.assertIsNone(select(cells(((1, 0), (-1, 2), (0, 0)))))

    def test_complete_finite_matrix_required(self):
        with self.assertRaises(ValueError):
            select(cells(((1, 2), (3, 4), (5, 6)))[:-1])
        bad = cells(((1, 2), (3, 4), (5, 6)))
        bad[0]['degradation_pp'] = float('nan')
        with self.assertRaises(ValueError):
            select(bad)

    def test_last_eight_completed_rounds(self):
        history = [dict(models={'4': {'primary': dict(
            macro_f1=round_id/32, accuracy=round_id/32,
            per_class={'f1': [round_id/32]*10})}})
                   for round_id in range(33)]
        result = mean_metrics(history)
        self.assertEqual(result['macro_f1'], sum(range(25, 33))/(8*32))
        self.assertEqual(result['class_f1'][0], result['macro_f1'])


if __name__ == '__main__':
    unittest.main()
