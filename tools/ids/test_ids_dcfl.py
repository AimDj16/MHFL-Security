import contextlib
import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_dcfl as x  # noqa: E402

NAMES = {'5g-nidd': 9, 'ton-iot': 10}


def make(root, ways, d, seed, condition, method, cell, loss, members=(0, 1)):
    """Clean macro-F1 90; attacked runs lose `loss` in rounds 1-96. 1 of 10 normal rows is always a false alarm."""
    n, normal = NAMES[d], ways[d]['target_id']
    other = (normal + 1) % n
    matrix = [[10 if i == j else 0 for j in range(n)] for i in range(n)]
    matrix[normal][normal], matrix[normal][other] = 9, 1
    lines = [json.dumps(dict(round=r, capacity=s, macro_f1=.9 - (loss / 100 if cell != 'clean' and r <= 96 else 0), confusion=matrix))
             for r in range(257) for s in x.deep.SIZES]
    server = lambda r: dict(decision=dict(teacher='large', decisions=[dict(source='large', action='teacher', before=[[1]]), *(
        dict(source=s, action='accept' if r % 2 else 'restore', before=[[1]]) for s in ('small', 'medium'))]))
    path = root / x.ARMS[method] / f'{d}-{seed}' / f'IDS-ATK-{d}-{seed}-{condition}-{method}-{cell}-results.zip'
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, 'w') as z:
        z.writestr('manifest.json', json.dumps(dict(classes=[f'c{i}' for i in range(n)], attack=dict(members=list(members)) if cell != 'clean' else None)))
        z.writestr('allocation.json', json.dumps(dict(counts=[[1] * n] * 30)))
        z.writestr('history.json', json.dumps([dict(round=r, server=server(r)) for r in range(1, 257)]))
        z.writestr('delivered.jsonl.gz', gzip.compress('\n'.join(lines).encode()))


class Dcfl(unittest.TestCase):
    def test_whole_grid_with_known_answers(self):
        sys.path.insert(0, str(x.CODE / 'experiments/benign'))
        import ids_attacked as ia
        ways = ia.load_registration()['attacks']['label_toward_benign']['directions']
        with tempfile.TemporaryDirectory() as t:
            root, out = Path(t) / 'e6', Path(t) / 'out'
            for d in NAMES:
                for i, seed in enumerate(x.SEEDS):
                    for condition in ('HM', 'HSM'):
                        for cell in ('clean', *x.CELLS):
                            for method in x.ARMS:
                                if (d, seed, condition, cell, method) == ('ton-iot', 42, 'HSM', 'sign_flip-30', 'DCFL-V0'):
                                    continue
                                make(root, ways, d, seed, condition, method, cell, 10 + (5 + i if method == 'DCFL-V0' else 0))
            with contextlib.redirect_stdout(io.StringIO()):
                x.main(['--e6', str(root), '--out', str(out)])
            page = (out / 'ids-dcfl.txt').read_text()
            self.assertIn('159 of 160 runs read. Without results (1): ton-iot 42 HSM DCFL-V0 sign_flip-30', page)
            # Mean of 5..9. Per dataset and condition: 4 lines (all, three sizes) for random and sign flip, 1 for the flip to Benign;
            # 4 x 9 = 36, minus the 4 lines of the cell with the collapsed run.
            self.assertEqual(page.count('  +7.0 ['), 32)
            self.assertIn('4 seeds, mean +7.5 | collapsed +6.0 +7.0 +8.0 +9.0 | no direction', page)
            self.assertIn('%: 50 50 50 50 50', page)
            self.assertIn('no clear direction', page)                              # rounds 225-256: nothing left
            with ZipFile(out / 'ids-dcfl.zip') as z:
                self.assertEqual(sorted(z.namelist()), ['ids-dcfl-classes.csv', 'ids-dcfl-curves.csv', 'ids-dcfl-decisions.csv', 'ids-dcfl.txt'])
            make(root, ways, '5g-nidd', 42, 'HM', 'DCFL-V0', 'sign_flip-30', 15, members=(0, 2))
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
                x.main(['--e6', str(root), '--out', str(out)])


if __name__ == '__main__':
    unittest.main()
