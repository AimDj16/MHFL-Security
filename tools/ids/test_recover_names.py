import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import recover_names as r

CASE = 'IDS-ATK-5g-nidd-17-HOMO-FedAvg-gaussian-30-m0.25'


class Recover(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.t = Path(self.dir.name)
        self.short = self.t / 'IDS-ATK-5g-nidd-17-HOMO-FedAvg-gaussian-30-m0.zip'
        with ZipFile(self.short, 'w') as z:
            z.writestr('run.json', json.dumps(dict(case=CASE)))
        Path(str(self.short) + '.sha256').write_text(r.sha(self.short) + '\n')

    def tearDown(self):
        self.dir.cleanup()

    def test_renames_and_delivers_once(self):
        self.assertEqual([p.name for p in r.recover(self.t, self.t / 'c', self.t / 'b')], [CASE + '.zip'])
        self.assertTrue((self.t / 'c/5g-nidd-17' / (CASE + '.zip')).exists())
        self.assertTrue((self.t / 'b' / (CASE + '.zip')).exists())
        self.assertFalse(self.short.exists())
        self.assertEqual(r.recover(self.t, self.t / 'c', self.t / 'b'), [])

    def test_damaged_archive_is_left_alone(self):
        Path(str(self.short) + '.sha256').write_text('0' * 64)
        with self.assertRaises(SystemExit):
            r.recover(self.t, self.t / 'c', self.t / 'b')
        self.assertTrue(self.short.exists())


if __name__ == '__main__':
    unittest.main()
