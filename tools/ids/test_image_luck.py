import contextlib
import io
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_luck as old  # noqa: E402
import ids_rounds as r  # noqa: E402
import image_luck as w  # noqa: E402

UP, WIDE = [1., 1.1, 1.2, 1.1, 1.], [1., 1., 1., 1., 30.]


class Luck(unittest.TestCase):
    def test_claims(self):
        got = w.claims([(UP, UP, None), (UP, [-v for v in UP], None), (WIDE, UP, None), (UP, None, None), (UP, UP, WIDE), ([None] * 5, UP, None)])
        self.assertEqual((got['judged'], got['missing'], got['clear']), (5, 1, 2))            # both scales the same way, or a rate; not one scale, not the rotation
        self.assertAlmostEqual(got['luck'], 2 / 16)
        self.assertEqual((got['low'], got['high']), (0, 0))                                   # same signs in all: only the two uniform patterns are clear

    def test_claims_range(self):
        mixed = [1., -1.1, 1.2, -1.1, 1.]
        self.assertEqual(w.claims([(mixed, mixed, None)])['clear'], 0)
        self.assertAlmostEqual(w.claims([(mixed, mixed, None)])['luck'], 1 / 16)
        self.assertEqual(w.claims([(mixed, mixed, None)])['high'], 1)                         # the pattern that turns the two negative seeds
        for x in ([mixed, UP], [WIDE, mixed]):
            self.assertEqual([w.claims([(v, None, None) for v in x])[n] for n in ('low', 'high')], [old.luck(x)[n] for n in ('low', 'high')])

    def test_same_as_ids_without_second_scale(self):
        x = [UP, WIDE, [-v for v in UP]]
        self.assertAlmostEqual(w.claims([(v, None, None) for v in x])['luck'], old.luck(x)['luck'])
        self.assertEqual(w.claims([(v, None, None) for v in x])['clear'], old.luck(x)['clear'])

    def test_label(self):
        self.assertEqual(w.label('image_share', 'good = [q for q in rows if holds(q[4], q[5])]'), w.IDS)
        self.assertEqual(w.label('image_clean', "show(cost(runs, d, terms))"), w.CLEAN)
        with self.assertRaises(ValueError):
            w.label('image_trust', 'anything')

    def test_record(self):
        tool = types.ModuleType('made_up')
        def main(argv):
            for d in ('cifar10', 'ton-iot'):
                r.verdict(UP)
            def luck():
                r.verdict(WIDE)
            luck()
        tool.main = main
        sys.modules['made_up'] = tool
        before = r.verdict
        try:
            got = w.record('made_up', ())
        finally:
            del sys.modules['made_up']
        self.assertIs(r.verdict, before)
        self.assertEqual([(q[0], q[1]) for q in got], [(tuple(UP), 'cifar10'), (tuple(UP), 'ton-iot')])

    def test_tables(self):
        with contextlib.redirect_stdout(io.StringIO()):
            got = w.tables([(('main', 'H1'), UP), (('exploratory', w.NEW), WIDE)], {w.OWN: [UP]}, {'a': [(UP, UP, None)]})
        self.assertIn('| **Main** | 1 | 0 | 1 | 0.1 |', got['counts'][2])
        self.assertIn('| a | 1 | 0 | 1 | 0.1 | 1 | 0.1 | 0 to 0 |', got['claims'][2])


if __name__ == '__main__':
    unittest.main()
