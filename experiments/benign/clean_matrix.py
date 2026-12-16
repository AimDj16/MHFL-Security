"""One resumable clean HS, HM and HSM queue, paired to PC02 HOMO."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import os
import platform
import subprocess
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import fedagghub
from fedagghub.averaging import FedAvg
from fedagghub.backends.numpy import NumPyBackend
from fedagghub.core import (ArchitectureRelation, Assignment, Contribution,
                            ModelSpec, ModelState, RoundPlan, run_round)
from fedagghub.fedrolex import FedRolex
from fedagghub.heterofl import Layer
from torch_device import configure_device, arrays
from homo_clean import Model, partition, check, encode, save, load, measure
from gpu_clients import clients, differences
from gpu_meter import monitor
from convergence import analyse, read, write
from pilot import allocate

HOMO = "57b06a262875d5c4a811a8a546f49f087ddf566cd04a7387211568b87f6ac6f4"
LAYERS = (Layer("0.weight",("0.bias",)),Layer("2.weight",("2.bias",)))
BACKEND = NumPyBackend()
CONDITIONS = ("HS","HM","HSM")


def skewed(y,groups,seed,k):
    # Observation-level specialisation of pilot._greedy for either label count.
    rng = np.random.default_rng(seed)
    target = rng.dirichlet(np.full(30,.5),size=k).T
    for _ in range(100):
        target *= np.bincount(y)/target.sum(0)
        target *= (len(y)/30)/target.sum(1,keepdims=True)
    cap = np.full(30,len(y)//30)
    cap[rng.permutation(30)[:len(y)%30]] += 1
    owner = np.full(len(y),-1)
    for c in rng.permutation(k):
        rows = rng.permutation(np.flatnonzero(y==c))
        for i in np.argsort(-target[:,c]):
            n = min(len(rows),cap[i],max(0,round(target[i,c])))
            owner[rows[:n]] = i
            rows = rows[n:]
            cap[i] -= n
    owner[owner<0] = rng.permutation(np.repeat(np.arange(30),cap))
    if k==10:
        original,_ = allocate(y,groups,seed,True,"observation")
        check(np.array_equal(owner,original),"Skew differs from ToN pilot")
    counts = np.bincount(owner*k+y,minlength=30*k).reshape(30,k)
    size = counts.sum(1)
    check(np.ptp(size)<=1 and np.array_equal(counts.sum(0),np.bincount(y)),"Allocation")
    p,q = counts/size[:,None],counts.sum(0)/len(y)
    tv = .5*abs(p-q).sum(1)
    _,inv = np.unique(np.asarray(groups).reshape(-1),return_inverse=True)
    shared = np.bincount(np.unique(inv*30+owner)//30)>1
    def kl(a,b):
        return (a*np.log2(np.where(a>0,a/b,1))).sum(1)
    m = (p+q)/2
    return [np.flatnonzero(owner==i) for i in range(30)],dict(
        counts=counts,sizes=size,missing_classes=(counts==0).sum(1),tv=tv,
        mean_tv=float(tv.mean()),entropy_bits=-kl(p,1),js_divergence_bits=(kl(p,m)+kl(q,m))/2,
        shared_feature_groups=int(shared.sum()),rows_in_shared_groups=int(shared[inv].sum()),
        allocation=hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest())


def round_plan(state,r,widths):
    rolling = min(widths)<32
    spec = ModelSpec("P","mlp",r-1,tuple(BACKEND.describe(state)))
    parent = ModelState(spec,state)
    relation = ArchitectureRelation.STRUCTURALLY_RELATED if rolling else ArchitectureRelation.IDENTICAL
    plan = RoundPlan(str(r-1),r-1,relation,tuple(Assignment(str(i),spec) for i in range(30)))
    groups = {}
    for i,w in enumerate(widths):
        groups.setdefault(w,[]).append(i)
    if rolling:
        strategy = FedRolex.prepare(plan,LAYERS,{str(i):w/32 for i,w in enumerate(widths)},convention="paper")
        bases = {w:strategy.extract(parent,str(members[0]),backend=BACKEND) for w,members in groups.items()}
        for i,w in enumerate(widths):
            item = strategy.extract(parent,str(i),backend=BACKEND)
            check(all(np.array_equal(item[key],v) for key,v in bases[w].items()),"Different maps within width")
    else:
        check(len(groups)==1 and widths[0]==len(state["0.bias"]),"Homogeneous width mismatch")
        bases = {widths[0]:state}

    def aggregate(rows,ids):
        check([a[0] for a in rows]==list(range(30)),"Client order")
        updates = [Contribution(str(r-1),r-1,plan.assignments[i],len(ids[i]),local)
                   for i,_,_,local,_ in rows]
        if rolling:
            result = strategy.aggregate(parent,updates,backend=BACKEND).result
        else:
            result = run_round(plan,{"P":parent},updates,backend=BACKEND,strategy=FedAvg(BACKEND))
        check(result.total_samples==sum(map(len,ids)),"Denominator")
        return result.models[0].state
    return groups,bases,aggregate


def fit(model,ids,y,seed,r,plan,exceptions=(),serial=False):
    groups,bases,_ = plan
    rows = []
    for w,members in groups.items():
        replay = [j for j,i in enumerate(members) if i in exceptions]
        batch = 1 if serial or len(replay)==len(members) else len(members)
        for j,before,after,local,t in clients(model,bases[w],[ids[i] for i in members],
                y,seed,r,batch,measure,replay,client_ids=members):
            rows.append((members[j],before,after,local,t))
    return sorted(rows,key=lambda x:x[0])


def qualify(model,state,ids,y,seed,widths):
    refs,failed,log = [],set(),[]
    for r in range(1,4):
        plan = round_plan(state,r,widths)
        ref = fit(model,ids,y,seed,r,plan,serial=True)
        raw = fit(model,ids,y,seed,r,plan)
        errors,diff = differences(ref,raw)
        failed.update(errors)
        log.append(dict(round=r,raw=errors,max_abs=diff))
        refs.append((plan,ref))
        state = plan[2](ref,ids)
    for r,(plan,ref) in enumerate(refs,1):
        result = fit(model,ids,y,seed,r,plan,failed)
        errors,diff = differences(ref,result)
        check(not errors,"Sequential replay failed")
        log[r-1]["corrected_max_abs"] = diff
    return dict(replay=sorted(failed),audit=log)


def train(folder,model,state,ids,y,seed,widths,exceptions,context,rounds,*,planner=round_plan):
    cuda = model.device.type=="cuda"
    def clock():
        if cuda:
            torch.cuda.synchronize()
        return perf_counter()
    labels = torch.tensor(model.labels,device=model.device)
    history = []
    files = sorted(folder.glob("round-*.npz"))
    check([x.name for x in files]==[f"round-{i:03}.npz" for i in range(len(files))]
          and len(files)<=rounds+1,"Checkpoint gap")
    for r in range(rounds+1):
        path = folder/f"round-{r:03}.npz"
        if path.exists():
            with np.load(path,allow_pickle=False) as z:
                row = json.loads(str(z["record"]))
                check(row["round"]==r and row["context"]==context,"Checkpoint mismatch")
                state = {k:z[k] for k in state}
                torch.set_rng_state(torch.from_numpy(z["cpu"]))
                if cuda:
                    torch.cuda.set_rng_state(torch.from_numpy(z["gpu"]))
                history.append(row)
            continue
        if cuda:
            torch.cuda.reset_peak_memory_stats()
        start = clock()
        records,payload,agg = [],0,0.
        if r:
            plan = planner(state,r,widths)
            rows = fit(model,ids,y,seed,r,plan,exceptions)
            for i,before,after,local,t in rows:
                w = widths[i]
                base = plan[1][w]
                parts = {k:local[k]-v for k,v in base.items()}
                delta = np.concatenate([v.ravel() for v in parts.values()]).astype(float)
                norm = np.linalg.norm(delta)
                relative = norm/(np.linalg.norm(np.concatenate([v.ravel() for v in base.values()]))+1e-12)
                payload += sum(v.nbytes for v in local.values())
                batch = getattr(model,"batch_size",128)
                steps = getattr(model,"epochs",1)*((len(ids[i])+batch-1)//batch)
                records.append(dict(client=i,width=w,n=len(ids[i]),steps=steps,
                    before=before,after=after,l1=abs(delta).sum(),l2=norm,rms=norm/np.sqrt(delta.size),
                    relative=relative,field_l2={k:float(np.linalg.norm(v)) for k,v in parts.items()},
                    sequential_replay=i in exceptions,group_id=w,fit_s=t if i in exceptions else None,
                    group_fit_s=None if i in exceptions else t))
            tick = clock()
            state = plan[2](rows,ids)
            agg = clock()-tick
        tick = clock()
        metrics = measure(model.restore(state),model.dev,labels,model.k)
        end = clock()
        row = dict(round=r,context=context,clients=records,**metrics,aggregation_s=agg,
                   evaluation_s=end-tick,round_s=end-start,upload_bytes=payload,download_bytes=payload,
                   peak_gpu_bytes=torch.cuda.max_memory_allocated() if cuda else None)
        tmp = path.with_suffix(".part")
        with tmp.open("wb") as f:
            np.savez(f,**state,record=encode(row),cpu=torch.get_rng_state().numpy(),
                     gpu=torch.cuda.get_rng_state().numpy() if cuda else np.empty(0))
        os.replace(tmp,path)
        history.append(row)
        if r%16==0 or r==rounds:
            print(folder.name,r,"accuracy",row["accuracy"],"macro-F1",row["macro_f1"],flush=True)
    save(folder/"history.json",history)
    return history


def summary(name,history):
    last = history[-32:]
    return dict(experiment=name,accuracy=history[-1]["accuracy"],macro_f1=history[-1]["macro_f1"],
                mean32_accuracy=float(np.mean([r["accuracy"] for r in last])),
                mean32_macro_f1=float(np.mean([r["macro_f1"] for r in last])),
                sd32_macro_f1=float(np.std([r["macro_f1"] for r in last])),
                mean32_weighted_f1=float(np.mean([r["weighted_f1"] for r in last])),
                mean32_loss=float(np.mean([r["loss"] for r in last])))


def run_one(out,name,data,allocation,seed,condition,env,baseline,rounds):
    x,y,dev,labels,groups,names,pin = data
    ids,audit = allocation
    strata = np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))
    widths = [32]*30 if condition=="HS" else [int(8*2**i) for i in strata]
    folder = out/name
    folder.mkdir(exist_ok=True)
    model = Model(x,dev,labels,seed,env["device"])
    model.k = len(names)
    state = arrays(model.net(32))
    initial = hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest()
    if baseline:
        check(initial==baseline["initial"] and names==baseline["classes"] and pin==baseline["manifest"],
              "HOMO model or schema mismatch")
        if condition=="HM":
            check(audit["allocation"]==baseline["allocation"],"HOMO IID mismatch")
    mark = dict(**env,classes=names,manifest=pin,initial=initial,allocation=audit["allocation"],
                condition=condition,seed=seed,widths=widths,rounds=rounds,train=len(y),development=len(labels),
                method="FedAvg" if condition=="HS" else "FedRolex-paper",
                alpha=None if condition=="HM" else .5,policy="observation",batch=128,lr=.05,epochs=1)
    config = folder/"manifest.json"
    if config.exists():
        check(read(config)==mark,"Resume environment or configuration changed")
    else:
        save(config,mark)
    save(folder/"allocation.json",dict(audit,strata=strata.tolist(),
        stratum_counts=[np.asarray(audit["counts"])[strata==i].sum(0) for i in range(3)]))
    print(name,"mean TV",audit["mean_tv"],flush=True)
    report = folder/"qualification.json"
    if not report.exists():
        check(not list(folder.glob("round-*.npz")),"Missing qualification")
        with monitor(out,name+"-qualification",save) if env["device"]=="cuda" else nullcontext():
            save(report,qualify(model,state,ids,y,seed,widths))
    exceptions = read(report)["replay"]
    print(name,"sequential replay",exceptions,flush=True)
    context = hashlib.sha256(encode([mark,exceptions]).encode()).hexdigest()
    track = env["device"]=="cuda" and not (folder/f"round-{rounds:03}.npz").exists()
    with monitor(out,name+"-training",save) if track else nullcontext():
        history = train(folder,model,state,ids,y,seed,widths,exceptions,context,rounds)
    return summary(name,history)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--root",type=Path)
    p.add_argument("--homo",type=Path)
    p.add_argument("--resume",action="store_true")
    p.add_argument("--smoke",action="store_true")
    p.add_argument("--device",choices=("cpu","cuda"),default="cuda")
    args = p.parse_args()
    configure_device(args.device)
    if args.device=="cuda":
        check(torch.cuda.device_count()==1 and os.environ.get("CUDA_VISIBLE_DEVICES","0")=="0","Use GPU 0")
    out = args.output.resolve()
    archive = Path(str(out)+".zip")
    check(not archive.exists(),"Completed archive exists")
    rounds = 2 if args.smoke else 192
    env = dict(device=args.device,torch=str(torch.__version__),numpy=np.__version__,
               python=platform.python_version(),fedagghub=fedagghub.__version__,host=platform.node(),
               gpu=torch.cuda.get_device_name() if args.device=="cuda" else None,smoke=args.smoke)
    base,report,names = {},[],[]
    if not args.smoke:
        check(args.root and args.homo and args.device=="cuda","Real study requires CUDA, --root and --homo")
        check(env["fedagghub"]=="0.1.0.dev8","Expected dev8")
        with args.homo.open("rb") as f:
            check(hashlib.file_digest(f,"sha256").hexdigest()==HOMO,"Wrong HOMO-192 archive")
        env.update(homo_sha256=HOMO,git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
        with ZipFile(args.homo) as z:
            for dataset in ("ton-iot","5g-nidd"):
                for seed in (42,211):
                    key = f"{dataset}-{seed}"
                    base[key] = json.loads(z.read(key+"/manifest.json"))
                    history = json.loads(z.read(key+"/history.json"))
                    check([x["round"] for x in history]==list(range(193)),"Incomplete reference")
                    report.append(summary(key+"-HOMO",history))
    if args.resume:
        check(read(out/"run.json")==env,"Wrong output or changed environment")
    else:
        out.mkdir(parents=True,exist_ok=False)
        save(out/"run.json",env)
    for dataset in ("ton-iot","5g-nidd"):
        data = load(dataset,args.root,args.smoke)
        for seed in (42,211):
            key = f"{dataset}-{seed}"
            iid = partition(data[1],data[4],seed,len(data[5]))
            skew = skewed(data[1],data[4],seed,len(data[5]))
            for condition in CONDITIONS:
                name = key+"-"+condition
                names.append(name)
                print("Starting",len(names),"of 12",name,flush=True)
                report.append(run_one(out,name,data,iid if condition=="HM" else skew,seed,
                                      condition,env,base.get(key),rounds))
                write(out/"comparison.csv",report)
        del data
    if not args.smoke:
        analyse(out,names,"training")
    checks = {p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
              for p in out.rglob("*") if p.is_file() and p.suffix in (".npz",".json",".csv")}
    temp = Path(str(archive)+".partial")
    with ZipFile(temp,"w",ZIP_DEFLATED) as z:
        for key in checks:
            z.write(out/key,key)
        z.writestr("SHA256.json",encode(checks))
    with ZipFile(temp) as z:
        check(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in checks.items()),"Archive mismatch")
    os.replace(temp,archive)
    print("PASS 12 trajectories",archive)


if __name__=="__main__":
    main()
