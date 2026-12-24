import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import ids_share as s  # noqa: E402
from test_ids_rounds import write  # noqa: E402


class Share(unittest.TestCase):
    def test_steps_jump_and_first_share(self):
        x = {10: [1, 2, 0, 9, 1], 20: [2, 12, 1, 10, 1], 30: [30, 13, None, 11, 1]}
        self.assertEqual(s.mix((-1, 1, 0), x), [1, 10, 1, 1, 0])
        self.assertEqual(s.mix((1, -2, 1), x), [27, -9, None, 0, 0])
        self.assertEqual(s.first_share(x, 10), ['30', '20', '30', '20', '>30'])

    def test_runs_on_a_file_with_a_collapsed_run(self):
        with tempfile.TemporaryDirectory() as t:
            path = write(t, stop=(('ton-iot', 42, 'HSM', 'ClusterFedAvg', 'sign_flip-30'), 80))
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                self.assertEqual(s.main([str(path)]), 0)
            x = s.by_share(r.Runs(path), '5g-nidd', 'HS', 'FedAvg', 'sign_flip')
        self.assertTrue(all(abs(v - 10) < 1e-9 for p in x for v in x[p]))
        self.assertIn('30 % high', said.getvalue())
        self.assertIn('4 seeds, no interval', said.getvalue())


if __name__ == '__main__':
    unittest.main()
