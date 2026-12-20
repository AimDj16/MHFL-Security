import csv
import importlib.util
import io
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('rc05a_map',Path(__file__).with_name('map_repo.py'))
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class MapTests(unittest.TestCase):
    def test_no_execution(self):
        files={'a.py':'raise Exception()\nimport b\nimport numpy','b.py':'import a'}
        edges=m.chart(files,{})
        self.assertIn(('a.py','import','b.py',2),edges)
        self.assertIn(('a.py','external','numpy',3),edges)
        rows=list(csv.DictReader(io.StringIO(m.impact(files,edges))))
        self.assertEqual([r['reachable_count'] for r in rows],['1','1'])

    def test_ambiguity(self):
        files={'x.md':'See audit.py','a/audit.py':'','b/audit.py':''}
        self.assertIn(('x.md','ambiguous','audit.py',1),m.chart(files,{}))

    def test_local_import(self):
        files={'p/main.py':'import helper','p/helper.py':'','other/helper.py':''}
        self.assertEqual(m.chart(files,{}),[('p/main.py','import','p/helper.py',1)])

    def test_launcher(self):
        files={'run.ps1':'& $py -m unittest test_x.T.test_ok','test_x.py':''}
        self.assertEqual(m.chart(files,{}),[('run.ps1','launcher','test_x.py',1)])

    def test_missing(self):
        self.assertIn(('a.py','missing-import','mhfl_security.absent',1),
                      m.chart({'a.py':'import mhfl_security.absent'},{}))

    def test_pin_drift(self):
        self.assertRaises(ValueError,m.outputs,{'policy.md':'edited'},{'policy.md':'wrong'})

    def test_snapshot(self):
        self.assertFalse(m.chart({'tools/x/snapshots/example.py.txt':'import obsolete'},{}))

    def test_order(self):
        files={'a.py':'import b','b.py':'import sys'}
        self.assertEqual(m.outputs(files,{}),m.outputs(dict(reversed(list(files.items()))),{}))

if __name__=='__main__':
    unittest.main(verbosity=2)
