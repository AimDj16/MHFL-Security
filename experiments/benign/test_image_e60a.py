import hashlib
import io
import json
import unittest
from zipfile import ZipFile

import numpy as np
from image_e60_contracts import (DATASETS, SEEDS, SCOPES, WIDTHS, COUNTS, PRODUCER,
                                 gate, partition, fit)


class ImageContracts(unittest.TestCase):
    def test_both_balanced_partitions(self):
        for n in (45000,54000):
            x = np.arange(n,dtype=np.int64)
            x[1] = x[0]
            ids = np.arange(n)
            y = ids%10
            parts,extra = partition(x,y,ids)
            self.assertEqual(extra,1)
            self.assertEqual(list(map(len,parts.values())),[n*9//10,n//20,n//20])
            np.testing.assert_array_equal(np.sort(np.concatenate(list(parts.values()))),ids)
            for pos in parts.values():
                self.assertEqual(0 in pos,1 in pos)
                self.assertEqual(np.ptp(np.bincount(y[pos])),0)
            other,_ = partition(x[::-1],y[::-1],ids[::-1])
            for role in parts:
                np.testing.assert_array_equal(parts[role],np.sort(ids[::-1][other[role]]))

    def test_fit_excludes_held_out(self):
        x = np.random.default_rng(31).integers(0,256,size=(1100,3,4,4),dtype=np.uint8)
        ids = np.arange(0,1100,2)
        stats = fit(x,ids)
        np.testing.assert_allclose(stats["mean"],x[ids].mean((0,2,3))/255)
        np.testing.assert_allclose(stats["std"],x[ids].std((0,2,3))/255)
        x[1::2] = 255
        self.assertEqual(stats,fit(x,ids))

    def test_bad_ids(self):
        with self.assertRaises(ValueError):
            partition(np.arange(200),np.arange(200)%10,np.zeros(200))

    @staticmethod
    def evidence(failure=""):
        files = {}
        run = dict(commit=PRODUCER,stage="E5.11",mode="HOMO",rounds=192,clients=30,
                   aggregation="FedAvg",batch=64,epochs=2,window=[161,192],seeds=SEEDS,
                   datasets=DATASETS,reserved_test_accessed=failure=="test",
                   parameters={WIDTHS[k]:COUNTS[k] for k in WIDTHS})
        files["run.json"] = json.dumps(run).encode()
        proof = {}
        for d in DATASETS:
            for s in SEEDS:
                root = f"{d}-{s}-HOMO-ResNet20"
                proof[root] = [dict(round=i,metadata=True,predictions=True,
                               parameters=failure!="replay",confusions=True) for i in range(4)]
                for suffix in ("","-w4","-w8"):
                    for i in range(193):
                        files[f"{root}{suffix}/round-{i:03}.npz"] = b"fixture"
        if failure=="missing":
            files.popitem()
        files["replay.json"] = json.dumps(proof).encode()
        for fn,seeds in (("capacity.csv",SEEDS),("paired.csv",[None])):
            header = "dataset,seed,capacity,scope,accuracy32,macro_f1_32"
            lines = [f"{d},{s},{w},{scope},0.8,0.7" for d in DATASETS for s in seeds
                     for w in WIDTHS.values() for scope in SCOPES]
            if fn=="paired.csv":
                header = header.replace(",seed,",",")
                lines = [line.replace(",None,",",") for line in lines]
            if failure=="summary":
                lines.pop()
            files[fn] = "\n".join([header]+lines).encode()
        buf = io.BytesIO()
        with ZipFile(buf,"w") as z:
            for k,v in files.items():
                z.writestr(k,v)
            manifest = {k:hashlib.sha256(v).hexdigest() for k,v in files.items()}
            if failure=="digest":
                manifest["run.json"]="wrong"
            z.writestr("SHA256.json",json.dumps(manifest))
        return ZipFile(buf)

    def test_gate(self):
        with self.evidence() as z:
            self.assertEqual(gate(z)["commit"],PRODUCER)
        for reason in ("digest","replay","test","summary","missing"):
            with self.subTest(reason=reason),self.evidence(reason) as z,self.assertRaises(ValueError):
                gate(z)
