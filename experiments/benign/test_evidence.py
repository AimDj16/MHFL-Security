import unittest
import tempfile
from pathlib import Path
import numpy as np
import evidence as e
import tier_matrix as t


class Evidence(unittest.TestCase):
    def test_prior(self):
        cm=np.array([[3,1],[1,1]])
        v=e.local(cm,np.array([[10,0],[0,2],[2,1]]))
        np.testing.assert_allclose(v[:,0],[.75,.5,4/6])
        self.assertEqual(v[2,2],e.scores(cm)["macro_f1"])

    def test_dispatch(self):
        for d,(_,_,_,w,k,_) in e.h.SPEC.items():
            model=e.m.TierMLP(np.zeros((1,w),"f4"),np.zeros((1,w),"f4"),np.array([0]),42,"cpu")
            model.k=k
            model.hidden=e.m.ARCH[e.m.MODELS[d]]
            state=e.m.arrays(model.net(model.hidden[0]))
            widths=e.m.widths_for(model.hidden,42)
            for rule in e.m.METHODS:
                for r in (0,1,31,32,127,191,192):
                    _,masks=e.dispatch(rule,state,widths,r)
                    self.assertEqual(masks[str(min(widths))][0][0],r%max(widths) if rule=="FedRolex" else 0)

    def test_export(self):
        e.opt.configure_device("cpu")
        d="5g-nidd"
        x=np.random.default_rng(3).normal(size=(270,89)).astype("f4")
        y=np.arange(270)%9
        data=x,y,x,y,np.arange(270),list(map(str,range(9))),"toy"
        env=dict(device="cpu",rounds=2)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            out=root/"out"
            out.mkdir()
            mark=e.m.setup(data,d,42,"HM",env,None)[4]
            kd=e.torch.tensor(x[:20])
            for rule in ("FedAvg",*e.m.METHODS,*t.METHODS):
                if rule=="FedAvg":
                    row=e.opt.run_one(root,data,d,42,"base","IID",env,None)
                elif rule in e.m.METHODS:
                    row=e.m.run_one(root,data,d,42,"HM",rule,env,None)
                else:
                    row=t.one(root,data,d,42,"HM",rule,env,(kd,kd,e.torch.tensor(y[:20])),mark["allocation"],mark["initial"])
                key=row["experiment"]
                folder=root/key
                owner=np.empty(len(y),dtype="<i4")
                for i,ix in enumerate(e.h.partition(y,data[4],42,9)[0]):
                    owner[ix]=i
                with e.ZipFile(root/"toy.zip","w") as z:
                    for file in folder.glob("*.npz"):
                        z.write(file,key+"/"+file.name)
                with e.ZipFile(root/"toy.zip") as z:
                    summary=e.replay(out,z,key,e.opt.read(folder/"manifest.json"),(y,x,y,None),owner,"cpu")
                    self.assertEqual(summary["method"],rule)
                    self.assertEqual(np.load(out/key/"local.npy").shape,(3,30,3))
