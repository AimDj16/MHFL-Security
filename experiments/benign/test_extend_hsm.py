import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import numpy as np
import extend_hsm as e
import ids_matrix as m


class Extension(unittest.TestCase):
    def test_continue(self):
        m.configure_device("cpu")
        for d in m.MODELS:
            data=m.load(d,None,True)
            for t in m.METHODS:
                with self.subTest(dataset=d,method=t), TemporaryDirectory() as tmp:
                    root=Path(tmp)
                    env=dict(device="cpu",rounds=2)
                    m.run_one(root,data,d,42,"HSM",t,env,None)
                    name=f"{d}-42-HSM-{t}"
                    with ZipFile(root/"parent.zip","w") as z:
                        for p in (root/name).iterdir():
                            z.write(p,name+"/"+p.name)
                    parent=e.digest(root/"parent.zip")
                    out=root/"new"
                    out.mkdir()
                    with ZipFile(root/"parent.zip") as z:
                        _,model,state,ids,widths,replay,context=e.prepare(z,data,d,42,t,env)
                        e.stage(z,out/name,2)
                        e.stage(z,out/name,2)
                        direct=root/"direct"
                        direct.mkdir()
                        for folder in (direct,out/name):
                            m.train(folder,model,state,ids,data[1],42,widths,replay,context,4,planner=m.planner(t))
                        for i in (3,4):
                            key=f"round-{i:03}.npz"
                            with np.load(direct/key) as a,np.load(out/name/key) as b:
                                for k in state:
                                    np.testing.assert_array_equal(a[k],b[k])
                        e.stage(z,out/name,2)
                        (out/name/"round-001.npz").write_bytes(b"bad")
                        with self.assertRaises(ValueError):
                            e.stage(z,out/name,2)
                    self.assertEqual(parent,e.digest(root/"parent.zip"))

    def test_windows(self):
        import csv
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/"toy"
            folder.mkdir()
            e.save(folder/"manifest.json",dict(classes=["a","b"]))
            e.save(folder/"history.json",[
                dict(round=i,clients=list(range(30)),accuracy=.5,macro_f1=i/256,
                     weighted_f1=.5,loss=.1,per_class={k:[.1,.9] for k in ("precision","recall","f1")})
                for i in range(257)])
            e.report(root,["toy"])
            with (root/"comparison.csv").open() as f:
                row=next(csv.DictReader(f))
            self.assertEqual(float(row["gain_pp"]),25.)
            self.assertEqual(float(row["F1_225_256"]),240.5/256)
