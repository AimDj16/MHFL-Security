"""Run explicitly with the qualified DataHub checkout as the first argument."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

if __name__ == "__main__":
    import image_fl as f
    import numpy as np
    import torch
    f.bind(Path(sys.argv.pop(1)))
    f.c7.base.configure(False)


@unittest.skipUnless(__name__=="__main__", "Requires pinned DataHub scripts")
class ImageTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(9)

    def test_reserved(self):
        with self.assertRaisesRegex(ValueError,"Reserved"):
            f.adapter.read(None,"test",0,())

    def test_partitions(self):
        for n in (45000,54000):
            y=np.arange(n)%10
            for seed in (42,211):
                iid,a=f.assignment(y,seed,False,.5)
                skew,b=f.assignment(y,seed,True,.5)
                self.assertEqual(a["widths"],b["widths"])
                self.assertEqual(a["tv"].max(),0.)
                self.assertGreater(b["tv"].mean(),.3)
                np.testing.assert_array_equal(skew,f.assignment(y,seed,True,.5)[0])

    def test_mapping(self):
        for c,h in ((1,28),(3,32)):
            x=torch.randn(4,c,h,h)
            net=f.network(x,64)[0].eval()
            state=f.parameters(net)
            clone=f.network(x,64,seed=211)[0].eval()
            f.restore(clone,state,1)
            torch.testing.assert_close(net(x),clone(x),rtol=0,atol=0)
            self.assertFalse(any("running" in k or "tracked" in k for k in state))
            widths=[16,32,48]*10
            bases,agg=f.mapped(state,widths,511)
            for w,base in bases.items():
                model=f.network(x,w)[0]
                f.restore(model,base,1)
                self.assertEqual(tuple(model(x).shape),(4,1,10))
            out=agg({i:bases[w] for i,w in enumerate(widths)},[4]*30)
            for k in state:
                np.testing.assert_allclose(out[k],state[k],atol=1e-6)

    def test_grouped(self):
        x=torch.randn(16,3,32,32)
        y=torch.arange(16)%10
        base=f.parameters(f.network(x,16)[0])
        def train(b):
            return f.grouped(x,y,base,16,[0,1],np.arange(16).reshape(2,8),42,0,{},b)
        ref=train(1)
        trial=train(2)
        self.assertEqual(f.compare(ref,trial)[0],[])
        x[8:].zero_()
        for k,v in train(2)[0][0].items():
            np.testing.assert_array_equal(v,trial[0][0][k])

    def test_round_and_resume(self):
        flags=np.arange(20)<2
        for c,h,condition in ((1,28,"HOMO"),(3,32,"HSM")):
            x=torch.randn(120,c,h,h)
            data=(x,torch.arange(120)%10,x[:20].clone(),np.arange(20)%10,flags)
            policy={str(w):dict(selected=dict(batch=5,replay=[])) for w in (16,32,48,64)}
            with tempfile.TemporaryDirectory() as tmp, (patch.object(f,"benchmark",return_value=policy) if c==1 else f.nullcontext()):
                args=(Path(tmp),data,42,condition,np.repeat(np.arange(30),4),
                      dict(widths=[16,32,48]*10,allocation="synthetic"),dict(rounds=1))
                result=f.run(*args)
                self.assertEqual(len(result[1]["clients"]),30)
                self.assertEqual(result[1]["primary"]["confusion"].sum(),20)
                self.assertEqual(result[1]["without_flags"]["confusion"].sum(),18)
                self.assertEqual(f.encode(result),f.encode(f.run(*args)))

if __name__=="__main__":
    unittest.main()
