import contextlib
import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_read as x  # noqa: E402

HARM = {'high': 40, 'none': 2, '30': 20, '10': 8}


def build(cloud, skip=(), shift=0):
    """All predictions true. Harm = rows of the class sent to Benign, per 1000 rows, plus a small change per seed."""
    for part, cells in (('Grid-v1', x.OLD), ('Place-v1', x.NEW)):
        for d in x.IDS:
            for s in x.SEEDS:
                for c in cells:
                    if (part, d, s, c) in skip:
                        continue
                    n, base, arm = len(x.CLASSES[d]), *x.placement.split(c)
                    kind = base.split('-')[0]
                    harm = 0 if c == 'clean' else HARM[arm or c.split('-')[1]] + (s % 7) / 10
                    if kind == x.FLIP and d == '5g-nidd' and arm:
                        harm = 20 + (1 if s % 2 else -1)
                    if part == 'Place-v1' and c == 'clean':
                        harm = shift
                    hit = x.CLASSES[d].index(x.placement.class_of(d, kind)) if c != 'clean' else 1
                    rows = []
                    for r in range(257):
                        h = harm if r <= 96 else 0
                        cm = [[1000 * (i == j) for j in range(n)] for i in range(n)]
                        cm[hit][hit], cm[hit][0] = 1000 - 10 * h, 10 * h
                        rows.append(dict(round=r, capacity='medium', macro_f1=.9, confusion=cm))
                    attack = None if c == 'clean' else dict(members=[1, 2, 3])
                    if arm:
                        key = 'targeted_high_mean_pct' if kind == x.FLIP else 'untargeted_high_mean_pct'
                        share = x.REG['share_of_the_class_held'][key][d] / 100 if arm == 'high' else 0
                        attack['placement'] = dict(arm=arm, class_id=hit, class_share=share)
                    path = x.path_of(cloud, part, d, s, c)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with ZipFile(path, 'w') as z:
                        z.writestr('delivered.jsonl.gz', gzip.compress(''.join(json.dumps(r) + '\n' for r in rows).encode(), 1))
                        z.writestr('manifest.json', json.dumps(dict(attack=attack)))


def run(known=True, **k):
    with tempfile.TemporaryDirectory() as t:
        build(Path(t) / 'c', **k)
        mean = sum(s % 7 for s in x.SEEDS) / 50
        numbers = dict.fromkeys(x.KNOWN, 20 + mean) if known else x.KNOWN
        out = io.StringIO()
        with mock.patch.object(x, 'KNOWN', numbers), contextlib.redirect_stdout(out):
            code = x.main(['--cloud', str(Path(t) / 'c'), '--out', str(Path(t) / 'o')])
        return code, out.getvalue()


class Place(unittest.TestCase):
    def test_all_true(self):
        code, page = run()
        self.assertEqual(code, 0, page)
        self.assertIn('60 of 60', page)
        self.assertIn('10 of 10 clean runs are the same', page)
        self.assertEqual(page.count('| CONFIRMED'), 10, page)
        self.assertIn('+38.0 [ +38.0,  +38.0]', page)         # high minus none
        self.assertIn('+20.0 [ +20.0,  +20.0]', page)         # high minus nine random

    def test_closed_when_a_run_is_missing(self):
        code, page = run(skip=[('Place-v1', 'ton-iot', 307, 'sign_flip-10-none')])
        self.assertEqual(code, 1)
        self.assertIn('missing: PC06 ton-iot 307 sign_flip-10-none', page)
        self.assertNotIn('P1', page)

    def test_closed_when_clean_differs_or_known_numbers_differ(self):
        for k in (dict(shift=1), dict(known=False)):
            code, page = run(**k)
            self.assertEqual(code, 1)
            self.assertNotIn('P1', page)

    def test_judge(self):
        self.assertEqual([x.judge(v) for v in ([5, 6, 5, 6, 5], [9, 8, -1, 9, 9], [-5, -6, -5, 1, 2])],
                         ['CONFIRMED', 'SAME DIRECTION', 'NOT CONFIRMED'])


if __name__ == '__main__':
    unittest.main()
