import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import archive_comparison as ac


def make(rows):
    t = Path(tempfile.mkdtemp()) / 'a.zip'
    with ZipFile(t, 'w') as z:
        if rows is not None:
            z.writestr('archive-comparison.json', json.dumps(rows))
        else:
            z.writestr('x', '1')
    return t


class Summary(unittest.TestCase):
    def test_all_identical_passes(self):
        rows = [dict(round=r, status='compared', identical=True, max_abs_weight_difference=0.0) for r in range(10)]
        r = ac.summarise(make(rows))
        self.assertEqual((r['status'], r['rows'], r['identical']), ('PASS', 10, 10))

    def test_one_difference_and_one_missing_are_counted(self):
        rows = [dict(round=0, status='compared', identical=True, max_abs_weight_difference=0.0),
                dict(round=1, status='compared', identical=False, max_abs_weight_difference=0.5),
                dict(round=2, status='missing')]
        r = ac.summarise(make(rows))
        self.assertEqual((r['status'], r['identical'], r['not_identical'], r['missing']), ('DIFFERENT', 1, 1, 1))
        self.assertEqual(r['largest_weight_difference'], 0.5)

    def test_no_file(self):
        self.assertEqual(ac.summarise(make(None))['status'], 'no archive-comparison.json')


if __name__ == '__main__':
    unittest.main()
