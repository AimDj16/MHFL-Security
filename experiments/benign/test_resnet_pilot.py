import os
from pathlib import Path
import tempfile
import unittest

import torch
import numpy as np
import resnet_pilot as p


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def test_architecture(self):
        m=p.network(42,"cpu")
        self.assertEqual(sum(v.numel() for v in m.parameters()),269722)
        self.assertEqual(m(torch.zeros(2,3,32,32)).shape,(2,1,10))
        self.assertEqual(sum(isinstance(b,torch.nn.Conv2d) for b in m.modules()),19)

    def test_restore_and_checkpoint(self):
        m=p.network(211,"cpu")
        state=p.parameters(m)
        m(torch.rand(4,3,32,32))
        p.f.restore(m,state,1)
        self.assertEqual(int(m[1].num_batches_tracked),0)
        with tempfile.TemporaryDirectory() as folder:
            p.checkpoint(Path(folder),0,state,dict(round=0),np.arange(4))
            with np.load(Path(folder)/"round-000.npz") as z:
                for k,v in state.items():
                    np.testing.assert_array_equal(v,z[k])

    @unittest.skipUnless(os.getenv("E58_HUB"),"Set E58_HUB to the pinned DataHub checkout")
    def test_paired_clients(self):
        p.f.bind(Path(os.environ["E58_HUB"]))
        p.f.c7.base.configure(False)
        x=torch.randn(14,3,32,32)
        y=torch.arange(14)%10
        ids=[np.arange(7),np.arange(7,14)]
        m=p.network(42,"cpu")
        state=p.parameters(m)
        engine=p.Clients(x,y,ids,42,state,1,[0,1])
        a=engine.train(state,0,p.SETTING)
        b=engine.train(state,0,p.SETTING)
        self.assertEqual(p.f.compare(a,b),([],0.))
        merged=p.aggregate(state,a,[7,7],0)
        self.assertTrue(any(not np.array_equal(state[k],merged[k]) for k in state))
        primary,alt,pred=p.f.evaluate(m,merged,x,torch.arange(14),x,y.numpy(),np.arange(14)==0)
        self.assertEqual(primary["confusion"].sum(),14)
        self.assertEqual(alt["confusion"].sum(),13)


if __name__=="__main__":
    unittest.main()
