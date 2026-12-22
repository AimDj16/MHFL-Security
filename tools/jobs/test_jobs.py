import csv
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / 'experiments' / 'benign'))
import ids_attacked as ia


class Jobs(unittest.TestCase):
    def rows(self):
        with (HERE / 'JOBS-v1.csv').open(newline='') as f:
            return list(csv.DictReader(f))

    def test_ids_unique_and_pcs_valid(self):
        rows = self.rows()
        self.assertEqual(len({r['id'] for r in rows}), len(rows))
        self.assertTrue(all(re.fullmatch(r'PC(0[1-9]|1[0-6])', r['pc']) for r in rows))

    def test_no_two_jobs_are_the_same_case(self):
        # Clean controls may repeat on different PCs: each PC needs its own.
        keys = [(r['kind'], r['dataset'], r['seed'], r['condition'], r['method'], r['cell'],
                 r['pc'] if r['cell'] == 'clean' else '') for r in self.rows()]
        self.assertEqual(len(set(keys)), len(keys))

    def test_every_job_is_allowed_by_its_worker(self):
        reg = ia.load_registration()
        for r in self.rows():
            if r['kind'] == 'image-pilot':
                self.assertIn(r['dataset'], ('cifar10', 'fashion-mnist'))
                self.assertIn(int(r['seed']), (17, 29))
                self.assertIn(r['cell'], ('clean', 'm0.25', 'm0.5', 'm1.0'))
            else:
                self.assertEqual(r['kind'], 'ids')
                ia.check_allowed(reg, int(r['seed']), r['cell'], r['condition'], r['method'])

    def test_every_gaussian_run_has_a_clean_control_on_its_pc(self):
        rows = self.rows()
        key = lambda r: (r['pc'], r['dataset'], r['seed'], r['condition'], r['method'])
        clean = {key(r) for r in rows if r['cell'] == 'clean'}
        self.assertTrue(all(key(r) in clean for r in rows if r['cell'].startswith('gaussian')))

    def test_script_shape(self):
        text = (HERE / 'run_my_jobs.ps1').read_text()
        self.assertEqual(text.count('{') - text.count('}'), 0)
        self.assertEqual(text.count('(') - text.count(')'), 0)
        self.assertFalse([c for c in text if ord(c) > 127])
        self.assertFalse([l for l in text.splitlines() if re.search(r'`\s*#', l)])


if __name__ == '__main__':
    unittest.main()
