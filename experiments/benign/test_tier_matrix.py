import unittest
from pathlib import Path
import tempfile
import numpy as np
import torch
import tier_matrix as t


class Tiers(unittest.TestCase):
    def test_rounds(self):
        t.opt.configure_device("cpu")
        env=dict(device="cpu",rounds=2)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            for d,(_,_,_,width,k,_) in t.h.SPEC.items():
                y=np.arange(k*30)%k
                x=np.random.default_rng(42).normal(size=(len(y),width)).astype("f4")
                data=x,y,x,y,np.arange(len(y)),list(map(str,range(k))),"toy"
                kd=torch.tensor(x[:21])
                val=torch.tensor(x[21:61])
                labels=torch.tensor(y[21:61])
                for mode in ("HM","HSM"):
                    mark=t.m.setup(data,d,42,mode,env,None)[4]
                    starts=[]
                    for rule in (*t.METHODS,t.ABLATION):
                        inputs=(None,None,None) if rule==t.METHODS[0] else ((kd,None,None) if rule=="FedDF" else (kd,val,labels))
                        args=out,data,d,42,mode,rule,env,inputs,mark["allocation"],mark["initial"]
                        row=t.one(*args)
                        folder=out/row["experiment"]
                        hist=t.opt.read(folder/"history.json")
                        starts.append(hist[0]["tiers"])
                        self.assertEqual(len(hist[1]["clients"]),30)
                        self.assertEqual(sum(hist[1]["server"]["samples"].values()),len(y))
                        if rule.startswith("DCFL"):
                            self.assertEqual(hist[1]["server"]["decision"]["metric"],
                                             "macro_f1" if rule==t.ABLATION else "accuracy")
                        if d=="5g-nidd" and mode=="HM":
                            (folder/"round-002.npz").unlink()
                            self.assertEqual(row,t.one(*args))
                            self.assertEqual(hist,t.opt.read(folder/"history.json"))
                    self.assertTrue(all(s==starts[0] for s in starts))

    def test_weighted_isolation(self):
        from tier_server import ClusterBackend
        b=ClusterBackend()
        layers=[torch.nn.Linear(2,1) for _ in range(3)]
        with torch.no_grad():
            for layer,value in zip(layers,(1.,5.,99.)):
                for p in layer.parameters():
                    p.fill_(value)
        avg=b.weighted_mean(layers[2],[(layers[0],1),(layers[1],3)])
        self.assertEqual(avg.bias.item(),4.)
        self.assertEqual(layers[2].bias.item(),99.)
        self.assertFalse(hasattr(b,"validation"))
