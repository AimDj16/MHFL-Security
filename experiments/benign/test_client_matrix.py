import io
import tempfile
import unittest
from pathlib import Path
import numpy as np
import client_matrix as c


class TestQueue(unittest.TestCase):
    def test_pairs(self):
        c.opt.configure_device("cpu")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            rows=[]
            env=dict(device="cpu",rounds=2,python="toy",numpy="toy",torch="cpu",
                     gpu=None,fedagghub="toy",inputs={})
            for d,(_,_,_,width,k,key) in c.h.SPEC.items():
                y=np.arange(30*k)%k
                x=np.random.default_rng(21).normal(size=(len(y),width)).astype("f4")
                data=x,y,x,y,np.arange(len(y)),list(map(str,range(k))),"toy"
                tag=c.opt.run_one(root,data,d,42,key,"IID",env,None)["experiment"]
                with c.ZipFile(root/"ref.zip","w") as z:
                    for f in ("manifest.json","history.json"):
                        z.write(root/tag/f,tag+"/"+f)
                    owner=c.m.allocate_alpha(y,42,k,.1)[0]
                    with self.assertRaises(ValueError):
                        c.validate_skew(y,k,42,(owner+1)%30)
                    buf=io.BytesIO()
                    np.save(buf,owner)
                    z.writestr(d+"/42-skew.npy",buf.getvalue())
                with c.ZipFile(root/"ref.zip") as z:
                    contrasts=c.paired(root,data,d,42,env,z,z,rows)
                    self.assertEqual(len(contrasts),2)
                    self.assertEqual(len({r["allocation"] for r in rows[-5:]}),2)
                    self.assertEqual(contrasts,c.paired(root,data,d,42,env,z,z,[]))
            self.assertEqual(len(rows),10)
