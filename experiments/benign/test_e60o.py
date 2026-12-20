import io
import tempfile
import unittest
from unittest.mock import patch

import e60o as o


def csv_text(rows):
    stream = io.StringIO()
    w = o.csv.DictWriter(stream,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue()


def history(shared, period):
    names = ["shared"] if shared else ["small","medium","large"]
    return [dict(round=t,common_macro_f1=x,metrics={k:dict(macro_f1=x) for k in names},
                 axes={"phase":t%period})
            for t in range(257) for x in [0 if t==0 else .5 if t<=128 else .8]]


def fixtures(root):
    rows = []
    for i,fields in enumerate(o.matrix()):
        rows.append(dict(zip(o.FIELDS,fields),experiment=str(i),initial="a",allocation="b",
                         archive="E60K" if fields[3] in ("Small","Medium") else o.HI,mean256=.8))
    for archive in o.PINS:
        with o.ZipFile(root/archive,"x") as z:
            if archive == o.L:
                z.writestr("trajectories64.csv",csv_text([dict(r,mean97_128=.5,mean225_256=.8)
                                                          for r in rows]))
            if archive == o.K:
                z.writestr("primary64.csv",csv_text(rows))
            if archive in (o.HI,o.K):
                subset=[r for r in rows if (r["archive"]==o.HI)==(archive==o.HI)]
                z.writestr("summary.csv",csv_text(subset))
                for r in subset:
                    hist=history(r["method"]=="FedAvg",o.WIDTH[r["dataset"]])
                    z.writestr("evidence/"+r["experiment"]+"/rounds.jsonl",
                               "\n".join(map(o.json.dumps,hist)))
    return {name:o.sha(root/name) for name in o.PINS}


class Tests(unittest.TestCase):
    def test_trend_endpoints(self):
        for w in o.WINDOWS:
            r=o.variability(o.np.arange(1.,129.),w)
            self.assertEqual(r["endpoints"],97)
            self.assertAlmostEqual(r["mean_pct"],80-(w-1)/2)
            self.assertAlmostEqual(r["slope_pp_per_round"],1)
            self.assertLess(r["detrended_sd_pp"],1e-10)

    def test_smoothing(self):
        x=o.np.tile([48.,52.],64)
        self.assertGreater(o.variability(x,1)["residual_gt_1pp_pct"],99)
        for w in o.WINDOWS[1:]:
            self.assertEqual(o.variability(x,w)["max_abs_residual_pp"],0)

    def test_rotation(self):
        for p in (32,128):
            y=o.np.cos(2*o.np.pi*o.np.arange(256)/p)
            for r in o.rotation(y,p):
                self.assertAlmostEqual(r["matched_corr"],1)
                self.assertGreater(r["half_shift_rmse_pp"],r["matched_rmse_pp"])
        self.assertIsNone(next(o.rotation(o.np.ones(256),128))["matched_corr"])

    def test_bad_records(self):
        row=dict(experiment="probe",method="FedRolex",dataset="5g-nidd")
        for field,value in [("round",99),("common_macro_f1",.4),("axes",{})]:
            rec=history(False,32)
            rec[1][field]=value
            with self.assertRaises(ValueError):
                o.delivered(rec,row)
        rec=history(False,32)
        rec[42]["metrics"]["large"]["macro_f1"]=float("nan")
        with self.assertRaises(ValueError):
            o.delivered(rec,row)

    def test_integrity_failure(self):
        with tempfile.TemporaryDirectory() as path:
            root=o.Path(path)
            (root/o.HI).write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError,"checksum"):
                o.run(root)
            self.assertEqual(len(list(root.iterdir())),1)

    def test_full_matrix_and_repeat(self):
        with tempfile.TemporaryDirectory() as path:
            root=o.Path(path)
            pins=fixtures(root)
            with patch.object(o,"PINS",pins),patch("builtins.print"):
                first=o.run(root)
                digest=o.sha(first)
                second=o.run(root)
            self.assertNotEqual(first,second)
            self.assertEqual(o.sha(first),digest)
            self.assertEqual({n:o.sha(root/n) for n in pins},pins)
            with o.ZipFile(first) as a, o.ZipFile(second) as b:
                for name in a.namelist():
                    self.assertEqual(a.read(name),b.read(name))
                self.assertEqual(len(o.table(a,"summary.csv")),40)
                rows=o.table(a,"variability.csv")
                self.assertEqual(len(rows),1664)
                for r in rows:
                    self.assertAlmostEqual(float(r["mean_pct"]),50 if r["phase_start"]=="1" else 80)
