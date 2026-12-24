import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_luck as k  # noqa: E402
import ids_rounds as r  # noqa: E402


class Luck(unittest.TestCase):
    def test_one_in_sixteen(self):
        """The short way (1 of 16) gives the same as flipping all 32 patterns."""
        xs = [[1, 1.1, .9, 1, 1.2], [1, -1, 1, -1, 1.1], [1, 1, None, 1, 1], [1, 50, 2, -1, 3], [5, 6, 5, -6, 5]]
        got = k.luck(xs)
        self.assertEqual((got['judged'], got['missing'], got['clear'], got['strong']), (4, 1, 1, 1))
        self.assertAlmostEqual(got['luck'], r.luck(xs)[2])
        self.assertAlmostEqual(got['luck'], 3 / 16)

    def test_same_comparison_is_counted_once_under_the_highest_label(self):
        got = k.unique([('main', [1, 2, 3, 4, 5]), ('exploratory', [-1, -2, -3, -4, -5]), ('exploratory', [None, 2, 3, 4, 5])])
        self.assertEqual([a for a, _ in got], ['main', 'exploratory'])

    def test_a_line_without_a_label_stops(self):
        self.assertEqual(k.kind('ids_share', "print(r.text(mix(w, x)))", ''), k.NEW)
        with self.assertRaises(ValueError):
            k.kind('ids_share', 'print(something_new)', '')

    def test_registered_main_has_thirty(self):
        class Runs:
            def damage(self, *a, **how):
                return 1.

            def level(self, *a, **how):
                return 1.
        got = k.registered(Runs())
        self.assertEqual(sum(a == 'main' for a, *_ in got), 30)
        self.assertEqual({b for a, b, _ in got if a == 'main'}, {'H1 HM - HOM', 'H2 HM'})


if __name__ == '__main__':
    unittest.main()
