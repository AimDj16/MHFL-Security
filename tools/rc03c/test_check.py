import json
import unittest
import importlib.util
from pathlib import Path

spec=importlib.util.spec_from_file_location('rc03c_check',Path(__file__).with_name('check.py'))
c=importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

class Review(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads((c.HERE/'register.json').read_bytes())
        self.source=json.loads((c.ROOT/'tools/rc02/sources.json').read_bytes())
        self.paths={r['path'] for r in self.rows}
        self.blobs={}
        for r in self.rows:
            for key,ref in [('common',r['common']),('tip',r['tip']),('parent',c.PARENT)]:
                self.blobs[ref,r['path']]=r[key+'_blob']
        self.kd=(c.PARENT,'experiments/benign/night192_kd.py')
        self.blobs[self.kd]=c.git('hash-object',self.kd[1])

    def validate(self):
        c.verify(self.rows,self.source,self.paths,lambda ref,p:self.blobs[ref,p])

    def test_reference(self):
        self.validate()

    def test_duplicate(self):
        self.rows[0]=self.rows[1]
        self.assertRaises(ValueError,self.validate)

    def test_wrong_worker(self):
        self.blobs[self.kd]='changed'
        self.assertRaises(ValueError,self.validate)

    def test_revision_drift(self):
        self.rows[0]['tip_blob']='changed'
        self.assertRaises(ValueError,self.validate)

    def test_policy(self):
        self.rows[0]['action']='replace'
        self.assertRaises(ValueError,self.validate)

if __name__=='__main__':
    unittest.main(verbosity=2)
