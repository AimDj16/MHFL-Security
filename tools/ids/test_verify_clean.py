import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import verify_clean as v


def ckpt(w, seconds):
    b = io.BytesIO()
    np.savez(b, w=np.array(w, 'f4'), cpu=np.zeros(1), record=json.dumps(dict(macro_f1=0.5, round_s=seconds)))
    return b.getvalue()


class Verify(unittest.TestCase):
    def run_pair(self, w, key='k'):
        with tempfile.TemporaryDirectory() as tmp:
            a, r = Path(tmp) / 'a.zip', Path(tmp) / 'r.zip'
            with ZipFile(a, 'w') as z:
                z.writestr('training/k/round-000.npz', ckpt([1, 2], 1))
            with ZipFile(r, 'w') as z:
                z.writestr('round-000.npz', ckpt(w, 9))
                z.writestr('run.json', json.dumps(dict(key=key, env=dict(host='H'))))
            with ZipFile(a) as archive:
                return v.compare(archive, r)

    def test_verdicts(self):
        self.assertEqual(self.run_pair([1, 2])['verdict'], 'IDENTICAL')
        self.assertEqual(self.run_pair([1, 2.5])['verdict'], 'DIFFERENT')
        self.assertEqual(self.run_pair([1, 2], 'other')['verdict'], 'NOT IN ARCHIVE')


if __name__ == '__main__':
    unittest.main()
