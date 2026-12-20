"""CPU checks with the pinned DataHub source and synthetic observations."""
import sys
import unittest
from unittest.mock import patch
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory

if __name__=="__main__":
    import image_matrix as m
    from image_matrix import f,torch,np
    f.bind(Path(sys.argv.pop(1)))
    f.c7.base.configure(False)


@unittest.skipUnless(__name__=="__main__","Requires pinned DataHub")
class Tests(unittest.TestCase):
    def test_severity(self):
        with TemporaryDirectory() as d:
            for n in (45000,54000):
                for seed in m.SEEDS:
                    rows,parts,widths=m.severity(Path(d),"toy",np.arange(n)%10,seed)
                    self.assertEqual(len(rows),6)
                    self.assertEqual(sorted(widths),[16]*10+[32]*10+[64]*10)
                    self.assertEqual(rows[0]["tv"],0)
                    self.assertGreater(rows[3]["tv"],.6)

    def test_order(self):
        ids=np.arange(300).reshape(30,10)
        members=[17,2,8]
        a,b=m.inputs(ids,42,190,0,32,list(range(30)))
        c,d=m.inputs(ids[members],42,190,0,32,members)
        np.testing.assert_array_equal(a[members],c)
        torch.testing.assert_close(b[members],d)

    def test_report(self):
        with TemporaryDirectory() as d:
            cases={}
            for mode,method,x in [("HS","FedAvg",.7),("HM","FedRolex",.75),("HSM","FedRolex",.6)]:
                cases[f"toy-42-{mode}-{method}"]=[dict(primary=dict(macro_f1=x))]*32
            pair=m.paired(Path(d),cases,{("toy",42):dict(primary=.8)})
            self.assertAlmostEqual(pair[0]["interaction_pp"],-5.)

    def test_matrix(self):
        for name,c,h,method in (("fashion-mnist",1,28,"HeteroFL"),("cifar10",3,32,"FedRolex")):
            with TemporaryDirectory() as d:
                out=Path(d)
                x=torch.randn(60,c,h,h)
                data=(x,torch.arange(60)%10,x[:20],np.arange(20)%10,np.arange(20)<1)
                owner=np.repeat(np.arange(30),2)
                key=name+"-42-HOMO"+("-O2" if c==3 else "")
                folder=out/key
                folder.mkdir()
                net=f.network(x,64,seed=42)[0]
                state=f.parameters(net)
                cal=np.random.default_rng([42,817]).permutation(len(x))
                primary,alt,pred=f.evaluate(net,state,x,torch.tensor(cal),*data[2:])
                m.save(folder/"allocation.json",dict(allocation="toy",owner=owner,calibration_positions=cal))
                m.checkpoint(folder,0,state,dict(primary=primary,without_flags=alt),pred)
                with m.ZipFile(out/"prior.zip","w") as z:
                    for p in folder.iterdir():
                        z.write(p,key+"/"+p.name)
                with m.ZipFile(out/"prior.zip") as src,patch.object(m,"monitor",return_value=nullcontext()),patch.object(
                    m,"qualify",return_value=dict(lanes=1)),patch.object(torch.cuda,"reset_peak_memory_stats"):
                    args=(out,src,name,"HM",method,42,data,owner,"toy",[16,32,64]*10,{})
                    with patch.object(m,"ROUNDS",0):
                        m.trajectory(*args)
                    with patch.object(m,"ROUNDS",1):
                        rows=m.trajectory(*args)
                        self.assertEqual(len(rows[-1]["clients"]),30)
                        self.assertEqual(m.encode(rows),m.encode(m.trajectory(*args)))


if __name__=="__main__":
    unittest.main()
