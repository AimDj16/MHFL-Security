import csv
import hashlib
import io
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import e60r as r
from e60m import matrix


def controls():
    return [dict(dataset=d, seed=s, condition=c, method=m, capacity=a,
                 first=1,last=128,median=i+1,rebuilt_median=i+1)
            for i,(d,s,c,m,a) in enumerate(t for t in matrix() if t[3]=="FedAvg")]


class Tests(unittest.TestCase):
    def test_weighting_and_exclusions(self):
        rows = controls()
        rows += [dict(rows[0],method="FedDF",median=999),dict(rows[1],first=129,last=256)]
        refs, selected = r.references(rows)
        self.assertEqual([x["reference"] for x in refs],[6.5,18.5])
        self.assertEqual(len(selected),24)

    def test_missing_duplicate(self):
        rows = controls()
        for bad in (rows[:-1],rows[:-1]+[rows[-2]]):
            with self.assertRaises(ValueError):
                r.references(bad)

    def test_zero_reference(self):
        with self.assertRaises(ValueError):
            r.references([dict(x,median=0,rebuilt_median=0) for x in controls()])

    def test_duplicate_round(self):
        row = dict.fromkeys(r.FIELDS,"example")
        row["round"] = 1
        with self.assertRaises(ValueError):
            r.indexed([row,row], True)

    def test_corrupt_and_zero(self):
        a = np.array([0.,2.])
        row = dict(l2_mean=1,l2_sd=1,rms_mean=.5,zeros=1,base_l2=1)
        self.assertEqual(r.reconcile(row,a,4),.5)
        for k,v in (("rms_mean",.6),("zeros",0),("base_l2",float("nan"))):
            with self.assertRaises(ValueError):
                r.reconcile(dict(row,**{k:v}),a,4)

    def test_seal(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)/"audit"
            reports = {"data":[{"value":1}]}
            path,h = r.publish(out,reports,{},"fixture")
            with self.assertRaises(FileExistsError):
                r.publish(out,reports,{},"fixture")
            self.assertEqual(r.sha(path),h)

    def test_final_check_on_failure(self):
        with patch.object(r,"snapshot",return_value={}) as verify, patch.object(
                r,"analyse",side_effect=ValueError("bad input")):
            with self.assertRaisesRegex(ValueError,"bad input"):
                r.run(Path("."),"test")
            self.assertEqual(verify.call_count,2)

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as td, patch.object(r,"PINS",{}):
            root = Path(td)
            q = root/"E60Q-PC02-fixture"
            q.mkdir()
            files = [{"file":str(i)+".zip"} for i in range(64)]
            for f in files:
                (q/f["file"]).write_bytes(b"fixture")
            (q/"verification.json").write_text(json.dumps(dict(status="PASS",reports=files,pins={})))
            lines = [r.sha(p)+"  "+p.name for p in q.iterdir()]
            (q/"SHA256SUMS.txt").write_text("\n".join(lines))
            r.snapshot(root)
            (q/"1.zip").write_bytes(b"different")
            with self.assertRaises(ValueError):
                r.snapshot(root)


def write_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def fixtures(root):
    dims, rounds, index = [], [], []
    with ZipFile(root/r.HI,"x",ZIP_DEFLATED) as hi, ZipFile(root/r.K,"x",ZIP_DEFLATED) as k:
        summaries = {hi:[],k:[]}
        for i,(d,s,c,m,a) in enumerate(matrix()):
            z = k if a in r.CAPS[:2] else hi
            name = "synthetic-"+str(i)
            owner = np.arange(30,dtype="<i8")
            digest = hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
            row = dict(dataset=d,seed=s,condition=c,method=m,capacity=a,experiment=name,
                       allocation=digest,initial="init",archive="E60K" if z is k else r.HI)
            summaries[z].append(row)
            index.append(row)
            tiers = np.random.default_rng([int(s),90]).permutation(np.repeat(np.arange(3),10))
            widths = [r.WIDTH[d]//j for j in (4,2,1)]
            ws = [widths[t] for t in tiers] if a=="Mixed" else [widths[r.CAPS.index(a)]]*30
            prefix = "evidence/"+name+"/"
            z.writestr(prefix+"population.json",json.dumps(dict(widths=ws,counts=[[1,0]]*30,classes=["a","b"])))
            buf = io.BytesIO()
            np.save(buf,owner)
            z.writestr(prefix+"owner.npy",buf.getvalue())
            ns = {w:r.dim(r.architecture(d,w)) for w in set(ws)}
            tags = {}
            for w,n in ns.items():
                tag = dict(row,capacity=r.CAPS[widths.index(w)])
                tags[w] = tag
                dims.append(dict(tag,trainable=n,transmitted=n,bytes_per_model=4*n))
            with z.open(prefix+"rounds.jsonl","w") as f:
                f.write(b'{"round":0,"clients":[]}\n')
                for t in range(1,257):
                    x = (t if m=="FedAvg" else 999) / 65536
                    clients = [dict(id=j,width=w,samples=1,l2=x*math.sqrt(ns[w]),rms=x)
                               for j,w in enumerate(ws)]
                    f.write((json.dumps(dict(round=t,clients=clients,
                        model_bytes_each_way=4*sum(ns[w] for w in ws)))+"\n").encode())
                    for w,n in ns.items():
                        rounds.append(dict(tags[w],round=t,base_l2=1,l2_mean=x*math.sqrt(n),
                                           rms_mean=x,l2_sd=0,zeros=0))
        for z in summaries:
            z.writestr("summary.csv",write_csv(summaries[z]))
        k.writestr("primary64.csv",write_csv(index))
    with ZipFile(root/r.N,"x",ZIP_DEFLATED) as z:
        files = {"dimensions.csv":write_csv(dims),"rounds.csv":write_csv(rounds)}
        for name,data in files.items():
            z.writestr(name,data)
        z.writestr("SHA256.json",json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()}))


class FullMatrix(unittest.TestCase):
    def test_full_matrix(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fixtures(root)
            before = {p:r.sha(p) for p in root.iterdir()}
            reports = r.analyse(root)
            self.assertEqual([x["reference"] for x in reports["references"]],[64.5/65536]*2)
            self.assertEqual(len(reports["windows"]),720)
            self.assertEqual(before,{p:r.sha(p) for p in root.iterdir()})
