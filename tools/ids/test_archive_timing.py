import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import archive_timing as t


def make(path, items):
    with ZipFile(path, 'w') as z:
        for key, hist in items.items():
            z.writestr(f'training/{key}/history.json', json.dumps(hist))
            z.writestr(f'training/{key}/round-000.npz', b'x')


class Timing(unittest.TestCase):
    def test_sums_round_times_and_tolerates_missing_times(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'a.zip'
            make(p, {'a-42-IID': [{'round': 0}, {'round': 1, 'round_s': 30.0}, {'round': 2, 'round_s': 90.0}],
                     'a-42-HSM-FedDF': [{'round': 0}, {'round': 1}]})
            with ZipFile(p) as z:
                rows = {r['trajectory']: r for r in t.summarise(z)}
            self.assertEqual(rows['a-42-IID']['total_min'], 2.0)
            self.assertEqual(rows['a-42-IID']['rounds'], 2)
            self.assertEqual(rows['a-42-IID']['median_round_s'], 60.0)
            self.assertIsNone(rows['a-42-HSM-FedDF']['total_min'])

    def test_ignores_other_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'a.zip'
            with ZipFile(p, 'w') as z:
                z.writestr('evidence/x/history.json', '[]')
            with ZipFile(p) as z:
                self.assertEqual(t.summarise(z), [])


if __name__ == '__main__':
    unittest.main()
