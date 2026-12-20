import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile, ZIP_DEFLATED
import freeze_ids as f


def fixtures(root, corrupt=False):
    inputs=[]
    for index in range(3):
        end=256 if index==2 else 192
        path=root/f"{index}.zip"
        hashes={}
        with ZipFile(path,"w",ZIP_DEFLATED) as z:
            env=dict(rounds=end,smoke=False,device="cuda",reserved_test_accessed=False,
                     source=inputs[-1][1] if inputs else None)
            z.writestr("run.json",f.encode(env))
            for d,s,mode,method,name in f.cases(index):
                arch,policy,e,w=f.CONFIG[d]
                widths=[w//4]*10+[w//2]*10+[w]*10 if index else [w]*30
                mark=dict(mode="IID" if mode=="HOMO" else mode,policy=policy,architecture=arch,
                          seed=s,settings=["SGD",.05,e,128],allocation="a",initial="b",manifest="c",
                          classes=["a","b"],train=300,development=20,python="",numpy="",torch="",
                          fedagghub="",gpu="",widths=widths,method=method,step=int(method=="FedRolex"))
                ctx=hashlib.sha256(f.encode([mark,[]]).encode()).hexdigest()
                pc={k:[.3,.7] for k in f.CLASS}
                pc["support"]=[10,10]
                clients=[dict(client=i,width=v,steps=1) for i,v in enumerate(widths)]
                row=dict(**dict.fromkeys(f.METRICS,.5),per_class=pc,context=ctx,
                         round_s=1,upload_bytes=120,download_bytes=120)
                history=[dict(**row,round=r,clients=clients if r else []) for r in range(end+1)]
                for k,obj in dict(manifest=mark,history=history,allocation=dict(allocation="a",alpha=.1),
                                  qualification=dict(replay=[])).items():
                    z.writestr(name+"/"+k+".json",f.encode(obj))
                for r in range(end+1):
                    hashes[f"{name}/round-{r:03}.npz"]="changed" if corrupt and index==2 and r==192 else "ok"
            z.writestr("SHA256.json",f.encode(hashes))
        inputs.append((path.name,f.sha(path)))
    return inputs


class Freeze(unittest.TestCase):
    def test_complete(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            pins=fixtures(root)
            protocol,t=f.collect(root,pins)
            self.assertEqual(len(t["windows"]),160)
            self.assertEqual(len(t["primary_means"]),12)
            self.assertEqual(len(t["sensitivity_means"]),4)
            self.assertEqual(t["primary"][0]["start"],161)
            self.assertEqual(t["sensitivity"][0]["start"],225)
            self.assertEqual(t["primary"][-1]["reference"],"HS")
            self.assertIsNone(t["cost"][0]["estimated_Wh"])
            self.assertTrue(f.export(root,protocol,t).is_file())
            for name,pin in pins:
                self.assertEqual(f.sha(root/name),pin)
            with self.assertRaisesRegex(ValueError,"Wrong archive"):
                f.collect(root,[(pins[0][0],"bad")])
    def test_changed_prefix(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaisesRegex(ValueError,"checkpoint prefix"):
                f.collect(root,fixtures(root,True))
