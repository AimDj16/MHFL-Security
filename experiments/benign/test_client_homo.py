import tempfile
import unittest
from pathlib import Path
import numpy as np
import client_homo as h


class Checks(unittest.TestCase):
    def test_roles(self):
        a,b,c=np.split(np.arange(100),[90,95])
        np.testing.assert_array_equal(h.select([a,b,c],100,90),a)
        with self.assertRaises(ValueError):
            h.select([a,b,b],100,90)
        self.assertTrue(all(len(v)==64 for v in h.PINS.values()))

    def test_replay(self):
        h.opt.configure_device("cpu")
        with tempfile.TemporaryDirectory() as folder:
            for d,(_,_,_,w,k,key) in h.SPEC.items():
                y=np.tile(np.arange(k),30)
                g=np.arange(len(y))
                x=np.random.default_rng(2).normal(size=(len(y),w)).astype("f4")
                ids,_=h.partition(y,g,42,k)
                own=np.empty(len(y),dtype="i4")
                for i,j in enumerate(ids):
                    own[j]=i
                h.owners(y,g,42,k,own)
                with self.assertRaises(ValueError):
                    h.owners(y,g,42,k,(own+1)%30)
                data=x,y,x,y,g,list(map(str,range(k))),"toy"
                def run(r):
                    return h.opt.run_one(Path(folder),data,d,42,key,"IID",dict(device="cpu",rounds=r),None)
                first=run(2)
                self.assertEqual(first["mean32_macro_f1"],run(2)["mean32_macro_f1"])

    def test_archived_roles(self):
        from unittest.mock import patch
        import io
        import json
        import hashlib

        class Fixture(dict):
            def read(self,path):
                value=self[path.split("/",1)[1]]
                if isinstance(value,dict):
                    return json.dumps(value).encode()
                stream=io.BytesIO()
                np.save(stream,value)
                return stream.getvalue()

        idx=np.arange(1,271,dtype="<i8")
        roles=Fixture({"clients.npy":idx,"kd.npy":np.array([0]),"validation.npy":np.array([271])})
        x=np.ones((272,89),"f4")
        x[[0,271]]=np.nan
        y=np.arange(272)%9
        c=Fixture({"train_features.npy":x,"train_labels.npy":y,
                   "development_features.npy":x[1:10],"development_labels.npy":y[1:10],
                   "fit.json":dict(client_index_sha256=hashlib.sha256(idx.tobytes()).hexdigest()),
                   "groups_train_then_development.npy":np.arange(281)})
        b,e=Fixture(),Fixture()
        for seed in (42,211):
            ids,_=h.partition(y[idx],idx,seed,9)
            owner=np.empty(len(idx),dtype="<i4")
            for i,j in enumerate(ids):
                owner[j]=i
            b[f"{seed}-IID.npy"]=owner
            e[f"5g-nidd-{seed}-IID-base/manifest.json"]=dict(architecture="A0",classes=list(range(9)),settings=list(h.opt.POLICIES["base"]))
        # Historical E4 directory is the first component of the path.
        class Reference(Fixture):
            def read(self,path):
                return json.dumps(self[path]).encode()
        with patch.dict(h.SPEC,{"5g-nidd":(272,270,9,89,9,"base")}):
            data=h.dataset((roles,b,c,Reference(e)),"5g-nidd")
            np.testing.assert_array_equal(data[0],x[idx])
