import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import e60g as g


class Contracts(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def test_design(self):
        jobs=list(g.plan())
        self.assertEqual(len(set(x[-1] for x in jobs)),14)
        self.assertEqual([sum(j[2]==i for j in jobs) for i in range(3)],[4,8,2])
        self.assertEqual({j[1] for j in jobs},{42,211})

    def test_replay(self):
        def blob(value=1,clock=1,decision=1,rng=3):
            out=io.BytesIO()
            np.savez(out,weight=np.array([value]),cpu=np.array([rng]),
                     record=json.dumps(dict(round=192,server=decision,clients=[dict(fit_s=clock)])))
            return out.getvalue()
        path=self.root/'test.npz'
        path.write_bytes(blob())
        g.compare(blob(clock=5),path,192)
        for changed in (blob(value=2),blob(decision=2),blob(rng=2)):
            with self.assertRaises(ValueError):
                g.compare(changed,path,192)

    def test_copy_and_resume(self):
        folder=self.root/'t'
        with ZipFile(self.root/'old.zip','w') as z:
            for n in ['manifest.json','qualification.json',g.member(0),g.member(1)]:
                z.writestr('t/'+n,n)
        with ZipFile(self.root/'old.zip') as z:
            g.stage(z,folder,0)
            self.assertFalse((folder/g.member(1)).exists())
            g.stage(z,folder,1)
            g.stage(z,folder,1)
            (folder/g.member(1)).write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                g.stage(z,folder,1)

    def test_window_phase(self):
        job=next(j for j in g.plan() if j[0]=='ton-iot' and j[2]==1)
        rows=[dict(round=i,common_macro_f1=i/1000,axes=i%128,metrics={}) for i in range(385)]
        a,b,c=g.windows(job,rows)
        self.assertAlmostEqual(a['mean32'],.1765)
        self.assertAlmostEqual(b['gain_vs_192_pp'],6.4)
        self.assertAlmostEqual(c['matched_gain_pp'],12.8)
        self.assertAlmostEqual(c['cycle_mean'],.3205)
        rows[-1]['axes']=1
        with self.assertRaises(ValueError):
            g.windows(job,rows)
        with self.assertRaises(ValueError):
            g.windows(job,rows[:-1])

    def test_context(self):
        p=self.root/'run.json'
        g.fixed(p,dict(commit='a'))
        with self.assertRaises(ValueError):
            g.fixed(p,dict(commit='b'))
