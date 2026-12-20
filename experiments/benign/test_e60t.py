import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
import e60t as t
from test_e60p import fixture, csv_text


class Tests(unittest.TestCase):
    def test_asymmetric(self):
        cm=np.array([[[1,2,3],[4,1,0],[0,0,2]]])
        a,b,c,n=t.counts(cm,0,1)
        self.assertEqual((a[0],b[0],c[0],n),(1,2,3,6))
        self.assertEqual(t.counts(cm,1,0)[1][0],4)

    def test_invalid_direction_and_support(self):
        with self.assertRaises(ValueError):
            t.counts(np.ones((1,2,2),int),1,1)
        with self.assertRaises(ValueError):
            t.counts(np.array([[[1,1],[1,1]],[[0,1],[1,1]]]),0,1)

    def test_eligibility(self):
        for d,(a,source,b,target) in t.CANDIDATES.items():
            for label in (a,b):
                rows=[dict(dataset=d,class_id=i,class_name=name,support=int(i==label),
                           records=1,development_sha256="h") for i,name in
                      enumerate(["a","b",source,target])]
                _,r=t.mapping(d,rows,np.array([label]),"h")
                self.assertEqual(r["directional_status"],"MEASURABLE" if label==a else "UNAVAILABLE")
                self.assertEqual(r["target_recall_available"],label==b)
                rows[a]["class_name"]="changed"
                with self.assertRaisesRegex(ValueError,"direction mismatch"):
                    t.mapping(d,rows,np.array([label]),"h")

    def test_seed_coverage(self):
        row=dict(dataset="d",condition="HS",method="FedAvg",capacity="Small",source="s",
                 target="t",start=97,end=128,seed="42",directional_pct=0)
        for bad in ([row],[row,row]):
            with self.assertRaises(ValueError):
                t.paired(bad)
        other=dict(row,seed="211",directional_pct=25)
        self.assertEqual(t.paired([row,other])[0]["mean_pct"],12.5)
        self.assertIsNone(t.paired([row,dict(other,directional_pct=None)])[0]["mean_pct"])

    def test_input_drift(self):
        with patch.object(t,"snapshot",side_effect=[{},{"x":1}]), patch.object(t,"audit"),                patch.object(t,"publish") as write:
            with self.assertRaisesRegex(ValueError,"Input drift"):
                t.run(Path("."),"fixture")
            write.assert_not_called()

    def test_error_still_checks(self):
        with patch.object(t,"snapshot",return_value={}) as verify, patch.object(
                t,"audit",side_effect=ValueError("broken")):
            with self.assertRaisesRegex(ValueError,"broken"):
                t.run(Path("."),"fixture")
            self.assertEqual(verify.call_count,2)

    def test_full_matrix(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            pins=fixture(root)
            with ZipFile(root/t.HI) as hi, ZipFile(root/t.K) as k, ZipFile(root/t.p.L) as old:
                tables=t.p.audit(hi,k,old)
                refs=[]
                for row in t.index(k):
                    name=t.K if row["archive"]=="E60K" else t.HI
                    refs.append(dict(row,clean_id=row["experiment"],allocation_sha256=row["allocation"],
                                     initial_sha256=row["initial"],archive_sha256=pins[name],
                                     development_sha256=t.p.development(hi,row["dataset"])[1]))
                    refs[-1]["archive"]=name
            with ZipFile(root/t.P,"x") as z:
                for key in ("support","windows"):
                    z.writestr(key+".csv",csv_text(tables[key]))
            with ZipFile(root/t.S,"x") as z:
                z.writestr("clean_references.csv",csv_text(refs))
                z.writestr("verification.json",json.dumps(dict(revision=t.S_REV,inputs=pins,
                                                               release_authorised=False)))
            before={p:t.sha(p) for p in root.iterdir()}
            with patch.object(t,"CANDIDATES",{d:(0,"a",1,"b") for d in t.p.WIDTH}), patch.object(
                    t.s,"PINS",pins),patch.object(t.s,"verify_inputs",return_value=pins),patch.object(
                    t,"S_HASH",t.sha(root/t.S)):
                path=t.run(root,"fixture")
                with ZipFile(path) as z:
                    self.assertEqual(len(t.table(z,"seed_pairs.csv")),144)
                    windows=t.table(z,"windows.csv")
                    self.assertEqual(len(windows),288)
                    self.assertTrue(all(float(r["directional_pct"])==0 for r in windows))
                    self.assertFalse(json.loads(z.read("verification.json"))["registration_final"])
                self.assertEqual(before,{p:t.sha(p) for p in before})
                with self.assertRaises(FileExistsError):
                    t.publish(path.with_suffix(""),{},{},"test")
            with self.assertRaisesRegex(ValueError,"checksum"):
                t.snapshot(root)
