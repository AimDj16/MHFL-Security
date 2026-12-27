import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collapse_collect as c  # noqa: E402


class Collect(unittest.TestCase):
    def test_only_stopped_runs_are_reported_and_copied(self):
        with tempfile.TemporaryDirectory() as t:
            work, cloud = Path(t) / 'w', Path(t) / 'c'
            for name, end, done in (('a', 'Traceback\nValueError: Nonfinite loss\nround 7\nFloatingPointError: Nonfinite local weights', False),
                                    ('b', 'round 12', False), ('c', 'ValueError: Nonfinite loss', True), ('d', 'KeyError: 3', False)):
                f = work / f'IDS-ATK-{name}'
                f.mkdir(parents=True)
                for r in range(8):
                    np.savez(f / f'round-{r:03}.npz', record='{}', **{f'{w}/0.weight': np.full((2, 2), (10. ** r if w == 32 else 1.), 'f4') for w in (32, 64, 128)})
                f.with_name(f.name + '.log').write_text(end + '\n')
                if done:
                    f.with_name(f.name + '-results.zip').write_text('x')
            with contextlib.redirect_stdout(io.StringIO()) as page:
                c.main(['--work', str(work), '--cloud', str(cloud)])
                c.main(['--work', str(work), '--cloud', str(cloud)])
            text = page.getvalue()
            self.assertIn('stopped 2 time(s): FloatingPointError', text)
            self.assertIn('round   7  small 1.0e+07   medium 1.0e+00   large 1.0e+00', text)
            self.assertEqual(text.count('1 stopped run(s)'), 2)
            with contextlib.redirect_stdout(io.StringIO()) as again:
                self.assertEqual(c.main(['--copies', '--cloud', str(cloud)]), 0)
            for want in ('stopped 2 time(s): FloatingPointError', 'round   7  small 1.0e+07   medium 1.0e+00   large 1.0e+00', '1 copies in'):
                self.assertIn(want, again.getvalue())
            files = list(cloud.iterdir())
            self.assertEqual(len(files), 1)
            with ZipFile(files[0]) as z:
                self.assertEqual(len(z.namelist()), 9)
            self.assertEqual(len(list((work / 'IDS-ATK-a').iterdir())), 8)                            # nothing removed


if __name__ == '__main__':
    unittest.main()
