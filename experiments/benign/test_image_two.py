import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from contextlib import nullcontext
import json
import torch
import numpy as np
import image_two as e


class TestMatrix(unittest.TestCase):
    def test_pairing(self):
        refs={("cifar10",42):{"primary":.9}}
        cases={f"cifar10-42-{key}":[dict(primary=dict(macro_f1=v))]*32 for key,v in
               (("HS-FedAvg",.8),("HM-HeteroFL",.7),("HSM-HeteroFL",.55))}
        with TemporaryDirectory() as tmp:
            result=e.paired(Path(tmp),cases,refs)
            self.assertAlmostEqual(result[0]["interaction_pp"],-5)

    def test_resume(self):
        from types import SimpleNamespace
        owner=np.arange(60)%30
        mark=dict(calibration_positions=np.random.default_rng([42,817]).permutation(60).tolist(),
                  owner=owner.tolist(),allocation="abc")
        def read(p):
            self.assertIn("-HOMO-E2/",p)
            return json.dumps(mark)
        class Engine:
            def __init__(self,*args):
                self.members=args[-1]
            def train(self,state,r,setting):
                return {i:(state,.1) for i in self.members}
        state={"v":np.ones(1)}
        def plan(state,widths,r,t):
            return {w:state for w in widths},lambda *args:state
        source=SimpleNamespace(read=read)
        data=(torch.ones(60,1),None,None,None,None)
        with TemporaryDirectory() as tmp, patch.multiple(e,ROUNDS=2,Clients=Engine,
                monitor=lambda *args:nullcontext(),mapped=plan,qualify=lambda *a:dict(lanes=1),
                compare_prefix=lambda *a:None),patch.multiple(e.f,network=lambda *a,**k:[None],
                parameters=lambda *a:state,evaluate=lambda *a:({"accuracy":.1,"macro_f1":.1},{},np.zeros(1))),patch.multiple(
                torch.cuda,reset_peak_memory_stats=lambda:None,max_memory_allocated=lambda:0):
            for d,batch in (("fashion-mnist",256),("cifar10",64)):
                for mode,t in (("HS","FedAvg"),("HM","HeteroFL"),("HSM","FedRolex")):
                    widths=[64]*30 if mode=="HS" else [16,32,64]*10
                    args=Path(tmp),source,d,mode,t,42,data,owner,"abc",widths,{}
                    h=e.trajectory(*args)
                    self.assertEqual((h[-1]["batch"],h[-1]["epochs"]),(batch,2))
                    (Path(tmp)/f"{d}-42-{mode}-{t}"/"round-002.npz").unlink()
                    self.assertEqual(e.trajectory(*args)[-1]["clients"],h[-1]["clients"])
