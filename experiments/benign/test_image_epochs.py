import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from types import SimpleNamespace
import csv
import numpy as np
import torch
import image_epochs as e
import image_matrix as m


class EpochTests(unittest.TestCase):
    def test_steps(self):
        def make(x,w):
            return torch.nn.ModuleList([torch.nn.Linear(1,1)])
        def restore(net,base,_):
            net.load_state_dict(base)
        calls=[]
        def step(nets,opt,x,y,ix,aug):
            calls.append(ix.numel())
            return torch.tensor([1.])
        c7=SimpleNamespace(draws=lambda keys,r,n,side:torch.zeros(len(keys),n),
             optimiser=lambda nets,k:torch.optim.SGD(nets[0].parameters(),lr=.05),step=step)
        with patch.object(e.f,"c7",c7,create=True),patch.object(e.f,"network",make),patch.object(e.f,"restore",restore):
            for batch in (64,256):
                for epochs in (1,2,5):
                    calls.clear()
                    x=torch.ones(300,1)
                    engine=m.Clients(x,x,[np.arange(300)],42,{"conv.0.bias":np.zeros(64)},1,[0])
                    engine.buffers={k:torch.empty((1,*v.shape)) for k,v in engine.models[0][0].state_dict().items()}
                    state={k:v.numpy() for k,v in engine.models[0][0].state_dict().items()}
                    engine.train(state,0,f"B{batch}E{epochs}")
                    self.assertEqual(sum(calls),300*epochs)
                    self.assertEqual(len(calls),epochs*((300+batch-1)//batch))
    def test_report(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)
            def series(v):
                a=dict(accuracy=v,macro_f1=v,per_class=dict(f1=[v]*10))
                return [dict(round=r,primary=a,without_flags=a,
                             clients=[dict(loss=1,l2=2,rms=3,relative=4)]) for r in range(193)]
            e.summaries(out,{"cifar10-42-HOMO-E2":series(.75)},{("cifar10",42):series(.5)})
            with (out/"comparison.csv").open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),4)
            self.assertEqual(float(rows[1]["f1_gain_pp"]),25)
