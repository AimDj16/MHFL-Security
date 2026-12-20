import csv
import io
import json
import hashlib
import unittest
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import numpy as np
import e60m as m


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for n in m.PINS:
            (self.root / n).write_bytes(b"fixture")

    def fixture(self, fault=None):
        rows = []
        with ZipFile(self.root/m.HI, "w") as hi, ZipFile(self.root/m.K, "w") as k:
            for i,(d,s,c,method,a) in enumerate(m.matrix()):
                large = m.WIDTH[d]
                if a=="Mixed":
                    widths=np.random.default_rng([int(s),90]).permutation(
                        np.repeat([large//4,large//2,large],10)).tolist()
                else:
                    widths=[dict(Small=large//4,Medium=large//2,Large=large)[a]]*30
                z = k if a in m.CAPS[:2] else hi
                owner = np.repeat(np.arange(30,dtype="<i4"),2)
                digest = hashlib.sha256(owner.tobytes()).hexdigest()
                counts = [[1,1] for _ in range(30)]
                if c in ("HS","HSM"):
                    counts = [[2,0]]*15 + [[0,2]]*15
                if i==0:
                    if fault=="width": widths[0]=0
                    if fault=="owner": owner[0]=1
                    if fault=="counts": counts[:2]=[[2,0],[0,2]]
                    if fault=="size": counts[0]=[1,0]
                key = str(i)
                rows.append(dict(experiment=key, archive="E60K" if z is k else m.HI,
                    dataset=d, seed=s, condition=c, method=method, capacity=a,
                    allocation=digest, initial="test"))
                prefix="evidence/"+key+"/"
                z.writestr(prefix+"population.json", json.dumps(dict(
                    classes=["A","B"], widths=widths, counts=counts)))
                buf=io.BytesIO()
                np.save(buf,owner,allow_pickle=False)
                z.writestr(prefix+"owner.npy",buf.getvalue())
            for z,fn,items in [(k,"primary64.csv",rows[1:] if fault=="missing" else rows),
                              (hi,"summary.csv",[r for r in rows if r["archive"]==m.HI]),
                              (k,"summary.csv",[r for r in rows if r["archive"]=="E60K"])]:
                buf=io.StringIO()
                w=csv.DictWriter(buf, fieldnames=rows[0].keys())
                w.writeheader()
                w.writerows(items)
                z.writestr(fn,buf.getvalue())
        return {n:m.sha(self.root/n) for n in m.PINS}

    def test_full_run_and_repeat(self):
        pins=self.fixture()
        with patch.object(m,"PINS",pins), redirect_stdout(io.StringIO()):
            a=m.run(self.root)
            b=m.run(self.root)
        self.assertNotEqual(a,b)
        self.assertEqual(pins,{n:m.sha(self.root/n) for n in pins})
        with ZipFile(a) as z:
            self.assertEqual(len(m.table(z,"clients.csv")),240)
            self.assertEqual(len(m.table(z,"provenance.csv")),64)
            self.assertEqual(len(m.table(z,"seed_comparison.csv")),32)
            summary=m.table(z,"summary.csv")
            self.assertEqual(len(summary),32)
            for r in summary:
                iid=r["regime"]=="IID"
                self.assertEqual(float(r["median_tv"]),0 if iid else 0.5)
                self.assertEqual(int(r["clients_missing_any"]),0 if iid else int(r["clients"]))

    def test_corrupt_input(self):
        pins=self.fixture()
        (self.root/m.HI).write_bytes(b"changed")
        with patch.object(m,"PINS",pins), self.assertRaisesRegex(ValueError,"Archive mismatch"):
            m.run(self.root)
        self.assertFalse(list(self.root.glob("E60M-*")))

    def test_reject_drift(self):
        for problem,pattern in [('width','width mismatch'),('owner','owner/count'),
                                ('counts','pairing drift'),('size','owner/count'),
                                ('missing','primary matrix')]:
            with self.subTest(problem=problem):
                self.fixture(problem)
                with ZipFile(self.root/m.HI) as hi, ZipFile(self.root/m.K) as k:
                    with self.assertRaisesRegex(ValueError,pattern):
                        m.read_populations(hi,k)

    def test_zero_support(self):
        matrix=np.array([[2,0]]*10+[[1,1]]*20)
        result=m.describe({('test',s,'IID'):('test',matrix,['a','b'],np.repeat(range(3),10))
                           for s in ('42','211')})
        self.assertEqual(result["summary"][0]["absent_classes"],1)
        self.assertEqual(result["group_classes"][1]["clients_missing"],10)
        self.assertEqual(result["group_classes"][1]["share_of_class"],0)


if __name__ == "__main__":
    unittest.main()
