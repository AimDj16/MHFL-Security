"""Run explicitly with the qualified DataHub checkout."""
from pathlib import Path
import sys
import tempfile
import unittest
import csv
from unittest.mock import patch
from contextlib import contextmanager

if __name__=="__main__":
    import cifar_optim as b
    from cifar_optim import f,torch,np
    f.bind(Path(sys.argv.pop(1)))
    f.c7.base.configure(False)


@unittest.skipUnless(__name__=="__main__","Requires pinned DataHub")
class OptimTests(unittest.TestCase):
    def test_reference_and_batches(self):
        x=torch.randn(258,3,32,32)
        y=torch.arange(len(x))%10
        ids=np.arange(len(x)).reshape(1,-1)
        state=f.parameters(f.network(x,64)[0])
        engine=b.Clients(x,y,ids,42,state,1)
        ref=f.grouped(x,y,state,64,[0],ids,42,191,{},1)
        self.assertEqual(f.compare(ref,engine.train(state,191,"O0")),([],0.))
        for key,expected in (("O1",[128,128,2]),("O2",[64]*4+[2]),("O3",[256,2]*2)):
            with patch.object(f.c7,"step",wraps=f.c7.step) as step:
                engine.train(state,191,key)
                self.assertEqual([a.args[4].shape[1] for a in step.call_args_list],expected)
                self.assertEqual(len(set(id(a.args[1]) for a in step.call_args_list)),1)

    def test_streams(self):
        ids=np.arange(45000).reshape(30,-1)
        for seed in (42,211):
            a,d=b.inputs(ids,seed,191,0,32)
            c,e=b.inputs(ids,seed,191,1,32)
            np.testing.assert_array_equal(np.sort(c,axis=1),ids)
            self.assertFalse(np.array_equal(a,c))
            self.assertFalse(torch.equal(d,e))
            self.assertTrue(torch.equal(b.inputs(ids,seed,191,1,32)[1],e))

    def test_paired(self):
        with tempfile.TemporaryDirectory() as tmp:
            def row(x):
                s=dict(macro_f1=x,accuracy=x,per_class=dict(f1=[x]*10))
                return dict(primary=s,without_flags=s,compute_s=1)
            cases={f"cifar10-{seed}-HOMO-{key}":[row(.7+i*.01)]*193
                    for seed in b.SEEDS for i,key in enumerate(b.GRID)}
            b.comparison(Path(tmp),cases)
            with open(Path(tmp)/"paired.csv") as file:
                records=list(csv.DictReader(file))
            self.assertEqual(len(records),16)
            self.assertEqual([int(r["steps"]) for r in records[:4]],[6,12,24,12])
            self.assertAlmostEqual(float(records[3]["gain_pp"]),3.)

    def test_archive_and_resume(self):
        @contextmanager
        def meter(folder,phase,save):
            yield
            save(folder/("gpu-"+phase+".json"),dict(start_utc="test",phase=phase,wall_s=1,
                summary=dict(power_coverage_s=0,estimated_Wh=None)))
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            key="cifar10-42-HOMO"
            out=root/"new"
            out.mkdir()
            data=(torch.randn(120,3,32,32),torch.arange(120)%10,torch.randn(20,3,32,32),
                  np.arange(20)%10,np.arange(20)<1)
            owner=np.repeat(np.arange(30),4)
            audit=dict(allocation="test",counts=[],tv=[])
            with patch.object(f,"benchmark",return_value={"64":dict(selected=dict(batch=1,replay=[]))}):
                f.run(root/key,data,42,"HOMO",owner,audit,dict(rounds=1,commit=b.BASE))
            mark=b.read(root/key/"manifest.json")
            b.save(root/key/"allocation.json",dict(owner=owner,allocation="test",calibration_positions=mark["calibration_positions"]))
            with b.ZipFile(root/"ref.zip","w") as z:
                for p in (root/key).iterdir():
                    z.write(p,key+"/"+p.name)
            with b.ZipFile(root/"ref.zip") as src,patch.object(b,"monitor",meter),patch.object(
                 b,"qualify",return_value=dict(lanes=1)),patch.object(b.torch.cuda,"reset_peak_memory_stats"):
                args=(out,src,"O3",42,data,owner,audit,dict(rounds=2))
                with patch.object(b,"ROUNDS",1):
                    self.assertEqual(len(b.original(src,42)),2)
                    b.trajectory(*args)
                with patch.object(b,"ROUNDS",2):
                    rows=b.trajectory(*args)
                    self.assertEqual(len(rows),3)
                    self.assertEqual(b.encode(b.trajectory(*args)),b.encode(rows))
                    with self.assertRaises(ValueError):
                        b.trajectory(*args[:-1],dict(rounds=3))

if __name__=="__main__":
    unittest.main()
