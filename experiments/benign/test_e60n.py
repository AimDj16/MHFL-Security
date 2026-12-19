from contextlib import redirect_stdout
import io
import json
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import e60n as n


def arrays(shape, prefix=""):
    result={}
    for i,(a,b) in enumerate(zip(shape,shape[1:])):
        result[prefix+str(2*i)+".weight"]=np.ones((b,a),"f4")
        result[prefix+str(2*i)+".bias"]=np.ones(b,"f4")
    return result


def axes(shape, sub, t):
    return [[(j+(0 if i==len(shape)-1 else t))%shape[i] for j in range(size)]
            for i,size in enumerate(sub[1:],1)]


class Tests(unittest.TestCase):
    def test_dimensions(self):
        for d,expected in [("5g-nidd",[801,1593,3177]),("ton-iot",[28922,58858,121802])]:
            for s,number in zip((4,2,1),expected):
                shape=n.architecture(d,n.WIDTH[d]//s)
                self.assertEqual(n.dim(shape),number)
                self.assertEqual(sum(v.size for v in arrays(shape).values()),number)

    def test_partial(self):
        d="ton-iot"
        shape=n.architecture(d,128)
        ck=arrays(shape)
        ck["0.bias"][0]=5
        for method in n.PARTIAL:
            coverage={}
            for t in (0,1,127,128,255):
                offset=t if method=="FedRolex" else 0
                sub=n.architecture(d,32)
                row=dict(round=t,dispatch=t+1,axes={"32":axes(shape,sub,offset)})
                norm=n.dispatch_norms(ck,d,method,[32],row,coverage)[32]
                self.assertAlmostEqual(norm**2,n.dim(sub)+(24 if 0 in row["axes"]["32"][0] else 0))
            row["axes"]["32"][0].reverse()
            with self.assertRaisesRegex(ValueError,"Coordinate"):
                n.dispatch_norms(ck,d,method,[32],row,coverage)

    def test_client_checks(self):
        row=dict(clients=[dict(id=i,samples=2,width=8,l2=2,rms=1) for i in range(30)],
                 model_bytes_each_way=480)
        def read():
            return n.client_values(row,[8]*30,[2]*30,{8:4})
        self.assertEqual(read().sum(),60)
        row["model_bytes_each_way"]=481
        with self.assertRaisesRegex(ValueError,"Payload"):
            read()
        row["model_bytes_each_way"]=480
        row["clients"][0]["rms"]=2
        with self.assertRaisesRegex(ValueError,"L2/RMS"):
            read()

    def test_seed_statistics(self):
        x=np.array([[0.,2.],[2.,4.]])
        tag=dict(dataset="d",method="m",condition="c",capacity="Small",first=1,last=2)
        a=n.summarise(dict(tag,seed=42),x,np.ones(2),4)
        self.assertEqual((a["zero_count"],a["rms_mean"],a["mean_within_round_sd"]),(1,1.,1.))
        with self.assertRaisesRegex(ValueError,"Seed pairing"):
            n.compare([a])
        b=n.summarise(dict(tag,seed=211),x*2,np.ones(2),4)
        self.assertEqual(n.compare([a,b])[0]["l2_mean"],3)

    def test_archived_trajectory(self):
        for method in ("FedAvg","HeteroFL","FedRolex","ClusterFedAvg","FedDF","DCFL-S4"):
            with self.subTest(method=method):
                self.audit_fixture(method)

    def audit_fixture(self,method):
        d="5g-nidd"
        ws=[8] if method=="FedAvg" else [8,16,32]
        widths=np.repeat(ws,30//len(ws)).tolist()
        shape=n.architecture(d,32)
        states={}
        if method in n.PARTIAL:
            states=arrays(shape)
        else:
            for w in ws:
                states.update(arrays(n.architecture(d,w),"" if method=="FedAvg" else str(w)+"/"))
        dims=[n.dim(n.architecture(d,w)) for w in widths]
        pop=dict(widths=widths,counts=[[1]*9]*30,classes=list(range(9)))
        rows=[]
        data=io.BytesIO()
        with ZipFile(data,"w") as z:
            z.writestr("evidence/job/population.json",json.dumps(pop))
            for t in range(257):
                if t<256:
                    buf=io.BytesIO()
                    np.savez(buf,**states,record=json.dumps(dict(context="test",round=t)))
                    z.writestr(f"training/job/round-{t:03}.npz",buf.getvalue())
                maps={}
                if method in n.PARTIAL:
                    maps={str(w):axes(shape,n.architecture(d,w),t if method=="FedRolex" else 0) for w in ws}
                clients=[dict(client=i,n=9,width=w,l2=t,rms=t/np.sqrt(dims[i]))
                         for i,w in enumerate(widths)] if t else []
                rows.append(json.dumps(dict(round=t,dispatch=t+1,axes=maps,clients=clients,
                                            model_bytes_each_way=4*sum(dims) if t else 0)))
            z.writestr("evidence/job/rounds.jsonl","\n".join(rows))
        reports=defaultdict(list)
        with ZipFile(data) as z:
            n.trajectory(z,dict(experiment="job",dataset=d,method=method),reports)
        self.assertEqual(len(reports["rounds"]),256*len(ws))
        self.assertEqual([r["l2_mean"] for r in reports["windows"][:5]],[128.5,64.5,192.5,112.5,240.5])
        self.assertAlmostEqual(reports["rounds"][0]["base_l2"]**2,801)
        if method in n.PARTIAL:
            self.assertEqual(reports["dimensions"][0]["distinct_parent_coordinates"],
                             801 if method=="HeteroFL" else 3177)

    def test_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=root/n.HI
            p.write_bytes(b"mismatch")
            with self.assertRaisesRegex(ValueError,"SHA256"):
                n.run(root)
            self.assertEqual(list(root.iterdir()),[p])
            with redirect_stdout(io.StringIO()):
                target=n.save(root,{"test":[dict(n=1)]})
            self.assertEqual(Path(str(target)+".sha256").read_text().split()[0],n.sha(target))
            self.assertEqual(p.read_bytes(),b"mismatch")


if __name__=="__main__":
    unittest.main()
