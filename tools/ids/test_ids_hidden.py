import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_hidden as h  # noqa: E402
import ids_rounds as r  # noqa: E402


def fake(runs, table, d, condition, method, cell):
    """Clean: detects 95, 2 percent false alarms, macro-F1 90. HS hides 30 and loses 4. HSM adds 40 false alarms; its first seed collapsed."""
    if cell == 'clean':
        return {'attacks detected': [95] * 5, 'false alarms': [2] * 5, 'macro-F1': [90] * 5}
    if condition == 'HS':
        return {'attacks detected': [65] * 5, 'false alarms': [1] * 5, 'macro-F1': [86] * 5}
    return {'attacks detected': [None] + [85] * 4, 'false alarms': [None] + [42] * 4, 'macro-F1': [None] + [50] * 4}


class Hidden(unittest.TestCase):
    def test_rises_and_quiet(self):
        with mock.patch.object(h.s, 'measures', fake):
            x = h.rises(None, None, 'd', 'HS', 'FedAvg', 'c')
            y = h.rises(None, None, 'd', 'HSM', 'm', 'c')
            z = h.difference(None, None, 'd', 'c', ('HSM', 'm'), ('HS', 'FedAvg'))
        self.assertEqual([x[n][0] for n in h.NAMES], [30, -1, 4])
        self.assertEqual(h.quiet(x), [True] * 5)
        self.assertEqual(h.quiet(y), [None] + [False] * 4)
        self.assertEqual((z['alarms'][0], z['alarms'][1], z['missed'][1]), (None, 41, -20))

    def test_one_size_is_seen(self):
        table = {('d', s, 'HSM', 'm', c, z): 98 if (c, z) == ('a', 'large') else 1 for s in r.SEEDS[1:] for c in ('clean', 'a') for z in r.SIZES}
        runs = mock.Mock(level=lambda *a, **k: 5)
        x = h.by_size(runs, table, 'd', 'HSM', 'm', 'a')
        self.assertEqual(x[0], [None] * 3)
        self.assertEqual(x[1], [(0, 0), (0, 0), (0, 97)])


if __name__ == '__main__':
    unittest.main()
