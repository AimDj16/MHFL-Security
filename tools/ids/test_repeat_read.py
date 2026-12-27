import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repeat_read as x  # noqa: E402


def rows(damage, skip=()):
    out = []
    for d, s, c, m, cell in x.wanted():
        for z in ([m.split('-')[1].lower()] if m.startswith('FedAvg-') else x.SIZES):
            if (d, s, c, m, cell) not in skip:
                k = 0 if cell == 'clean' else damage(d, s, c, m, cell, z)
                out.append(dict(zip(x.FIELDS, (d, s, c, m, cell, z, 80 - k, 80 - k, ''))))
    return out


def world(d, s, c, m, cell, z):
    """All predictions true, with a small change per seed."""
    e = .1 * (s % 7)
    if cell == 'sign_flip-30':
        return {'HOMO': 5, 'HM': 6, 'HS': 40 + e, 'HSM': 50}[c]
    if cell.startswith('sign_flip'):
        return 4 if c == 'HS' else 20 + e + (15 if z == 'small' else 0)
    if m == x.CFA:
        return 10
    return 10 + (5 + e) * x.HELPS[d]


class Repeat(unittest.TestCase):
    def test_plan(self):
        w = x.wanted()
        self.assertEqual((len(w), len(set(w)), sum(r[1] in x.NEW for r in w)), (1160, 1160, 580))

    def test_all_true(self):
        page = x.report(x.Values(rows(world)))
        self.assertEqual((page.count('CONFIRMED'), page.count('NOT CONFIRMED'), page.count('SAME')), (28, 0, 0))
        self.assertIn('ClusterFedAvg 5 of 5, FedAvg 0 of 5', page)
        self.assertIn('10 of 10 agree, clear', page)

    def test_all_false(self):
        def other(d, s, c, m, cell, z):
            return -world(d, s, c, m, cell, z) if m != x.CFA or cell != 'label_random-30' else -10
        flat = lambda d, s, c, m, cell, z: other(d, s, c, m, cell, z) if cell != 'sign_flip-10' else (20 * (z == 'small') if c == 'HS' else 1)
        page = x.report(x.Values(rows(flat)))
        verdicts = [line.rsplit('| ', 1)[1] for line in page.split('\n') if line.endswith('CONFIRMED')]
        self.assertEqual((len(verdicts), verdicts.count('CONFIRMED')), (28, 4))                    # only M2, which stays near zero

    def test_rules(self):
        self.assertEqual(x.judge('', [5, 6, 7, 5, 6], 1), 'CONFIRMED')
        self.assertEqual(x.judge('', [5, 6, 7, 5, -1], 1), 'SAME DIRECTION')
        self.assertEqual(x.judge('', [1, 60, 1, 1, 1], 1), 'SAME DIRECTION')
        self.assertEqual(x.judge('', [5, 6, 7, 5, 6], -1), 'NOT CONFIRMED')
        self.assertEqual(x.judge('', [-6, -8, -6, -6, -6], None), 'CONFIRMED')
        self.assertEqual(x.judge('', [8] * 5, None), 'NOT CONFIRMED')
        self.assertTrue(x.judge('', [1, 1, None, None, None], None).startswith('NOT CONFIRMED (2 of 5'))
        self.assertIn('cannot be CONFIRMED', x.judge('', [5, 6, 7, 5, None], 1))
        self.assertIn('clear', x.ten([5] * 5 + [6] * 4 + [-.1])), self.assertIn('not clear', x.ten([5] * 5 + [6] * 3 + [-.1] * 2))
        with self.assertRaisesRegex(SystemExit, 'M1 on 5g-nidd'):
            x.check(x.Values(rows(world)))

    def test_files_are_read_from_the_right_folders(self):
        import gzip, json                                                                          # noqa: E401
        from zipfile import ZipFile
        import test_image_read as im
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            plan = [('cifar10', 1009, 'HM', x.CFA, 'clean'), ('cifar10', 1009, 'HM', x.CFA, 'sign_flip-30'), ('cifar10', 42, 'HM', x.CFA, 'clean'),
                    ('5g-nidd', 1009, 'HS', 'FedAvg-Large', 'clean'), ('5g-nidd', 1013, 'HS', 'FedAvg-Large', 'clean')]
            image = lambda p: dict(zip(im.x.KEY, p))
            im.make(t / 'E6-Images/Repeat-v1', image(plan[0]), right=lambda n, w: 90)
            im.make(t / 'E6-Images/Repeat-v1', image(plan[1]), right=lambda n, w: 90, stop=120)
            im.make(t / 'E6-Images/Grid-v1', image(plan[2]), right=lambda n, w: 80)
            f = t / 'E6-IDS/Repeat-v1/5g-nidd-1009/IDS-ATK-5g-nidd-1009-HS-FedAvg-clean-results.zip'
            f.parent.mkdir(parents=True)
            cm = [[1] * 9 for _ in range(9)]
            with ZipFile(f, 'w') as z:
                z.writestr('delivered.jsonl.gz', gzip.compress('\n'.join(
                    json.dumps(dict(round=n, capacity='large', macro_f1=.5 if n < 200 else .7, confusion=cm)) for n in range(257)).encode()))
            with mock.patch.object(x, 'wanted', return_value=plan):
                got, missing = x.load(t, t / 'v.csv')
                again, still = x.load(t, t / 'v.csv')                                               # second time from the CSV
            self.assertEqual((missing, still, len(got), len(again)), ([plan[4]], [plan[4]], 10, 10))
            v = {(r['seed'], r['cell'], r['size']): r for r in got}
            self.assertEqual((v[1009, 'clean', 'large']['f1_impact'], v[1009, 'clean', 'large']['f1_later']), (50, 70))
            self.assertAlmostEqual(v[1009, 'clean', 'small']['f1_impact'] - v[42, 'clean', 'small']['f1_impact'], 9, delta=.1)        # the source class is fixed
            hit = v[1009, 'sign_flip-30', 'small']
            self.assertEqual((hit['f1_later'], hit['collapse_round']), ('', 120))
            self.assertNotEqual(hit['f1_impact'], '')
            self.assertIsNone(x.Values(again).damage('cifar10', 1009, ('HM', x.CFA), 'sign_flip-30', later=True))

    def test_results_stay_closed_until_complete(self):
        lost = [('ton-iot', 1009, 'HSM', x.CFA, 'sign_flip-30')]
        with tempfile.TemporaryDirectory() as t, mock.patch.object(x, 'check'), mock.patch.object(x, 'load', return_value=(rows(world, lost), lost)):
            out = Path(t)
            (out / 'repeat-values.csv').write_text('x')
            for extra, code in (([], 1), (['--final'], 0)):
                with contextlib.redirect_stdout(io.StringIO()) as page:
                    self.assertEqual(x.main(['--out', t, *extra]), code)
                self.assertEqual('=== M1' in page.getvalue(), code == 0)
                self.assertIn('579 of 580', page.getvalue())


if __name__ == '__main__':
    unittest.main()
