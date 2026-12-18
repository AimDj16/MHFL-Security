"""E6.0D.3B clean tabular queue, separate pilot and full outputs."""
import argparse
from contextlib import ExitStack,nullcontext
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
import io
import json
import os
import platform
import subprocess
import uuid
import numpy as np
import torch
import client_matrix as a
from client_matrix import h,m,opt,check,save
from tier_server import METHODS,ORDER,ABLATION,aggregate,evaluate,groups_for,server

HUB="2a8bec72d33fe835b2f3c56e4e175a8232dd6927"


def server_inputs(zips,d,method):
    if method=="ClusterFedAvg":
        return None,None,None
    def load(z,key):
        return np.load(io.BytesIO(z.read(f"{d}/{key}.npy")),allow_pickle=False)
    clients,kd,val=[load(zips[0],role) for role in ("clients","kd","validation")]
    n,count=h.SPEC[d][:2]
    h.select((clients,kd,val),n,count)
    x=load(zips[2],"train_features")
    inputs=torch.from_numpy(x[kd])
    if method=="FedDF":
        return inputs,None,None
    labels=load(zips[2],"train_labels").reshape(-1)
    return inputs,torch.from_numpy(x[val]),torch.tensor(labels[val],dtype=torch.long)


def one(out,data,d,seed,mode,method,env,inputs,expected,initial,*,stop_round=None):
    name=f"{d}-{seed}-{mode}-{method}"
    folder=out/name
    folder.mkdir(exist_ok=True)
    model,full,ids,widths,mark,audit=m.setup(data,d,seed,mode,env,None)
    check(mark["allocation"]==expected and mark["initial"]==initial,"Reference mismatch")
    mark.pop("reference")
    mark.pop("reference_f1")
    mark.update(method=method,source_order=list(ORDER))
    groups=groups_for(widths)
    states={w:s for w,s in m.planner("HeteroFL")(full,1,widths)[1].items()}
    kd,val,labels=inputs
    backend=server(method,model.device,kd,val,labels)
    cuda=model.device.type=="cuda"
    if method=="FedDF":
        kd=kd.to(model.device)
    path=folder/"manifest.json"
    if path.exists():
        check(opt.read(path)==mark,"Changed context")
    else:
        save(path,mark)
    save(folder/"allocation.json",audit)
    def prepare(bases,r,_):
        def commit(rows,indices):
            return aggregate(model,bases,groups,rows,indices,data[5],method,backend,seed,r,kd)[0]
        return groups,bases,commit
    q=folder/"qualification.json"
    if not q.exists():
        check(not list(folder.glob("round-*.npz")),"Missing qualification")
        with m.monitor(out,name+"-qualification",save) if cuda else nullcontext():
            save(q,m.qualify(model,states,ids,data[1],seed,widths,prepare))
    replay=opt.read(q)["replay"]
    context=hashlib.sha256(m.encode([mark,replay]).encode()).hexdigest()
    history=[]
    files=sorted(folder.glob("round-*.npz"))
    rounds=env["rounds"] if stop_round is None else stop_round
    check(len(files)<=rounds+1 and all(p.name==f"round-{i:03}.npz" for i,p in enumerate(files)),"Checkpoint gap")
    with m.monitor(out,name+"-training",save) if cuda and len(files)<=rounds else nullcontext():
        for r in range(rounds+1):
            path=folder/f"round-{r:03}.npz"
            if path.exists():
                with np.load(path,allow_pickle=False) as z:
                    record=json.loads(str(z["record"]))
                    check(record["round"]==r and record["context"]==context,"Checkpoint mismatch")
                    states={w:{key:z[f"{w}/{key}"] for key in s} for w,s in states.items()}
            else:
                evidence={}
                clients=[]
                if r:
                    rows=m.fit(model,ids,data[1],seed,r,(groups,states,None),replay)
                    for i,before,after,local,_ in rows:
                        base=states[widths[i]]
                        norm=sum(float(np.square(local[k].astype(float)-base[k]).sum()) for k in local)**.5
                        clients.append(dict(id=i,width=widths[i],samples=len(ids[i]),before=before,after=after,l2=norm))
                    states,evidence=aggregate(model,states,groups,rows,ids,data[5],method,backend,seed,r,kd)
                record=dict(round=r,context=context,server=evidence,clients=clients,**evaluate(model,states))
                tmp=path.with_suffix(".partial")
                with tmp.open("wb") as f:
                    np.savez(f,record=m.encode(record),**{f"{w}/{k}":v for w,s in states.items() for k,v in s.items()})
                os.replace(tmp,path)
            history.append(record)
            if r in (0,1,rounds) or r%16==0:
                print(name,r,"tier mean macro-F1",record["macro_f1"],flush=True)
    save(folder/"history.json",history)
    tail=history[1:][-32:]
    return dict(experiment=name,dataset=d,mode=mode,seed=seed,method=method,window=len(tail),
                **{key:np.mean([r[key] for r in tail]) for key in ("accuracy","macro_f1","loss","weighted_f1","worst_tier_f1")},
                **{key:np.mean([r["tiers"][key]["macro_f1"] for r in tail]) for key in ORDER},replayed=len(replay))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--resume",action="store_true")
    p.add_argument("--full",action="store_true")
    p.add_argument("--ablation",action="store_true")
    args=p.parse_args()
    out=args.out.resolve()
    root=out.parent
    dest=Path(str(out)+".zip")
    check(not dest.exists() and out.exists()==args.resume,"Output collision")
    opt.configure_device("cuda")
    methods=[ABLATION] if args.ablation else list(METHODS)
    rounds=192 if args.full else 3
    env=dict(device="cuda",rounds=rounds,host=platform.node(),python=platform.python_version(),
             numpy=np.__version__,torch=str(torch.__version__),fedagghub=opt.fedagghub.__version__,
             gpu=torch.cuda.get_device_name(0),inputs=h.PINS,homo_sha256=a.PIN,methods=methods,hub=HUB,
             commit=subprocess.check_output(["git","-C",str(Path(__file__).parent),"rev-parse","HEAD"],text=True).strip())
    check((env["python"],env["numpy"],env["torch"],env["fedagghub"])==
          ("3.14.6","2.3.5","2.14.1+cu130","0.1.0.dev9"),"PC02 environment mismatch")
    a.verify(root)
    if args.resume:
        check(opt.read(out/"run.json")==env,"Changed run")
    else:
        out.mkdir()
        save(out/"run.json",env)
    rows=[]
    with ExitStack() as stack:
        zips=[stack.enter_context(ZipFile(root/n)) for n in h.PINS if n.endswith(".zip")]
        baseline=stack.enter_context(ZipFile(root/a.HOMO))
        for d in h.SPEC:
            data=h.dataset(zips,d)
            for seed in m.SEEDS:
                ref=json.loads(baseline.read(f"{d}-{seed}-IID-{m.POLICY[d]}/manifest.json"))
                check(ref["classes"]==data[5] and ref["settings"]==list(opt.POLICIES[m.POLICY[d]])
                      and ref["inputs"]==h.PINS and ref["gpu"]==env["gpu"],"HOMO policy")
                owner=np.load(io.BytesIO(zips[1].read(f"{d}/{seed}-skew.npy")),allow_pickle=False)
                skew=a.validate_skew(data[1],len(data[5]),seed,owner)
                for mode,expected in (("HM",ref["allocation"]),("HSM",skew)):
                    for method in methods:
                        print("Starting",len(rows)+1,"of",8*len(methods),d,seed,mode,method,flush=True)
                        rows.append(one(out,data,d,seed,mode,method,env,server_inputs(zips,d,method),expected,ref["initial"]))
                        opt.write(out/"summary.csv",rows)
            del data
    energy=[]
    for path in sorted(out.glob("gpu-*.json")):
        log=opt.read(path)
        stats=log["summary"]
        energy.append(dict(phase=log["phase"],session=log["start_utc"],wall_s=log["wall_s"],
                           coverage_s=stats.get("power_coverage_s"),estimated_Wh=stats.get("estimated_Wh"),
                           mean_gpu=stats.get("util_percent",{}).get("mean"),
                           mean_W=stats.get("watts",{}).get("mean")))
    if energy:
        opt.write(out/"gpu.csv",energy)
    a.verify(root)
    tmp=out.with_suffix("."+uuid.uuid4().hex+".partial")
    with ZipFile(tmp,"x",ZIP_DEFLATED) as z:
        for file in sorted(out.rglob("*")):
            if file.is_file() and file.suffix!=".partial":
                z.write(file,file.relative_to(out).as_posix())
    with ZipFile(tmp) as z:
        check(z.testzip() is None and sum(p.endswith(".npz") for p in z.namelist())==
              8*len(methods)*(1+rounds),"Archive verification")
    tmp.rename(dest)
    sha=opt.digest(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        print(sha,dest.name,file=f)
    print("PASS",len(rows),"trajectories",rounds,"rounds",dest,sha)


if __name__=="__main__":
    main()

