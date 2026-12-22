import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import image_pilot_read as r


class Read(unittest.TestCase):
    def test_damage_and_direction(self):
        with tempfile.TemporaryDirectory() as t:
            for cell, f1, moved in (('clean', .8, .04), ('sign_flip', .75, .05), ('gaussian-m16', .8, .04)):
                with ZipFile(Path(t) / f'IMG-PILOT-cifar10-17-HOMO-FedAvg-w8-{cell}-results.zip', 'w') as z:
                    z.writestr('rounds.csv', 'round,macro_f1,source_to_target\n' + ''.join(f'{i},{f1},{moved}\n' for i in range(193)))
            lines = r.table(r.collect(t))
        self.assertEqual(len(lines), 3)
        self.assertIn('damage   5.000 pp   source to target  +1.000', lines[2])
        self.assertIn('damage   0.000', lines[1])


if __name__ == '__main__':
    unittest.main()
