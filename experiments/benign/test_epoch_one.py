import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile, ZIP_DEFLATED
import epoch_one as e


class EpochTests(unittest.TestCase):
    def test_queue_and_restart(self):
        e.m.configure_device("cpu")
        data=e.m.load(e.D,None,True)
        env=dict(device="cpu",rounds=2)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            names=e.queue(out,data,env)
            self.assertEqual(len(set(names)),10)
            self.assertEqual(e.m.POLICY[e.D],"epochs5")
            for name in names:
                mark=e.read(out/name/"manifest.json")
                self.assertEqual(mark["settings"],["SGD",.05,1,128])
                self.assertEqual(len(e.read(out/name/"history.json")),3)
            name=names[-1]
            path=out/name/"round-002.npz"
            original=e.read(out/name/"history.json")[-1]["confusion"]
            path.unlink()
            e.queue(out,data,env)
            self.assertEqual(original,e.read(out/name/"history.json")[-1]["confusion"])

    def test_mismatch(self):
        one=dict(settings=["SGD",.05,1,128],architecture="A4",allocation="A")
        five=dict(one,settings=["SGD",.05,5,128])
        e.matched(one,five,"test")
        with self.assertRaises(ValueError):
            e.matched(one,dict(five,allocation="B"),"test")

    def test_paired_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            with ZipFile(out/"toy.zip","w",ZIP_DEFLATED) as z:
                for s in e.m.SEEDS:
                    for mode,method in e.PAIRS:
                        for epochs in (1,5):
                            name=e.tag(s,mode,method,epochs)
                            widths=[128]*30 if method=="FedAvg" else [32,64,128]*10
                            mark=dict(settings=["SGD",.05,epochs,128],architecture="A4",
                                      classes=list(range(10)),widths=widths)
                            ctx=e.hashlib.sha256(e.encode([mark,[]]).encode()).hexdigest()
                            clients=[dict(client=i,width=w,steps=epochs*39,l2=1,rms=1,relative=1)
                                     for i,w in enumerate(widths)]
                            pc={k:[.5]*10 for k in e.f.CLASS}
                            pc["support"]=[10]*10
                            row=dict(**dict.fromkeys(e.f.METRICS,.5),per_class=pc,context=ctx,
                                     round_s=1,upload_bytes=120,download_bytes=120,confusion=[])
                            h=[dict(**row,round=r,clients=clients if r else []) for r in range(193)]
                            for k,v in dict(manifest=mark,qualification=dict(replay=[]),history=h).items():
                                if epochs==5 or mode=="HOMO":
                                    z.writestr(name+"/"+k+".json",e.encode(v))
                                else:
                                    (out/name).mkdir(exist_ok=True)
                                    e.save(out/name/(k+".json"),v)
            with ZipFile(out/"toy.zip") as z:
                e.compare(out,z,z)
            for name,n in [("comparison",12),("class_pairs",120),("updates",336),("cost",24)]:
                self.assertEqual(len((out/(name+".csv")).read_text().splitlines()),n+1)
