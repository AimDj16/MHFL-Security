import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boost_read as b  # noqa: E402

DIRECTIONS = {'5g-nidd': dict(source_id=2, target_id=0)}


def result(path, hidden, f1, rounds=257, capacities=('small', 'large')):
    """100 benign rows, 100 of another attack, 100 source rows; hidden source rows per capacity inside the window."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for r in range(rounds):
        for n, c in enumerate(capacities):
            h = hidden[n] if 65 <= r <= 96 else 0
            lines.append(json.dumps(dict(round=r, capacity=c, macro_f1=f1 if 65 <= r <= 96 else .9,
                                         confusion=[[100, 0, 0], [10, 90, 0], [h, 0, 100 - h]])))
    with ZipFile(path, 'w') as z:
        z.writestr('delivered.jsonl.gz', gzip.compress('\n'.join(lines).encode()))


class BoostRead(unittest.TestCase):
    def test_known_values_windows_and_missing_runs(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            name = 'IDS-ATK-5g-nidd-42-HM-HeteroFL-'
            result(t / 'IDS-GRID-v1' / (name + 'clean-results.zip'), (0, 0), .9)
            result(t / 'IDS-GRID-v1' / (name + 'label_toward_benign-30-results.zip'), (20, 40), .8)
            result(t / 'IDS-BOOST-v1' / (name + 'boosted_target-30-results.zip'), (80, 100), .6)
            blocks = [('5g-nidd', 42, 'HM', 'HeteroFL'), ('5g-nidd', 42, 'HM', 'FedDF')]
            rows, missing = b.compare(t, 'PC02', blocks, DIRECTIONS)
            self.assertEqual((len(rows), len(missing)), (1, 3))
            for got, want in ((rows[0]['hidden'], (0, 30, 90)), (rows[0]['evasion'], (15, 45)),
                              (rows[0]['drop'], (10, 30)), (rows[0]['later'], (0, 0))):
                for x, y in zip(got, want, strict=True):
                    self.assertAlmostEqual(x, y)
            self.assertIn('NOT FOUND', b.text(rows, missing))

    def test_short_run_is_refused(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / 'x-results.zip'
            result(path, (1, 1), .9, rounds=90)
            with self.assertRaisesRegex(ValueError, 'rounds'):
                b.read(path, 2, 0)

    def test_pc02_blocks(self):
        sys.path.insert(0, str(b.CODE / 'experiments/benign'))
        blocks = b.plan_blocks('PC02')
        self.assertEqual(len(blocks), 10)
        self.assertIn(('ton-iot', 42, 'HM', 'FedDF'), blocks)


if __name__ == '__main__':
    unittest.main()
