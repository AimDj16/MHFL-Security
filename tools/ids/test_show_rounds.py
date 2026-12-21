import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import show_rounds as s


class Show(unittest.TestCase):
    def test_reports_dose_and_rounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'a.zip'
            attack = dict(spec=dict(kind='label_targeted'), members=[1, 2],
                          affected_positions={'1': dict(count=5), '2': dict(count=0)})
            with ZipFile(p, 'w') as z:
                z.writestr('manifest.json', json.dumps(dict(attack=attack)))
                z.writestr('rounds.csv', 'round,macro_f1\n0,0.1\n96,0.8\n')
            text = s.describe(p)
            self.assertIn('total 5', text)
            self.assertIn('0.800000', text)

    def test_control(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'a.zip'
            with ZipFile(p, 'w') as z:
                z.writestr('manifest.json', json.dumps(dict(attack=None)))
                z.writestr('rounds.csv', 'round,macro_f1\n0,0.1\n')
            self.assertIn('no attack', s.describe(p))


if __name__ == '__main__':
    unittest.main()
