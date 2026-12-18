"""Audit the pinned three-round PC02 pilot without changing the training checkout."""
import hashlib, io, json, math, sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import numpy as np

PIN="7a68b20d65f40e2ef926f5435332b28ffba807ce0e8f35683f90eba070a0e87f"
ORDER=["small","medium","large"]
METHODS=["ClusterFedAvg","FedDF","DCFL-S4"]


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def model_hash(z,w):
    h=hashlib.sha256()
    prefix=str(w)+"/"
    fields=sorted(k for k in z.files if k.startswith(prefix))
    check(fields,"Missing delivered state")
    for key in fields:
        v=z[key]
        check(v.dtype==np.float32 and np.isfinite(v).all(),"Invalid tensor")
        header=json.dumps([key[len(prefix):],"torch.float32",list(v.shape),v.nbytes]).encode()
        h.update(len(header).to_bytes(8,"big"))
        h.update(header)
        h.update(v.tobytes())
    return h.hexdigest()


def correct(cm,k,n):
    a=np.asarray(cm)
    check(a.shape==(k,k) and a.dtype.kind in 'iu' and a.min()>=0 and a.sum()==n,"Validation matrix")
    return int(np.trace(a))


def decisions(rep,samples,k,n,kd,seed,r,hashes):
    rows=rep["decisions"]
    check([v["source"] for v in rows]==ORDER and rep["round_id"]==r and rep["metric"]=="accuracy"
          and rep["seed"]==seed and rep["kd_size"]==kd,"S4 context")
    values=[correct(v["before"],k,n) for v in rows]
    ties=[s for s,v in zip(ORDER,values) if v==max(values)]
    check(rep["teacher"]==ties[0] and rep["ties"]==ties,"Teacher selection")
    support=np.sum(rows[0]["before"],axis=1)
    for j,v in enumerate(rows):
        s=v["source"]
        check(v["samples"]==samples[s] and np.array_equal(np.sum(v["before"],axis=1),support),"Support")
        action="teacher"
        if s!=ties[0]:
            score=correct(v["candidate"],k,n)
            check(np.array_equal(np.sum(v["candidate"],axis=1),support),"Candidate support")
            action="accept" if score>=values[j] else "restore"
            rng=np.random.Generator(np.random.PCG64(seed+1000*r+j))
            h=hashlib.sha256()
            for _ in range(3):
                h.update(rng.permutation(kd).astype("<i8").tobytes())
            check(v["seed"]==seed+1000*r+j and v["steps"]==3*((kd+255)//256)
                  and len(v["loss"])==3 and all(map(math.isfinite,v["loss"]))
                  and v["order_hash"]==h.hexdigest(),"KD schedule")
        else:
            check(not v["candidate"] and v["steps"]==0 and not v["loss"],"Teacher trained")
        wanted=v["candidate_hash"] if action=="accept" else v["pre_hash"]
        check(v["action"]==action and hashes[s]==v["delivered_hash"]==wanted,"Decision or delivered state")
    return ties[0],[v["action"] for v in rows]


def audit(path):
    with path.open("rb") as f:
        check(hashlib.file_digest(f,"sha256").hexdigest()==PIN,"Pilot SHA256")
    counts=Counter()
    report=[]
    with ZipFile(path) as z:
        check(z.testzip() is None and sum(p.endswith(".npz") for p in z.namelist())==96,"Checkpoints")
        run=json.loads(z.read("run.json"))
        check(run["rounds"]==3 and run["commit"]=="68c2e00c77dadef4e2d3b340f986bbae2fd14bee","Pilot version")
        for d,total,kd,n,k in [("5g-nidd",765981,42555,42554,9),("ton-iot",132931,7385,7385,10)]:
            for seed in (42,211):
                for mode in ("HM","HSM"):
                    reference=None
                    for method in METHODS:
                        key=f"{d}-{seed}-{mode}-{method}"
                        mark=json.loads(z.read(key+"/manifest.json"))
                        widths=mark["widths"]
                        ws=sorted(set(widths))
                        check(len(ws)==3 and all(widths.count(w)==10 for w in ws),"Widths")
                        samples_by_id=None
                        for r in range(4):
                            with np.load(io.BytesIO(z.read(f"{key}/round-{r:03}.npz")),allow_pickle=False) as ck:
                                rec=json.loads(str(ck["record"]))
                                hashes={s:model_hash(ck,w) for s,w in zip(ORDER,ws)}
                            check(rec["round"]==r and math.isfinite(rec["macro_f1"]),key)
                            if not r:
                                context=(hashes,mark["allocation"],widths,mark["classes"],mark["settings"])
                                if reference is None:
                                    reference=context
                                check(reference==context,"Unmatched initialisation")
                                continue
                            clients=rec["clients"]
                            check([v["id"] for v in clients]==list(range(30)) and [v["width"] for v in clients]==widths,key)
                            sizes=[v["samples"] for v in clients]
                            if samples_by_id is None:
                                samples_by_id=sizes
                            check(sizes==samples_by_id and sum(sizes)==total and max(sizes)-min(sizes)<=1,"Population")
                            samples={s:sum(v["samples"] for v in clients if v["width"]==w) for s,w in zip(ORDER,ws)}
                            server=rec["server"]
                            check(samples==server["samples"],"Tier denominator")
                            if method=="ClusterFedAvg":
                                check(set(server)=={"samples"},"Unexpected server evidence")
                            elif method=="FedDF":
                                order=np.random.default_rng([seed,r,603]).permutation(kd)
                                check(server["teachers"]==30 and server["teacher_weight"]==1/30
                                      and server["steps"]==(kd+255)//256 and server["config"]==
                                      dict(initialisation="paper",temperature=1.,learning_rate=.001,cosine=True)
                                      and server["order_hash"]==hashlib.sha256(order.astype("<i8").tobytes()).hexdigest(),"FedDF")
                            else:
                                teacher,actions=decisions(server["decision"],samples,k,n,kd,seed,r,hashes)
                                counts.update(actions)
                                print(key,r,teacher,*actions)
                            report.append(dict(experiment=key,round=r,hashes=hashes,server=server))
    check(len(report)==72 and counts["teacher"]==24 and counts["accept"]+counts["restore"]==48,"Totals")
    return dict(pilot=PIN,actions=dict(counts),rounds=report)


if __name__=="__main__":
    result=audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as f:
        json.dump(result,f,allow_nan=False)
    print("PASS 72 server rounds",result["actions"])
