import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_full as f  # noqa: E402
import ids_rounds as r  # noqa: E402
from test_ids_rounds import write  # noqa: E402


class Full(unittest.TestCase):
    def test_smallest_and_largest_when_both_arms_collapsed(self):
        class Fake:
            def damage(self, d, s, c, m, cell, window, fill=None):
                return {'a': dict(low=50, high=80), 'b': dict(low=55, high=79)}[m].get(fill) if s == 42 else dict(a=60, b=50)[m]
        terms = {('HSM', 'a'): 1, ('HSM', 'b'): -1}
        self.assertEqual(f.values(Fake(), 'x', 'y', terms), [None, 10, 10, 10, 10])
        self.assertEqual(f.values(Fake(), 'x', 'y', terms, bound='low')[0], 50 - 79)
        self.assertEqual(f.values(Fake(), 'x', 'y', terms, bound='high')[0], 80 - 55)

    def test_report_and_windows(self):
        with tempfile.TemporaryDirectory() as t:
            runs = r.Runs(write(t))
            said = io.StringIO()
            with mock.patch.object(f, 'SERVER', ()), mock.patch.object(f, 'CONTRASTS', f.CONTRASTS[:2] + f.CONTRASTS[4:]), \
                    contextlib.redirect_stdout(said):
                self.assertEqual(f.main([t]), 0)
        x = f.values(runs, 'ton-iot', 'sign_flip-30', f.CONTRASTS[1][2]('HeteroFL'))
        self.assertEqual((r.verdict(x), f.stays(x)), ('MORE', '5 of 5'))
        self.assertIn('**more**', f.row('a | b', x))
        self.assertIn('clear in the opposite direction: 0', said.getvalue())


if __name__ == '__main__':
    unittest.main()
