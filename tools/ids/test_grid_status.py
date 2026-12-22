import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import grid_status as g


class Status(unittest.TestCase):
    def test_reports_progress_failures_and_total(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / 'status').mkdir()
            for pc, n, bad in (('PC01', 3, {}), ('PC02', 1, {'IDS-ATK-x': 'boom'})):
                (Path(t) / 'status' / f'{pc}.json').write_text(json.dumps(dict(
                    pc=pc, finished=n, total=5, failures=bad, copy_problems={}, minutes={'a': 2.0}, current=None,
                    updated='2026-12-22T10:00:00')))
            lines = g.summary(t, datetime(2026, 12, 22, 10, 5))
        self.assertIn('updated 5 min ago', lines[0])
        self.assertTrue(any('boom' in x for x in lines))
        self.assertEqual(lines[-1], 'TOTAL 4/10')


if __name__ == '__main__':
    unittest.main()
