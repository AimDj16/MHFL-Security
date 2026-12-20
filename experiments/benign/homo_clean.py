"""Clean full-participation development study. No reserved test split or defence."""
import argparse
from contextlib import nullcontext
from gpu_clients import benchmark, clients
from gpu_meter import monitor
import hashlib
import json
import os
import platform
import subprocess
import importlib.metadata
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
from torch import nn
import fedagghub
from fedagghub.averaging import FedAvg
from fedagghub.backends.numpy import NumPyBackend
from fedagghub.core import (ArchitectureRelation, Assignment, Contribution,
                            ModelSpec, ModelState, RoundPlan, run_round)
from torch_device import LocalMLP, arrays, cross_entropy, configure_device
from pilot import allocate, PIN

FIVE = "45ea59c0420b8801cf3227fc715b0b1a1617f66da657414cb90365bf31b80045"
OLD = {42:"c2aaf413092c699bfa6a5f00b6bc2faa4b860341e9fd0bb70f9c9195353773db",
       211:"66da299b461f4c75f24039eb8d5d21ff7c325439a58859af6089226f4cbe72cd"}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(obj):
    return json.dumps(obj, allow_nan=False, sort_keys=True, default=lambda v: v.tolist())


def save(path, obj):
    temp = path.with_suffix(".part")
    temp.write_text(encode(obj), encoding="utf8")
    os.replace(temp, path)


def load(name, root, smoke):
    ton = name == "ton-iot"
    n, d, width, k = (147701,21110,909,10) if ton else (851090,121609,89,9)
    if smoke:
        rng = np.random.default_rng(211)
        def fixture(size):
            return rng.normal(size=(size,width)).astype("f4"), np.arange(size)%k
        return *fixture(120*k), *fixture(10*k), np.arange(120*k), list(range(k)), "synthetic"
    if ton:
        from datahub.adapters.tabular import ton_iot_n5 as adapter
        loader, pin = adapter.load_ton_iot_n5, PIN
    else:
        from datahub.adapters.tabular import five_g_nidd_n5 as adapter
        loader, pin = adapter.load_5g_nidd_n5, FIVE
    check(adapter.MANIFEST_SHA256 == pin, "DataHub version mismatch")
    pop = loader(root, category="processed")
    train, dev = [pop.get_partition(s).batch for s in ("train","development")]
    for b, size in ((train,n),(dev,d)):
        check(b.observations.shape == (size,width) and np.isfinite(b.observations).all()
              and np.array_equal(np.unique(b.labels),np.arange(k)), "Wrong population")
    return (train.observations, train.labels.reshape(-1).astype("int64"), dev.observations,
            dev.labels.reshape(-1).astype("int64"), train.group_ids, list(pop.schema.class_names), pin)


