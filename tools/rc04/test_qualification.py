"""Offline checks. No datasets, GPU, external checkouts or package installs."""
import ast
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('rc04',Path(__file__).with_name('qualify.py'))
q=importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)

class Qualification(unittest.TestCase):
    def test_inventory(self):
        all_ids=set()
        counts={'ids':0,'images':0}
        for name,(domain,version,n) in q.PLAN.items():
            tree=ast.parse((q.BENIGN/(name+'.py')).read_bytes())
            cases={name+'.'+cls.name+'.'+f.name for cls in tree.body
                   if isinstance(cls,ast.ClassDef) for f in cls.body
                   if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')}
            self.assertEqual(len(cases-q.EXCLUDE),n,name)
            all_ids.update(cases)
            counts[domain]+=n
        self.assertTrue(q.EXCLUDE<=all_ids)
        self.assertEqual(counts,{'ids':25,'images':26})

    def test_pins(self):
        for launcher,v in [('run_night192.ps1','8'),('run_tier_matrix.ps1','9'),('run_kd192.ps1','9')]:
            self.assertIn(q.FED[v],(q.BENIGN/launcher).read_text(encoding='utf8'))
        self.assertIn(q.HUB,(q.BENIGN/'run_night192.ps1').read_text(encoding='utf8'))
        self.assertIn(q.FED[q.PLAN['test_e60j'][1]],(q.BENIGN/'e60j.py').read_text(encoding='utf8'))

    def test_selection(self):
        with patch.object(sys,'path',[str(q.BENIGN)]+sys.path):
            self.assertEqual(q.select('test_e60p').countTestCases(),6)
            with patch.dict(q.PLAN,{'test_e60p':('ids','8',5)}):
                self.assertRaises(RuntimeError,q.select,'test_e60p')

    def test_clean_parent(self):
        with patch.object(q,'git',return_value='unexpected parent'):
            self.assertRaises(RuntimeError,q.integrity)

if __name__=='__main__':
    unittest.main(verbosity=2)
