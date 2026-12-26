import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_same_rows as c  # noqa: E402


class SameRows(unittest.TestCase):
    def test_known_shares(self):
        r = np.random.default_rng(0)
        with tempfile.TemporaryDirectory() as t:
            with ZipFile(Path(t) / c.DATA, 'w') as z, ZipFile(Path(t) / c.ROLES, 'w') as q:
                def put(f, name, a):
                    b = io.BytesIO()
                    np.save(b, a)
                    f.writestr(name, b.getvalue())
                for d, classes in c.CLASSES.items():
                    k, columns = len(classes), ['a', 'Offset', 'b'] if d == '5g-nidd' else ['a', 'b', 'c']
                    x, dx = (r.normal(size=(10 * k, 4)).astype('f4') for _ in range(2))
                    y = np.arange(10 * k) % k
                    for i in (2, 2 + k, 2 + 2 * k, 2 + 3 * k):              # four of ten rows of class 2 equal one normal row but for column 1
                        dx[i, [0, 2, 3]] = dx[0, [0, 2, 3]]
                    x[2, [0, 2, 3]] = x[k * 9, [0, 2, 3]]                    # that normal row is outside the client rows
                    z.writestr(f'{d}/fit.json', json.dumps(dict(N5=dict(columns=columns))))
                    for n, a in (('train_features', x), ('train_labels', y), ('development_features', dx), ('development_labels', y)):
                        put(z, f'{d}/{n}.npy', a)
                    put(q, f'{d}/clients.npy', np.arange(9 * k))
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                c.main([t])
        page = said.getvalue().split('ton-iot')
        row = next(s for s in page[0].splitlines() if s.startswith('UDPFlood')).replace('|', ' ').split()
        self.assertEqual(row, ['UDPFlood', '9', '0.0%', '10', '40.0%', '40.0%', '1'])
        row = next(s for s in page[1].splitlines() if s.startswith('ddos')).replace('|', ' ').split()
        self.assertEqual(row[4], '0.0%')                                    # no Offset there: column 1 still tells them apart
        self.assertIn('3 of 4 features compared, without Offset', page[0])


if __name__ == '__main__':
    unittest.main()
