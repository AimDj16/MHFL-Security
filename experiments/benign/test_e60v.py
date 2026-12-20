"""Synthetic archive tests. No workstation data required."""
import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import e60v as v
from test_e60s import mock_clean


def archive(path,meta,**files):
    files["verification.json"]=meta
    hashes={}
    with ZipFile(path,"x") as z:
        for name,obj in files.items():
            if name.endswith(".csv"):
                f=io.StringIO()
                w=csv.DictWriter(f,fieldnames=list(obj[0]))
                w.writeheader()
                w.writerows(obj)
                data=f.getvalue().encode()
            else:
                data=v.encode(obj)
            hashes[name]=v.digest(data)
            z.writestr(name,data)
        z.writestr("SHA256.json",v.encode(hashes))


class Consolidation(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.out=self.root/"E60V-test"
        self.policy,self.reg=v.decisions()
        self.clean=[dict(**r,allocation_sha256="fixture",q_host="fixture",development_sha256=r["dataset"]) for r in mock_clean()]
        self.classes=[]
        self.eligible=[]
        self.windows=[]
        for pair in self.reg["directions"]:
            d=pair["dataset"]
            names=["a","b",pair["source"]["name"],pair["target"]["name"]]
            e=dict(dataset=d,development_sha256=d,directional_status="MEASURABLE",
                   vocabulary_sha256=v.digest(v.encode(names)))
            for role in ("source","target"):
                e[role]=pair[role]["name"]
                e[role+"_id"]=str(pair[role]["id"])
                e[role+"_support"]=str(pair[role]["support"])
            self.eligible.append(e)
            for i,name in enumerate(names):
                self.classes.append(dict(dataset=d,class_name=name,class_id=i,development_sha256=d,
                    support=[1,1,e["source_support"],e["target_support"]][i]))
            for w in pair["clean_windows"]:
                rates=iter([w["min_pct"]]+[w["median_pct"]]*70+[w["max_pct"]])
                for r in self.clean:
                    if r["dataset"]!=d:
                        continue
                    for cap in v.CAPS if r["capacity"]=="Mixed" else [r["capacity"]]:
                        self.windows.append(dict(r,capacity=cap,start=w["first"],end=w["last"],
                            directional_pct=next(rates),source=e["source"],target=e["target"]))

    def test_binding_rejects_drift(self):
        args=(self.reg,self.clean,self.eligible,self.classes,self.windows)
        self.assertEqual(len(v.bind(*args)),2)
        for row,key,val in [(self.eligible[0],"target_id","2"),(self.classes[2],"support",1),
                            (self.clean[0],"development_sha256","bad"),
                            (self.windows[0],"directional_pct",99)]:
            with patch.dict(row,{key:val}), self.assertRaises(ValueError):
                v.bind(*args)
        with self.assertRaises(ValueError):
            v.bind(*args[:-1],self.windows[:-1]+self.windows[:1])

    def test_policy_line_endings_and_tamper(self):
        p=self.root/"copy"
        p.write_bytes(v.encode(self.policy)+b"\r\n")
        h=v.digest(v.encode(self.policy)+b"\n")
        self.assertEqual(v.record(p,h),self.policy)
        p.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            v.record(p,h)

    def test_duplicate_id(self):
        rows=v.s.registry(self.clean)
        rows[-1]=rows[-2]
        with self.assertRaises(ValueError):
            v.readiness(self.policy,rows,{d:self.reg for d in v.WIDTH})

    def test_drift_and_error(self):
        for error in (None,RuntimeError("fixture")):
            with patch.object(v,"snapshot",side_effect=[{},{"x":"changed"}]) as snaps, \
                 patch.object(v,"audit",side_effect=error),self.assertRaisesRegex(ValueError,"Input drift"):
                v.run(self.root,self.out,"test")
            self.assertEqual(snaps.call_count,2)
            self.assertFalse(self.out.exists())

    def test_bad_inventory(self):
        f=self.root/"fixture.zip"
        archive(f,{})
        with ZipFile(f,"a") as z:
            z.writestr("unexpected",b"x")
        with ZipFile(f) as z,self.assertRaises(ValueError):
            v.inventory(z)

    def prepare(self):
        root=self.root
        with patch.object(v.s,"clean_rows",return_value=self.clean):
            v.s.publish((root/v.t.S).with_suffix(""),*v.s.audit(root),{},v.t.S_REV)
        archive(root/v.u.T,dict(revision=v.u.T_REV,inputs={},development_only=True,release_authorised=False),
                **{"eligibility.csv":self.eligible,"vocabulary.csv":self.classes,"windows.csv":self.windows})
        jobs=[dict(r,experiment=r["clean_id"]) for r in self.clean]
        archive(root/v.s.K,{},**{"primary64.csv":jobs})
        refs={d:dict(reference=x,histories=12,history_rounds=1536) for d,x in v.u.REF.items()}
        archive(root/v.s.R,{},**{"references.csv":[dict(x,dataset=d) for d,x in refs.items()]})
        files={"fixtures.json":v.u.fixtures(),"references.json":refs}
        for version in ("8","9"):
            files["runtime-"+version+".json"]=dict(host="fixture",deterministic=True,fedagghub="0.1.0.dev"+version)
        for r in v.u.selection(jobs):
            m=r["method"]
            files[r["experiment"]+".json"]=dict(r,exact_tensor_checks=5,runtime="9" if m in v.MULTI else "8",
                outputs_checked=1 if m=="FedAvg" else 3 if m in v.MULTI else 4)
        inputs={v.u.T:v.sha(root/v.u.T)}
        for i in range(4):
            f=root/f"original{i}.zip"
            f.write_bytes(bytes([i]))
            inputs[f.name]=v.sha(f)
        archive(root/v.U,dict(status="PASS",revision=v.U_REV,prior_evidence_unchanged=True,inputs=inputs,
                host="fixture",seed=42,replay_rounds=[128,129,130],reference_controls=24,cross_host="UNTESTED",
                images="UNTESTED",release_authorised=False,replay_histories=16,tensor_comparisons=80,
                outputs_per_checkpoint=40),**files)

    def test_full_report(self):
        self.prepare()
        with patch.object(v,"U_HASH",v.sha(self.root/v.U)),patch.object(v.u,"T_HASH",v.sha(self.root/v.u.T)), \
             patch.object(v.t,"snapshot",side_effect=lambda root:{}),patch.object(v.s,"clean_rows",return_value=self.clean), \
             patch.object(v,"decisions",return_value=(self.policy,self.reg)):
            v.run(self.root,self.out,"fixture")
            path=self.out.with_suffix(".zip")
            before=v.sha(path)
            with ZipFile(path) as z:
                self.assertFalse(v.inventory(z)["release_authorised"])
                rows=v.table(z,"logical_links.csv")
                self.assertEqual(len(rows),576)
                self.assertEqual(sum(bool(r["registration_id"]) for r in rows),192)
                self.assertTrue(all(r["status"]=="HOLD" for r in rows))
                self.assertEqual(len(v.table(z,"readiness_matrix.csv")),6)
            with self.assertRaises(ValueError):
                v.run(self.root,self.out,"fixture")
            self.assertEqual(v.sha(path),before)
            (self.root/"original1.zip").write_bytes(b"drift")
            with self.assertRaises(ValueError):
                v.snapshot(self.root)

    def test_reference_drift(self):
        self.prepare()
        self.policy["clean_rms_reference"]["ton-iot"]="0"
        with self.assertRaisesRegex(ValueError,"RMS reference drift"):
            v.qualification(self.root,self.policy)
