import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_size as u  # noqa: E402


def build(e6, factor=u.FACTOR):
    for (d, a), (part, cell) in u.CELLS.items():
        for c in ('HOMO', 'HS'):
            for m in u.METHODS:
                for s in u.SEEDS:
                    p = u.path_of(e6, part, d, s, c, m, cell)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    size = lambda i: 1.2 if i < 9 else 1.0
                    with ZipFile(p, 'w') as z:
                        z.writestr('history.json', json.dumps([dict(round=r, clients=[dict(client=i, l2=size(i)) for i in range(30)] if r else []) for r in range(97)]))
                        z.writestr('manifest.json', json.dumps(dict(attack=dict(members=list(range(9))))))
                        for r in range(1, 97):
                            sub = [dict(client=i, honest_l2=1.2, sent_l2=1.2 * factor) for i in range(9)] if a == 'boosted' else []
                            z.writestr(f'x/attack-r{r:03}.json', json.dumps(dict(round=r, submissions=sub)))


class Size(unittest.TestCase):
    def run_it(self, **k):
        with tempfile.TemporaryDirectory() as t:
            build(Path(t), **k)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                u.main(['--e6', t, '--out', t + '/o'])
            return out.getvalue()

    def test_values(self):
        page = self.run_it()
        self.assertEqual(page.count("100.0 % ("), 8)
        self.assertIn('5g-nidd  plain    HOMO       1.20    1.20     1.20', page)
        self.assertIn('ton-iot  boosted  HS         4.00    4.00     4.00', page)

    def test_wrong_boost_stops(self):
        with self.assertRaises(ValueError):
            self.run_it(factor=2)


if __name__ == '__main__':
    unittest.main()
