import tempfile
from pathlib import Path
import unittest
import numpy as np
from datahub.qualification.feature_policy import FeaturePolicy
import e60b2 as m


class Refit(unittest.TestCase):
    def test_ton_layout(self):
        raw=["field"+str(i) for i in range(16)]
        names=["num::"+f for f in raw]
        layout=[dict(kind="numerical",source_feature=f,encoded_name=n)
                for f,n in zip(raw,names)]+[{}]*893
        meta=dict(numerical_preprocessing=dict(retained_features=raw),
                  encoded_representation=dict(layout=layout))
        cfg=dict(numerical_columns=names,identity_range=[16,909])
        self.assertEqual(m.ton_columns(meta,cfg),(tuple(raw),tuple(names)))
        for invalid in (raw,names[::-1]):
            with self.assertRaises(ValueError):
                m.ton_columns(meta,dict(cfg,numerical_columns=invalid))
        layout[0]["source_feature"]=raw[1]
        with self.assertRaises(ValueError):
            m.ton_columns(meta,cfg)

    def test_fit(self):
        x=np.array([[1.,np.nan],[2,3],[3,5],[9,10]])
        idx=np.array([0,1,2])
        names=("x","y")
        policy=FeaturePolicy(columns=names)
        med,p=m.n5(x,idx,names,policy,True)
        np.testing.assert_array_equal(med,[2.,4.])
        x[-1]=10000
        v,q=m.n5(x,idx,names,policy,True)
        np.testing.assert_array_equal(med,v)
        self.assertEqual(p,q)
        out=m.apply(x,names,p,med,[1])
        self.assertEqual(out.dtype,np.float32)
        self.assertFalse(out[:,1].any())
        self.assertTrue(np.isnan(x[0,1]))

    def test_categories(self):
        vocab,codes,w=m.encode({"a":np.array(["q","b","new"]),"b":np.array(["r","r","x"])},[0,1])
        self.assertEqual(vocab,{"a":["b","q"],"b":["r"]})
        self.assertEqual(w,5)
        np.testing.assert_array_equal(codes[-1],[2,4])

    def test_source(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"source.csv"
            path.write_text("x,t\n4,A\n5,B\n6,A\n")
            args=(path,np.array([2,0]),np.array([0,0]),["x"],"t",{"A":0,"B":1},3,2)
            np.testing.assert_array_equal(m.extract(*args)[0][:,0],[6,4])
            args[2][0]=1
            with self.assertRaises(ValueError):
                m.extract(*args)
            with self.assertRaises(ValueError):
                m.locate([path.parent],path.name,"bad")

    def test_groups(self):
        keys=m.a.fingerprints(np.array([[1],[1],[2],[2]],dtype="f4"))
        self.assertEqual(m.overlaps(keys,np.array([0,0,1,1])),0)
        self.assertEqual(m.overlaps(keys,np.arange(4)),2)


if __name__=="__main__":
    unittest.main()
