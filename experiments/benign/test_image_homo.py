"""Explicit PC01 tests against the pinned C7 implementation."""
from pathlib import Path
import sys
import tempfile
import unittest

if __name__=="__main__":
    import image_homo as h
    from image_homo import f,torch,np
    f.bind(Path(sys.argv.pop(1)))
    f.c7.base.configure(False)


@unittest.skipUnless(__name__=="__main__","Requires pinned DataHub")
class E52(unittest.TestCase):
    def test_clients(self):
        for c,size,r in ((1,28,0),(3,32,191)):
            torch.manual_seed(42)
            x=torch.randn(16,c,size,size)
            y=torch.arange(16)%10
            ids=np.arange(16).reshape(2,8)
            state=f.parameters(f.network(x,64)[0])
            ref=f.grouped(x,y,state,64,[0,1],ids,42,r,{},1)
            result=h.Clients(x,y,ids,42,state,1).train(state,r)
            self.assertEqual(f.compare(ref,result),([],0.))
            for i in ref:
                self.assertEqual(ref[i][1],result[i][1])

    def test_retention(self):
        with tempfile.TemporaryDirectory() as d:
            for r in range(193):
                h.checkpoint(Path(d),r,dict(weight=np.arange(4)),dict(round=r),np.arange(3))
            for r in range(193):
                with np.load(Path(d)/f"round-{r:03}.npz") as z:
                    self.assertEqual("weight" in z,r in h.KEEP)
                    self.assertEqual(h.json.loads(str(z["record"]))["round"],r)
                    self.assertEqual(len(z["prediction"]),3)

    def test_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            cm=dict(confusion=[[1]])
            h.checkpoint(Path(d),0,dict(w=np.ones(1)),dict(primary=cm,without_flags=cm),np.zeros(1))
            with h.ZipFile(Path(d)/"a.zip","w") as z:
                z.write(Path(d)/"round-000.npz","case/round-000.npz")
            with h.ZipFile(Path(d)/"a.zip") as z:
                h.compare_prefix(z,"case",0,dict(w=np.ones(1)),np.zeros(1),(cm,cm))
                with self.assertRaises(ValueError):
                    h.compare_prefix(z,"case",0,dict(w=np.zeros(1)),np.zeros(1),(cm,cm))

    def test_replay_resume(self):
        from unittest.mock import patch
        from contextlib import contextmanager
        @contextmanager
        def meter(folder,phase,save):
            yield
            save(folder/("gpu-"+phase+".json"),dict(start_utc="test",phase=phase,wall_s=1,
                summary=dict(power_coverage_s=0,estimated_Wh=None)))
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            key="toy-42-HOMO"
            out=root/"new"
            out.mkdir()
            data=(torch.randn(120,1,28,28),torch.arange(120)%10,torch.randn(20,1,28,28),
                  np.arange(20)%10,np.arange(20)<1)
            owner=np.repeat(np.arange(30),4)
            audit=dict(allocation="test",counts=[],tv=[])
            with patch.object(f,"benchmark",return_value={"64":dict(selected=dict(batch=1,replay=[]))}):
                f.run(root/key,data,42,"HOMO",owner,audit,dict(rounds=3,commit=h.BASE))
            with h.ZipFile(root/"reference.zip","w") as z:
                for p in (root/key).iterdir():
                    z.write(p,key+"/"+p.name)
            with h.ZipFile(root/"reference.zip") as src, patch.object(h,"monitor",meter), patch.object(
                h,"qualify",return_value=dict(lanes=1)),patch.object(h.torch.cuda,"reset_peak_memory_stats"):
                args=(out,src,"toy",42,data,owner,audit,dict(rounds=4))
                with patch.object(h,"ROUNDS",2):
                    h.trajectory(*args)
                with patch.object(h,"ROUNDS",4):
                    rows=h.trajectory(*args)
                    self.assertEqual(len(rows),5)
                    self.assertEqual(h.encode(h.trajectory(*args)),h.encode(rows))
                h.report(out,{key:rows+[rows[-1]|dict(round=i) for i in range(5,193)]})
                self.assertEqual(len((out/"metrics.csv").read_text().splitlines()),387)

if __name__=="__main__":
    unittest.main()
