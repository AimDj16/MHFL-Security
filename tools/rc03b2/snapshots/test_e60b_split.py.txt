import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
import e60b_split as b


class StageB(unittest.TestCase):
    def test_populations(self):
        cases=[[30810,12706,12797,12830,12805,670,12593,12541,12596,12583],
               [300965,728,288125,6125,88712,46068,12627,12633,9998],[4860]*10,[4050]*10]
        for counts in cases:
            y=np.repeat(np.arange(len(counts)),counts)
            for seed in b.SEEDS:
                for skew in (False,True):
                    owner,c,_,_,ok=b.allocate(y,seed,len(counts),skew)
                    self.assertTrue(ok)
                    np.testing.assert_array_equal(c.sum(0),counts)
                    np.testing.assert_array_equal(owner,b.allocate(y,seed,len(counts),skew)[0])

    def test_pixels(self):
        x=np.random.default_rng(0).integers(0,256,(100,3,8,8),dtype=np.uint8)
        idx=np.arange(90)
        s=b.fit_pixels(x,idx)
        x[90:]=0
        self.assertEqual(s,b.fit_pixels(x,idx))
        np.testing.assert_allclose(s["std"],(x[:90]/255.).std((0,2,3)))
        with self.assertRaises(ValueError):
            b.fit_pixels(x,np.arange(90,100))

    def test_bad_archive(self):
        with zipfile.ZipFile(io.BytesIO(),"w") as z:
            z.writestr("sha256.json","{}")
            with self.assertRaises(ValueError):
                b.verify_source(z)

    def test_roundtrip(self):
        def batch(start,n):
            ids=np.arange(start,start+n)
            return ids[:,None].astype("f4"),ids%2,ids,np.zeros(n,bool),[]
        train,dev=batch(0,1200),batch(1200,40)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(b.a.PINS,{"toy":"pin"},clear=True), \
                patch.dict(b.a.SIZES,toy=(1200,40,(1,),2,0)):
            folder=Path(tmp)/"A"
            folder.mkdir()
            b.a.qualify("toy",train,dev,folder)
            b.write(folder/"run.json",dict(datahub=b.a.HUB,handoff=b.a.HANDOFF,review=[],
                    split_key=b.a.KEY,reserved_test_accessed=False,training=False))
            b.a.archive(folder)
            with zipfile.ZipFile(folder.with_suffix(".zip")) as z:
                b.verify_source(z)
                parts,g=b.membership(z,"toy",train,dev)
                rows=b.allocation_files(Path(tmp),"toy",parts[0],g,train[1])
                self.assertEqual(len(rows),4)
                self.assertEqual(len(parts[0]),1080)
                train[2][0]=9999
                with self.assertRaises(ValueError):
                    b.membership(z,"toy",train,dev)


if __name__=="__main__":
    unittest.main()
