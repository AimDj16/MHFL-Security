import csv
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import numpy as np
from capacity_checks import (WIDTHS, COUNTS, channels, inspect_round, structural,
                             source_hash, summary, select, import_large)
from e510_checks import sidecar, records


class Capacity(unittest.TestCase):
    def test_shortcut(self):
        for parent in WIDTHS:
            for child in WIDTHS:
                if parent < child:
                    continue
                for shift in range(parent):
                    stages = channels(parent,child,shift)
                    for i in (0,1):
                        full = np.arange(parent*2**i)+1
                        source = full[stages[i]]
                        np.testing.assert_array_equal(
                            np.r_[source,np.zeros_like(source)],
                            np.r_[full,np.zeros_like(full)][stages[i+1]])

    def test_invalid_width(self):
        with self.assertRaises(ValueError):
            channels(4,8)

    def test_counts(self):
        for w in WIDTHS:
            a = w
            total = 29*w + 40*w + 10
            for b in (w,2*w,4*w):
                for _ in range(3):
                    total += 9*(a*b+b*b)+4*b
                    a = b
            self.assertEqual(total, COUNTS[w])

    def test_metric_reconstruction(self):
        truth = np.arange(10)
        flags = truth==0
        def result(mask):
            return dict(confusion=np.diag(mask.astype(int)).tolist(),
                        per_class=dict(f1=mask.astype(float).tolist()),
                        macro_f1=float(mask.mean()),accuracy=1.,loss=.1)
        row = dict(round=0,batch=64,epochs=2,primary=result(~np.zeros(10,bool)),
                   without_flags=result(~flags))
        def validate(pred):
            stream = io.BytesIO()
            np.savez(stream,record=json.dumps(row),prediction=pred)
            inspect_round(stream.getvalue(),4,0,truth,flags,set())
        validate(truth)
        with self.assertRaises(ValueError):
            validate(truth[::-1])

    def test_source_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.zip"
            with ZipFile(path,"w") as z:
                z.writestr("a/round-000.npz",b"reference")
            expected = sidecar(path)
            with ZipFile(path) as z:
                import_large(z,Path(tmp),"a")
                import_large(z,Path(tmp),"a")
                (Path(tmp)/"a"/"round-000.npz").write_bytes(b"conflict")
                with self.assertRaises(ValueError):
                    import_large(z,Path(tmp),"a")
            self.assertEqual(source_hash(path),expected)
            path.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                source_hash(path)

    @unittest.skipUnless(os.getenv("E511_REFERENCE"),"Optional reference archive")
    def test_real_weights(self):
        with ZipFile(os.environ["E511_REFERENCE"]) as z:
            expected = {r["experiment"]:float(r["mean32"]) for r in
                        csv.DictReader(z.read("summary.csv").decode().splitlines()) if r["scope"]=="primary"}
            for seed in (42,211):
                k = f"cifar10-{seed}-HOMO-ResNet20"
                h = records(z,k,0)
                for r in (0,192):
                    with np.load(io.BytesIO(z.read(f"{k}/round-{r:03}.npz"))) as a:
                        state = {n:a[n] for n in a.files if n not in ("record","prediction")}
                    for w in WIDTHS:
                        child = {n:state[n][ix] for n,ix in select(state,w).items()}
                        structural(state,child)
                        self.assertEqual(sum(v.size for v in child.values()),COUNTS[w])
                info = summary("cifar10",seed,16,h,h,"primary")
                self.assertAlmostEqual(info["macro_f1_32"],expected[k])
                self.assertEqual(info["delta_vs_large_pp"],0)

    @unittest.skipUnless(os.getenv("E58_HUB"),"PC01 runtime")
    def test_client_training(self):
        import torch
        import resnet_pilot as p
        from image_capacity import audit_models
        p.f.bind(Path(os.environ["E58_HUB"]))
        p.f.c7.base.configure(False)
        audit_models()
        x,y = torch.randn(14,3,32,32),torch.arange(14)%10
        for width in WIDTHS:
            state = p.parameters(p.network(42,"cpu",width))
            engine = p.Clients(x,y,[np.arange(7),np.arange(7,14)],42,state,1,[0,1])
            first = engine.train(state,0,p.SETTING)
            self.assertEqual(p.f.compare(first,engine.train(state,0,p.SETTING)),([],0.))
            result = p.aggregate(state,first,[7,7],0)
            self.assertTrue(any(not np.array_equal(state[k],result[k]) for k in state))
            self.assertTrue(all(np.isfinite(v).all() for v in result.values()))
