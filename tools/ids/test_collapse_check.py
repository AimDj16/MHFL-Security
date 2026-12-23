import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collapse_check as c  # noqa: E402


class CollapseCheck(unittest.TestCase):
    def test_largest_weight_ignores_everything_else(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / 'x.zip'
            with ZipFile(path, 'w') as z:
                for r in range(16):
                    b = io.BytesIO()
                    np.savez(b, w=np.array([1, -10. ** r], 'f4'), record='{}', cpu=np.full(3, 255, 'u1'), gpu=np.empty(0))
                    z.writestr(f'run\\round-{r:03}.npz', b.getvalue())
                z.writestr('run.log', 'x')
            got = c.weights(path)
            self.assertEqual(list(got), [1, 5, 13, 14, 15])
            self.assertAlmostEqual(got[15] / 1e15, 1, places=5)
            self.assertEqual(c.main([t]), 0)


if __name__ == '__main__':
    unittest.main()
