import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_grid_status as s  # noqa: E402


class Status(unittest.TestCase):
    def test_counts_and_duplicates(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            rows = s.g.plan(s.g.load_registration())
            a, b = s.g.name_of(rows[0]), s.g.name_of(rows[1])
            f = t / f"{rows[0]['dataset']}-{rows[0]['seed']}"
            f.mkdir()
            for n, text in ((f'{a}-results.zip', '1'), (f'{a}-results-0123456789ab.zip', '1'), (f'{b}-results.zip', '1'),
                            (f'{b}-results-0123456789ab.zip', '2')):
                with ZipFile(f / n, 'w') as z:
                    z.writestr('rounds.csv', text)
            (t / 'status').mkdir()
            (t / 'status/PC17.json').write_text(json.dumps(dict(pc='PC17', updated='2026-12-23T10:00:00', current=None,
                finished_here=2, failures={a: 'boom'}, copy_problems={}, minutes={a: 50, b: 60}, collapsed=[b])))
            text = '\n'.join(s.summary(t, datetime(2026, 12, 23, 11)))
            for part in ('Seed 42           2/288', 'TOTAL             2/1720', 'PC17   2 done, updated 60 min ago, stopped  <-- CHECK',
                         'FAILED', 'COLLAPSED'):
                self.assertIn(part, text)
            out = s.compare(t)
            self.assertEqual(out[-1], '2 runs done twice, 1 different')


if __name__ == '__main__':
    unittest.main()
