import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'experiments/benign/image_mnop')]
import audit  # noqa: E402
import image_clean_check as c  # noqa: E402


def archive(folder, value, drop=False):
    """Write P_summary with the real audit code, so the column order is the producer's."""
    hist = {}
    for d, mode, m, w in sorted(c.CELLS):
        for s in c.SEEDS:
            f1, zero = value(d, mode, m, w, s)
            a = np.zeros((10, 7))
            a[:, 3] = f1
            a[0, 4] = zero
            for scope in audit.SCOPES:
                hist[d, int(s), mode, m, int(w), scope] = {r: (a, None) for r in range(193)}
    if drop:
        hist.pop(next(iter(hist)))
    out = defaultdict(list)
    audit.summarise(hist, out)
    text = '\n'.join([','.join(audit.HEAD['P_summary'].split())] + [','.join(map(str, r)) for r in out['P_summary']])
    p = Path(folder) / 'a.zip'
    with ZipFile(p, 'w') as z:
        z.writestr('P_summary.csv', text)
    return p


class Check(unittest.TestCase):
    def run_with(self, value, **k):
        with tempfile.TemporaryDirectory() as t:
            return c.report(c.load(archive(t, value, **k), sha=None))

    def test_healthy(self):
        out = self.run_with(lambda *a: (.7, 0))
        self.assertIn('72 of 72', out[-2])

    def test_flags(self):
        def v(d, mode, m, w, s):
            if (d, mode, m, w) == ('cifar10', 'HSM', 'FedRolex', '4'):
                return (.16, 1) if s == '42' else (.45, 0)
            return .7, 0
        out = self.run_with(v)
        row = next(x for x in out if 'LOW attack' in x)
        self.assertTrue(row.startswith('HSM  FedRolex       Small'))
        for note in ('16.0', '45.0', 'SEEDS DIFFER attack', 'MISSING CLASS final'):
            self.assertIn(note, row)
        self.assertIn('71 of 72', out[-2])

    def test_incomplete_and_checksum_stop(self):
        with self.assertRaises(SystemExit):
            self.run_with(lambda *a: (.7, 0), drop=True)
        with tempfile.TemporaryDirectory() as t, self.assertRaises(SystemExit):
            c.load(archive(t, lambda *a: (.7, 0)))


if __name__ == '__main__':
    unittest.main()
