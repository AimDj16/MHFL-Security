import io
import tempfile
import unittest
from pathlib import Path
import numpy as np
import e60q as q


class Tests(unittest.TestCase):
    def test_alignment(self):
        f=io.BytesIO()
        labels=np.array([1,1,0])
        ids=np.array([4,5,6])
        np.savez(f,truth=labels,source_ids=ids)
        self.assertEqual(q.alignment(labels,ids,f.getvalue()),q.digest(f.getvalue()))
        with self.assertRaises(ValueError):
            q.alignment(labels,ids[[1,0,2]],f.getvalue())

    def test_checkpoint(self):
        f=io.BytesIO()
        params={"0.weight":np.zeros((8,89),"f"),"0.bias":np.zeros(8,"f"),
                "2.weight":np.zeros((9,8),"f"),"2.bias":np.zeros(9,"f")}
        np.savez(f,**params,record='{"round":0,"clients":[],"context":"a"}',
                 cpu=np.ones(5,"u1"),gpu=np.ones(5,"u1"))
        q.checkpoint(f.getvalue(),0,[8]*30,"5g-nidd",False,"a")
        with self.assertRaises(ValueError):
            q.checkpoint(f.getvalue(),0,[8]*30,"5g-nidd",False,"b")

    def test_exact_restart(self):
        x=np.array([1.],"f")
        q.exact({"x":x},{"x":x.copy()})
        with self.assertRaises(ValueError):
            q.exact({"x":x},{"x":np.nextafter(x,2*x)})

    def test_logits(self):
        x=np.eye(2,dtype="f")
        self.assertTrue(np.array_equal(np.load(io.BytesIO(q.logits_bytes(x,[0,1],2))),x))
        for y in [x[::-1],x.astype("d"),x*np.nan]:
            with self.assertRaises(ValueError):
                q.logits_bytes(y,[0,1],2)

    def test_pins(self):
        self.assertEqual(len(q.PINS),8)
        self.assertEqual(len(q.STEPS),17)
        self.assertEqual(sum(1 if r[2]=="FedAvg" else 4 if r[2] in q.PARTIAL else 3
                             for r in q.matrix())*17,2720)

    def test_seal_collection(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            reports=[]
            env=dict(commit="fixture",host="test",run="probe")
            for i in range(64):
                key=str(i)
                path=folder/(key+".zip")
                data={f"{t:03}/shared.npy":q.digest(b"fixture") for t in q.STEPS}
                meta=dict(row=dict(experiment=key),order=["shared"],logits=data)
                with q.ZipFile(path,"x") as z:
                    for name in data:
                        z.writestr(name,b"fixture")
                    z.writestr("manifest.json",q.encode(dict(meta,env=env)))
                reports.append(dict(experiment=key,content=q.digest(q.encode(meta)),file=path.name,
                                    sha256=q.sha(path)))
            ledger=folder/"verification.json"
            q.save(ledger,dict(env,status="PASS",reports=reports,pins=q.PINS))
            def seal():
                (folder/"SHA256SUMS.txt").write_text("".join(q.sha(p)+"  "+p.name+"\n"
                    for p in folder.iterdir() if p.name!="SHA256SUMS.txt"))
            seal()
            self.assertEqual(q.collect([folder]),64)
            with self.assertRaisesRegex(ValueError,"Duplicate"):
                q.collect([folder,folder])
            with self.assertRaises(FileExistsError):
                q.save(ledger,{})
            (folder/"0.zip").write_bytes(b"damaged")
            with self.assertRaisesRegex(ValueError,"Inventory"):
                q.collect([folder])