def partition(y, groups, seed, k):
    if k == 10:
        clients, audit = allocate(y, groups, seed, False, "observation")
    else:
        # Same rotating class-wise allocation as pilot._stratified, with nine classes.
        rng = np.random.default_rng(seed)
        order = rng.permutation(30)
        clients = np.full(len(y),-1,dtype=int)
        start = 0
        for c in rng.permutation(k):
            ids = rng.permutation(np.flatnonzero(y==c))
            clients[ids] = order[(start+np.arange(len(ids)))%30]
            start += len(ids)
        check(start == len(y) and clients.min() >= 0, "Unassigned rows")
        _, inv = np.unique(np.asarray(groups).reshape(-1),return_inverse=True)
        shared = np.bincount(np.unique(inv*30+clients)//30)>1
        audit = dict(shared_feature_groups=int(shared.sum()),rows_in_shared_groups=int(shared[inv].sum()))
    counts = np.bincount(clients*k+y,minlength=30*k).reshape(30,k)
    sizes = counts.sum(1)
    p = counts/sizes[:,None]
    q = counts.sum(0)/len(y)
    m = (p+q)/2
    tv = abs(p-q).sum(1)/2
    check(np.ptp(sizes)<=1 and np.ptp(counts,axis=0).max()<=1 and tv.max()<=.005, "IID failure")
    def kl(a,b):
        return (a*np.log2(np.where(a>0,a/b,1))).sum(1)
    audit.update(counts=counts, sizes=sizes, missing_classes=(counts==0).sum(1),
                 tv=tv, mean_tv=float(tv.mean()), js_divergence_bits=(kl(p,m)+kl(q,m))/2,
                 entropy_bits=-kl(p,1), allocation=hashlib.sha256(clients.astype("<i4").tobytes()).hexdigest())
    return [np.flatnonzero(clients==i) for i in range(30)], audit


class Model(LocalMLP):
    def net(self, width):
        return nn.Sequential(nn.Linear(self.x.shape[1],width),nn.ReLU(),nn.Linear(width,self.k))


def scores(cm):
    n = int(cm.sum())
    t, p = cm.sum(1), cm.sum(0)
    tp = cm.diagonal()
    fp, fn = p-tp, t-tp
    tn = n-tp-fp-fn
    f = 2*tp/np.maximum(t+p,1)
    pr, rec = tp/np.maximum(p,1), tp/np.maximum(t,1)
    den = np.sqrt(float(n*n-p@p)*float(n*n-t@t))
    return dict(accuracy=float(tp.sum()/n),macro_f1=float(f.mean()),weighted_f1=float(f@t/n),
                macro_precision=float(pr.mean()),macro_recall=float(rec.mean()),
                mcc=float((tp.sum()*n-t@p)/den) if den else None, confusion=cm,
                per_class=dict(support=t,tp=tp,fp=fp,tn=tn,fn=fn,precision=pr,recall=rec,
                               f1=f,fpr=fp/np.maximum(n-t,1),fnr=fn/np.maximum(t,1)))


@torch.no_grad()
def measure(net,x,y,k=None):
    logits = net(x)
    loss = cross_entropy(logits,y).item()
    check(np.isfinite(loss),"Nonfinite loss")
    pred = logits.argmax(1)
    if k is None:
        return dict(loss=loss,accuracy=(pred==y).float().mean().item())
    cm = np.bincount(k*y.cpu().numpy()+pred.cpu().numpy(),minlength=k*k).reshape(k,k)
    return dict(loss=loss,**scores(cm))


def study(folder, data, seed, args, env):
    x,y,dev,labels,groups,names,pin = data
    k = len(names)
    ids, audit = partition(y,groups,seed,k)
    if k==10 and not args.smoke:
        check(audit["allocation"]==OLD[seed],"Historical allocation mismatch")
    folder.mkdir(exist_ok=args.resume)
    model = Model(x,dev,labels,seed,args.device)
    model.k = k
    state = arrays(model.net(32))
    targets = torch.tensor(labels,device=model.device)
    backend = NumPyBackend()
    rounds = 2 if args.smoke else 96
    mark = dict(**env,seed=seed,classes=names,manifest=pin,allocation=audit["allocation"],
                initial=hashlib.sha256(b"".join(a.tobytes() for a in state.values())).hexdigest(),
                rounds=rounds,train=len(y),development=len(labels),parameters=sum(a.size for a in state.values()),
                protocol="HOMO FedAvg observation IID 30/30 width32 SGD lr=.05 epoch1 batch128")
    fallback = []
    group = 1
    if getattr(args,"optimise",False):
        report = folder/"benchmark.json"
        if args.resume:
            choice = json.loads(report.read_text())
        else:
            def aggregate(base,r,reference):
                spec = ModelSpec("P","mlp",r-1,tuple(backend.describe(base)))
                plan = RoundPlan(str(r-1),r-1,ArchitectureRelation.IDENTICAL,
                                 tuple(Assignment(str(i),spec) for i in range(len(ids))))
                updates = [Contribution(str(r-1),r-1,plan.assignments[i],len(ids[i]),local)
                           for i,_,_,local,_ in reference]
                result = run_round(plan,{"P":ModelState(spec,base)},updates,
                                   backend=backend,strategy=FedAvg(backend))
                check(result.total_samples==len(y),"Qualification denominator")
                return result.models[0].state
            choice = benchmark(model,state,ids,y,seed,measure,aggregate)
            save(report,choice)
        fallback = choice["sequential_clients"]
        group = choice["group"]
        check(group in (1,5,10,15,30),"Invalid group")
        mark.update(client_group=group,sequential_clients=fallback,fit_timing="shared batch seconds" if group>1 else "client seconds",
                    engine=hashlib.sha256(Path(__file__).with_name("gpu_clients.py").read_bytes()).hexdigest())
    cut = 2 if args.smoke else 96
    if getattr(args,"extend",None):
        original = dict(mark,**args.prior)
        check((folder/"manifest.json").read_text(encoding="utf8")==encode(original),
              "Original data, allocation, initialisation or training settings changed")
        rounds = 2*cut
        mark.update(rounds=rounds,source_sha256=args.source_hash,continued_after=cut)
        manifest = folder/"extension.json"
    else:
        manifest = folder/"manifest.json"
    if manifest.exists():
        check(manifest.read_text(encoding="utf8")==encode(mark),"Resume context changed")
    else:
        check(not list(folder.glob("*.npz")) or (getattr(args,"extend",None) and not (folder/f"round-{cut+1:03}.npz").exists()),"Missing manifest")
        save(manifest,mark)
    if not getattr(args,"extend",None):
        save(folder/"allocation.json",audit)
    print(folder.name,"mean TV",audit["mean_tv"],"shared groups",audit["shared_feature_groups"],flush=True)
    if args.qualify:
        return
    history = []
    payload = sum(a.nbytes for a in state.values())
    cuda = model.device.type=="cuda"
    def clock():
        if cuda:
            torch.cuda.synchronize()
        return perf_counter()
    present = sorted(int(p.stem.split("-")[1]) for p in folder.glob("round-*.npz"))
    check(present==list(range(len(present))) and len(present)<=rounds+1,"Checkpoint gap")
    if getattr(args,"extend",None):
        check(len(present)>cut,"Missing source checkpoints")
    for r in range(rounds+1):
        file = folder/f"round-{r:03}.npz"
        if file.exists():
            check(args.resume,"Existing checkpoint")
            with np.load(file,allow_pickle=False) as z:
                state = {key:z[key] for key in state}
                rec = json.loads(str(z["record"]))
                context = original if getattr(args,"extend",None) and r<=cut else mark
                check(rec["round"]==r and rec["context"]==hashlib.sha256(encode(context).encode()).hexdigest(),
                      "Checkpoint mismatch")
                torch.set_rng_state(torch.from_numpy(z["cpu"]))
                if cuda:
                    torch.cuda.set_rng_state(torch.from_numpy(z["gpu"]))
            history.append(rec)
            continue
        if cuda:
            torch.cuda.reset_peak_memory_stats()
        start = clock()
        records = []
        agg = 0.
        if r:
            spec = ModelSpec("P","mlp",r-1,tuple(backend.describe(state)))
            plan = RoundPlan(str(r-1),r-1,ArchitectureRelation.IDENTICAL,
                             tuple(Assignment(str(i),spec) for i in range(30)))
            updates = []
            base_norm = np.linalg.norm(np.concatenate([a.ravel() for a in state.values()]))
            for i,before,after,local,fit in clients(model,state,ids,y,seed,r,group,measure,fallback):
                a = plan.assignments[i]
                rows = ids[i]
                parts = {key:local[key]-state[key] for key in state}
                delta = np.concatenate([v.ravel() for v in parts.values()]).astype(float)
                norm = np.linalg.norm(delta)
                records.append(dict(client=i,width=32,n=len(rows),steps=(len(rows)+127)//128,
                                    before=before,after=after,fit_s=fit if group==1 or i in fallback else None,
                                    sequential_replay=i in fallback,
                                    group_fit_s=None if i in fallback else fit,group_id=i//group,l1=abs(delta).sum(),l2=norm,
                                    rms=norm/np.sqrt(delta.size),relative=norm/(float(base_norm)+1e-12),
                                    field_l2={key:float(np.linalg.norm(v)) for key,v in parts.items()}))
                updates.append(Contribution(str(r-1),r-1,a,len(rows),local))
            tick = clock()
            result = run_round(plan,{"P":ModelState(spec,state)},updates,backend=backend,strategy=FedAvg(backend))
            agg = clock()-tick
            check(result.total_samples==len(y),"Wrong denominator")
            state = result.models[0].state
        tick = clock()
        metrics = measure(model.restore(state),model.dev,targets,k)
        end = clock()
        rec = dict(round=r,**metrics,clients=records,aggregation_s=agg,evaluation_s=end-tick,
                   round_s=end-start,upload_bytes=len(records)*payload,download_bytes=len(records)*payload,
                   peak_gpu_bytes=torch.cuda.max_memory_allocated() if cuda else None,
                   context=hashlib.sha256(encode(mark).encode()).hexdigest())
        tmp = file.with_suffix(".part")
        with tmp.open("wb") as f:
            np.savez(f,**state,record=encode(rec),cpu=torch.get_rng_state().numpy(),
                     gpu=torch.cuda.get_rng_state().numpy() if cuda else np.empty(0))
        os.replace(tmp,file)
        history.append(rec)
        if r in (0,2,20,32,50,64,96,128,160,192) or r%10==0:
            print(folder.name,r,metrics["accuracy"],metrics["macro_f1"],flush=True)
    save(folder/"history.json",history)
    summary = {}
    for field in ("accuracy","macro_f1","loss"):
        v = np.array([row[field] for row in history])
        summary[field] = dict(final=v[-1],aulc=((v[1:]+v[:-1])/2).mean(),
                              milestones={str(i):v[i] for i in [0,2,20,32,50,64,96,128,160,192] if i<=rounds})
        if not args.smoke:
            summary[field].update(last10=v[-10:].mean(),sd10=v[-10:].std(),
                                  change10=v[-10:].mean()-v[-20:-10].mean(),historical32=v[29:33].mean())
    save(folder/"summary.json",summary)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--root",type=Path)
    p.add_argument("--device",choices=["cpu","cuda"],default="cuda")
    p.add_argument("--resume",action="store_true")
    p.add_argument("--qualify",action="store_true")
    p.add_argument("--smoke",action="store_true")
    p.add_argument("--optimise",action="store_true",help="Benchmark independent CUDA client groups and log GPU 0")
    p.add_argument("--extend",type=Path,help="Original PC02 96-round ZIP")
    args = p.parse_args()
    restarting = args.resume
    if args.extend:
        check(args.optimise and not args.smoke and not args.qualify,"Use --optimise with real data")
        check(not args.resume or (args.output/"extension_run.json").exists(),"Use a dedicated extension folder")
    if args.optimise:
        check(args.device=="cuda","Use CUDA")
        check(os.environ.get("CUDA_VISIBLE_DEVICES","0")=="0" and torch.cuda.device_count()==1,
              "Telemetry requires a single GPU at index 0")
    check(args.smoke or args.root,"Supply DataHub root")
    configure_device(args.device)
    out = args.output.resolve()
    archive = Path(str(out)+".zip")
    check(not archive.exists(),"Archive exists")
    out.mkdir(parents=True,exist_ok=args.resume)
    env = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
               fedagghub=fedagghub.__version__,device=args.device,host=platform.node(),
               gpu=torch.cuda.get_device_name() if args.device=="cuda" else None,
               runner=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    if not args.smoke:
        check(env["fedagghub"]=="0.1.0.dev8","Expected dev8")
        env["git"]=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
        if args.resume:
            check((out/"qualified.json").exists(),"Resume only a qualified study")
    if not args.smoke:
        for package in ("fedagghub","ai-security-datahub"):
            dist = importlib.metadata.distribution(package)
            env[package+"_version"] = dist.version
            env[package+"_origin"] = json.loads(dist.read_text("direct_url.json") or "{}").get("vcs_info",{})
    if args.extend:
        import convergence
        args.prior = convergence.prepare(args.extend,out,env,restarting)
        args.source_hash = convergence.PIN
        args.resume = True
        save(out/"qualified.json",args.prior)
        save(out/"extension_run.json",dict(**env,source=args.source_hash))
    if not args.smoke and not args.resume:
        args.qualify=True
    for name in ("ton-iot","5g-nidd"):
        data = load(name,args.root,args.smoke)
        for seed in (42,211):
            folder = out/f"{name}-{seed}"
            phase = "qualification" if args.qualify else ("smoke" if args.smoke else "training")
            if args.extend:
                phase = "extension"
            with monitor(folder.parent,folder.name+"-"+phase,save) if args.optimise else nullcontext():
                study(folder,data,seed,args,env)
        del data
    if args.qualify:
        save(out/"qualified.json",env)
        print("QUALIFIED. Review allocation.json before --resume.",out)
        return
    if args.extend:
        convergence.analyse(out)
    checksums = {str(f.relative_to(out).as_posix()):hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in out.rglob("*") if f.is_file() and f.suffix in (".json",".npz",".csv")}
    temp = archive.with_suffix(".partial")
    with ZipFile(temp,"w",ZIP_DEFLATED) as z:
        for name in checksums:
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(checksums))
    with ZipFile(temp) as z:
        check(all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in checksums.items()),"Archive mismatch")
    os.replace(temp,archive)
    print("PASS",archive)


if __name__=="__main__":
    main()
