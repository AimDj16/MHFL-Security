import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_clean_check as c  # noqa: E402
from test_boost_read import DIRECTIONS, result  # noqa: E402


class CleanCheck(unittest.TestCase):
    def test_values_star_missing_and_attacked_runs_stay_closed(self):
        with tempfile.TemporaryDirectory() as t:
            folder = Path(t) / '5g-nidd-42'
            result(folder / 'IDS-ATK-5g-nidd-42-HM-HeteroFL-clean-results.zip', (10, 90), .7)
            bad = folder / 'IDS-ATK-5g-nidd-42-HM-HeteroFL-sign_flip-30-results.zip'
            bad.write_bytes(b'not a zip')
            plan = [('5g-nidd', s, 'HM', 'HeteroFL') for s in (42, 211)]
            rows, missing = c.collect(t, plan, DIRECTIONS)
            self.assertEqual([(r['size'], round(r['hidden']), round(r['macro_f1'])) for r in rows],
                             [('small', 10, 70), ('large', 90, 70)])
            self.assertEqual(len(missing), 1)
            page = c.text(rows, missing, [42, 211])
            self.assertIn('90.0*', page)
            self.assertIn('2 model sizes read, 1 with a star, 1 clean runs not found', page)
            with self.assertRaisesRegex(ValueError, 'Only clean'):
                c.read(bad, 2, 0)


if __name__ == '__main__':
    unittest.main()
