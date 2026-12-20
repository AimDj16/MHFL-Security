from pathlib import Path
import importlib.util
import json
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('cd_audit',Path(__file__).with_name('audit.py'))
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
import test_e60q

class Checks(unittest.TestCase):
    def test_policies(self):
        img=json.loads((a.ROOT/'docs/methodology/IMAGE192_POLICY.json').read_bytes())
        for name,p in [('ids',a.e60hi.POLICY),('images',img)]:
            a.guard(name,p)
            for change in [dict(rounds=1),dict(seeds=[42]),dict(clients=10),dict(settings=['wrong'])]:
                self.assertRaises(RuntimeError,a.guard,name,dict(p,**change))
            self.assertRaises(RuntimeError,a.guard,'images' if name=='ids' else 'ids',p)

    def test_overlap(self):
        a.separate(a.ROOT/'ids',a.ROOT/'images')
        self.assertRaises(RuntimeError,a.separate,a.ROOT,a.ROOT/'ids')
        self.assertRaises(RuntimeError,a.separate,a.ROOT,a.ROOT)

    def test_sequence(self):
        seq=['a/round-000.npz','a/round-001.npz']
        a.sequence(seq,'a/',1)
        for bad in (seq[:1],seq+seq,seq[1:]):
            self.assertRaises(RuntimeError,a.sequence,bad,'a/',1)

    def test_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            pins=[dict(path=p,sha256=a.q.digest(b'a')) for p in sorted(a.NEEDED|{'remote'})]
            for p in a.NEEDED:
                (root/p).write_bytes(b'a')
            self.assertEqual(a.archive_gate(a.inventory(root,pins,False),pins),['remote'])
            (root/a.IMAGE).write_bytes(b'b')
            self.assertRaises(RuntimeError,a.archive_gate,a.inventory(root,pins,False),pins)
            (root/a.IMAGE).unlink()
            self.assertRaises(RuntimeError,a.archive_gate,a.inventory(root,pins,False),pins)

    def test_escaped_path(self):
        self.assertRaises(RuntimeError,a.inventory,a.HERE,[{'path':'../outside'}])

if __name__=='__main__':
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(t)
                             for t in [Checks,test_e60q.Tests])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if result.testsRun!=11 or not result.wasSuccessful() or result.skipped:
        raise SystemExit(1)
