import io
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import e60p as p

Y=np.array([0,0,1,1])


def csv_text(rows):
    stream=io.StringIO()
    w=p.csv.DictWriter(stream,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue()


def data(ids):
    raw=io.BytesIO()
    np.savez(raw,truth=Y,source_ids=ids)
    return raw.getvalue()


def fixture(root):
    rows=[]
    for i,fields in enumerate(p.matrix()):
        order="shared" if fields[2]=="FedAvg" else "small,medium,large"
        if fields[2] in ("HeteroFL","FedRolex"):
            order+=",parent"
        rows.append(dict(zip(p.FIELDS,fields),experiment=str(i),initial="a",allocation="b",
                         archive="E60K" if fields[3] in ("Small","Medium") else p.HI,
                         model_order=order,mean256=1))
    cm=[[2,0],[0,2]]
    cols={k:[2,2] for k in ("support","tp","tn")}
    cols.update({k:[0,0] for k in ("fp","fn","fpr","fnr")})
    cols.update({k:[1,1] for k in ("precision","recall","f1")})
    metric=dict(confusion=cm,macro_f1=1,per_class=cols)
    histories={}
    for archive in p.PINS:
        with p.ZipFile(root/archive,"x",compression=p.ZIP_DEFLATED) as z:
            if archive==p.L:
                z.writestr("trajectories64.csv",csv_text([dict(r,mean97_128=1,mean225_256=1) for r in rows]))
            if archive==p.K:
                z.writestr("primary64.csv",csv_text(rows))
            if archive==p.HI:
                for d in p.WIDTH:
                    z.writestr("evidence/"+d+".npz",data(np.arange(4)))
            if archive in (p.HI,p.K):
                group=[r for r in rows if (r["archive"]==p.HI)==(archive==p.HI)]
                z.writestr("summary.csv",csv_text(group))
                for r in group:
                    path="evidence/"+r["experiment"]+"/"
                    labels=r["model_order"].split(",")
                    if len(labels) not in histories:
                        histories[len(labels)]="\n".join(p.json.dumps(dict(round=t,common_macro_f1=1,
                            metrics=dict.fromkeys(labels,metric))) for t in range(257))
                    z.writestr(path+"rounds.jsonl",histories[len(labels)])
                    z.writestr(path+"population.json",p.json.dumps(dict(classes=["a","b"])))
                    raw=io.BytesIO()
                    np.save(raw,np.tile(Y.astype("u1"),(257,len(labels),1)))
                    z.writestr(path+"predictions.npy",raw.getvalue())
    return {n:p.sha(root/n) for n in p.PINS}


class Tests(unittest.TestCase):
    def test_asymmetric_confusion(self):
        v=p.measures(np.array([[[3,1],[2,0]]]))
        self.assertAlmostEqual(v["recall"][0,0],.75)
        self.assertAlmostEqual(v["precision"][0,0],.6)
        self.assertAlmostEqual(v["f1"][0,0],2/3)
        self.assertAlmostEqual(v["fpr"][0,1],.25)

    def test_zero_predictions(self):
        v=p.measures(np.array([[[2,0],[2,0]]]))
        self.assertEqual(v["predicted"][0,1],0)
        self.assertEqual(v["precision"][0,1],0)
        self.assertEqual(v["fnr"][0,1],1)

    def test_bad_ids(self):
        with p.ZipFile(io.BytesIO(),"w") as z:
            z.writestr("evidence/d.npz",data([1,1,3,4]))
            with self.assertRaisesRegex(ValueError,"IDs"):
                p.development(z,"d")

    def test_swapped_predictions(self):
        rec=[dict(metrics=dict(shared=dict(confusion=[[2,0],[0,2]])))]*257
        pred=np.tile(Y,(257,1))
        pred[99]=[0,1,0,1]
        with self.assertRaisesRegex(ValueError,"round 99"):
            p.check_series(rec,"shared",pred,Y,2,"run")

    def test_corrupt_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=p.Path(tmp)
            (root/p.HI).write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError,"checksum"):
                p.run(root)
            self.assertEqual(len(list(root.iterdir())),1)

    def test_full_repeat(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=p.Path(tmp)
            pins=fixture(root)
            with patch.object(p,"PINS",pins),patch("builtins.print"):
                first=p.run(root)
                digest=p.sha(first)
                second=p.run(root)
            self.assertNotEqual(first,second)
            self.assertEqual(p.sha(first),digest)
            self.assertEqual({n:p.sha(root/n) for n in pins},pins)
            with p.ZipFile(first) as a,p.ZipFile(second) as b:
                for n in a.namelist():
                    self.assertEqual(a.read(n),b.read(n))
                info=p.json.loads(a.read("verification.json"))
                self.assertEqual(info["matrices"],160*257)
                self.assertEqual(info["rows"]["windows"],576)
                rows=p.table(a,"matched.csv")
                self.assertEqual(len(rows),480)
                self.assertTrue(all(float(r["clean_f1_gap_pp"])==0 for r in rows))
