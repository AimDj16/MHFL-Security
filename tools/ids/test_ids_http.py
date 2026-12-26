import contextlib
import csv
import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_http as x  # noqa: E402

sys.path.insert(0, str(x.CODE / 'experiments/benign'))
import ids_attacked as ia  # noqa: E402
import ids_grid as g  # noqa: E402

NAMES = ['Benign', 'ICMPFlood', 'UDPFlood', 'SYNFlood', 'HTTPFlood', 'SlowrateDoS', 'SYNScan', 'TCPConnectScan', 'UDPScan']
MEMBERS = list(range(9))


def make(root, seed, condition, method, cell, hidden, members=MEMBERS, names=NAMES):
    sizes = {'FedAvg-Small': ['small'], 'FedAvg-Medium': ['medium'], 'FedAvg': ['large']}.get(method, x.SIZES)
    lines = []
    for r in range(257):
        m = [[1000 if i == j else 0 for j in range(9)] for i in range(9)]
        k = hidden if cell != 'clean' and 1 <= r <= 96 else 0
        m[4][4], m[4][0], m[0][0], m[0][3] = 1000 - 10 * k, 10 * k, 980, 20
        lines += [json.dumps(dict(round=r, capacity=s, macro_f1=.9 - k / 1000, confusion=m)) for s in sizes]
    attack = None if cell == 'clean' else dict(members=members, **({'boost_factor': 100 / 30} if cell == x.BOOSTED else {}))
    path = root / x.FOLDER[cell] / f'5g-nidd-{seed}' / f'IDS-ATK-5g-nidd-{seed}-{condition}-{method}-{cell}-results.zip'
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, 'w') as z:
        z.writestr('manifest.json', json.dumps(dict(classes=names, attack=attack)))
        z.writestr('allocation.json', json.dumps(dict(counts=[[5] * 4 + [0 if i == 0 else 10] + [5] * 4 for i in range(30)])))
        z.writestr('delivered.jsonl.gz', gzip.compress('\n'.join(lines).encode()))
    return path


class Http(unittest.TestCase):
    def grid(self, root, value, skip=()):
        for r in g.plan(ia.load_registration(), 'http'):
            key = (r['seed'], r['condition'], r['method'])
            if r['cell'] == x.PLAIN:
                make(root, *key, 'clean', 0)
            if (*key, r['cell']) not in skip:
                make(root, *key, r['cell'], value(r))

    def run_main(self, root, out):
        with contextlib.redirect_stdout(io.StringIO()):
            x.main(['--e6', str(root), '--out', str(out)])
        return (out / 'ids-http.txt').read_text(encoding='utf-8')

    def test_known_answers(self):
        bump = {s: i for i, s in enumerate(x.SEEDS)}
        base = {'HOMO': 60, 'HS': 50, 'HM': 40, 'HSM': 30}
        value = lambda r: (base[r['condition']] if 'boost' in r['cell'] else 20) + (bump[r['seed']] if r['condition'] in ('HOMO', 'HSM') else 0)
        lost = (701, 'HSM', 'FedDF', x.PLAIN)
        with tempfile.TemporaryDirectory() as t:
            root, out = Path(t) / 'e6', Path(t) / 'out'
            self.grid(root, value, (lost,))
            page = self.run_main(root, out)
            self.assertIn('239 of 240 runs read. Without results (1): 701 HSM FedDF label_httpflood-30', page)
            p = page.split('\n')
            at = lambda k: next(i for i, line in enumerate(p) if line.startswith(k))
            self.assertIn('+62.0 [', p[at('P1') + 1]), self.assertIn('HOLDS', p[at('P1') + 2])
            self.assertIn('-18.0 [', p[at('P2') + 1]), self.assertIn('LESS, strong', p[at('P2') + 1]), self.assertIn('HOLDS', p[at('P2') + 2])
            self.assertIn('+40.0 [', p[at('P3') + 1]), self.assertIn('HOLDS', p[at('P3') + 2])
            self.assertIn('no direction (runs without results)', page)
            self.assertIn('42: 27.6 % (8)', page)                                              # 80 of 290 rows, 8 of 9 attackers
            with (out / 'ids-http-values.csv').open() as f:
                rows = list(csv.DictReader(f))
            r = next(q for q in rows if (q['seed'], q['condition'], q['method'], q['cell'], q['size']) == ('211', 'HOMO', 'FedAvg', x.BOOSTED, 'large'))
            self.assertEqual([float(r[k]) for k in ('hidden_impact', 'missed_impact', 'false_alarms_impact', 'macro_f1_impact', 'hidden_later')],
                             [61, 61 / 8, 2, 83.9, 0])
            self.assertEqual(len(rows), 5 * 3 * (6 + 30) - 3)

    def test_predictions_can_fail_and_bad_files_stop(self):
        with tempfile.TemporaryDirectory() as t:
            root, out = Path(t) / 'e6', Path(t) / 'out'
            self.grid(root, lambda r: (30 if r['condition'] == 'HOMO' else 20 if r['condition'] == 'HS' else 45) + (0 if 'boost' in r['cell'] else 5))
            page = self.run_main(root, out)
            self.assertEqual(page.split('===')[2].count('REFUTED'), 3)
            make(root, 42, 'HM', 'FedDF', x.BOOSTED, 45, members=list(range(1, 10)))
            with self.assertRaisesRegex(ValueError, 'attackers'):
                self.run_main(root, out)
            bad = make(root, 42, 'HM', 'FedDF', x.BOOSTED, 45, names=NAMES[::-1])
            with self.assertRaisesRegex(ValueError, 'class order'):
                x.read(bad, 4, 0)


if __name__ == '__main__':
    unittest.main()
