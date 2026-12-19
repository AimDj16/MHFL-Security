"""PC01 E5.3 through E5.5, paired clean C7 matrix."""
import argparse
import hashlib
import io
import json
import math
import os
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import image_fl as f
from image_fl import check, digest, encode, read, save, write, monitor

from image_homo import (Clients as BaseClients, lr, checkpoint, report, compare_prefix,
                        SEEDS, KEEP, ROUNDS)

PIN = "f40817f8e852b47c4a5515b0447e467356d9a58032ef6e3d8d81586afc1969fd"
BASE = "7468cd30db8a4a16a7c3af9b40a76dbf48ce6f70"
GRID = {"O0": (256,1), "O1": (128,1), "O2": (64,1), "O3": (256,2)}



from fedagghub.heterofl import HeteroFL
from fedagghub.fedrolex import FedRolex
from fedagghub.core import ModelSpec, ModelState, RoundPlan, ArchitectureRelation, Assignment, Contribution
from image_fl import BACKEND, LAYERS
from severity import allocate_alpha, stats

CIFAR="47778676f509365b66a323201f901b3e5dbeb94c5c70f3ca2b9952280ff2fb56"
METHODS=("HeteroFL","FedRolex")
SETTINGS={"fashion-mnist":"O0","cifar10":"O2"}


def severity(out,name,y,seed):
    records=[]
    owners={}
    for a in (None,.5,.3,.1,.05,.01):
        if a is None:
            owner=f.assignment(y,seed,False,.5)[0]
            err,left=0.,0
        else:
            owner,err,left=allocate_alpha(y,seed,10,a)
        counts=np.bincount(owner*10+y,minlength=300).reshape(30,10)
        check(np.ptp(counts.sum(1))==0 and np.array_equal(counts.sum(0),np.bincount(y)),"Allocation")
        m=stats(counts)
        tag=str(a or "IID")
        sha=hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
        tier=np.random.default_rng([seed,90]).permutation(np.repeat([16,32,64],10))
        pooled=np.stack([counts[tier==w].sum(0) for w in (16,32,64)])
        save(out/f"{name}-{seed}-{tag}.json",dict(owner=owner,counts=counts,widths=tier,
            allocation=sha,tier_counts=pooled,tier_tv=stats(pooled)["tv"],**m))
        records.append(dict(dataset=name,seed=seed,alpha=tag,tv=m["tv"].mean(),p95=np.percentile(m["tv"],95),
            js=m["js_bits"].mean(),entropy=m["entropy_bits"].mean(),dominant=m["dominant"].mean(),
            missing_clients=int((m["missing"]>0).sum()),ipf_error=err,residual=left,review=err>1,allocation=sha))
        if a in (None,.1):
            check(err<=1 and (m["tv"].mean()>.1 if a else m["tv"].max()<.005),"Allocation rejected")
            owners[a]=(owner,sha)
    return records,owners,tier.tolist()


def strategy(state,widths,r,method):
    spec=ModelSpec("C7","cnn",r,tuple(BACKEND.describe(state)))
    plan=RoundPlan(str(r),r,ArchitectureRelation.STRUCTURALLY_RELATED,
                   tuple(Assignment(str(i),spec) for i in range(30)))
    rates={str(i):w/64 for i,w in enumerate(widths)}
    check(method in METHODS,"Unknown strategy")
    op=(FedRolex.prepare(plan,LAYERS,rates,convention="paper") if method=="FedRolex"
        else HeteroFL.prepare(plan,LAYERS,rates))
    return op,plan,ModelState(spec,state)


def mapped(state,widths,r,method):
    if method=="FedAvg":
        check(widths==[64]*30,"HS widths")
        return f.mapped(state,widths,r)
    op,plan,parent=strategy(state,widths,r,method)
    bases={w:op.extract(parent,str(widths.index(w)),backend=BACKEND) for w in sorted(set(widths))}
    def aggregate(local,sizes):
        updates=[Contribution(str(r),r,a,int(sizes[i]),local[i]) for i,a in enumerate(plan.assignments)]
        result=op.aggregate(parent,updates,backend=BACKEND).result
        check(result.total_samples==sum(sizes),"Aggregation")
        return result.models[0].state
    return bases,aggregate


def coverage(name,state,method,top):
    # Count actual joint output/input pairs. Spatial axes always travel intact.
    widths=[16,32,top]*10
    hits={k:np.zeros(v.shape[:2],np.int32) for k,v in state.items()}
    for r in range(192 if method=="FedRolex" else 1):
        op,_,_=strategy(state,widths,r,method)
        offset=r if method=="FedRolex" else 0
        expected={}
        for w in set(widths):
            prev=tuple(range(state["conv.0.weight"].shape[1]))
            fields={}
            for layer,mul in zip(LAYERS,(1,2,4,8,0)):
                units=tuple((offset+i)%(64*mul) for i in range(mul*w)) if mul else tuple(range(10))
                key=layer.weight
                fields[key]=(units,prev)+tuple(tuple(range(n)) for n in state[key].shape[2:])
                for v in layer.vectors:
                    fields[v]=(units,)
                prev=units
            expected[w]=fields
        for client in op.mapped.clients:
            w=widths[int(client.client_id)]
            check({v.name:v.axes for v in client.fields}==expected[w],"Coordinate mismatch")
        for fields in expected.values():
            for k,axes in fields.items():
                hits[k][np.ix_(*axes[:2])]+=10*(192 if method=="HeteroFL" else 1)
    rows=[]
    for k,a in hits.items():
        scale=state[k].size//a.size
        rows.append(dict(dataset=name,method=method,widths=f"16/32/{top}",field=k,
            parameters=state[k].size,uncovered=int((a==0).sum())*scale,
            minimum=int(a.min()),maximum=int(a.max()),exposure_cv=a.std()/a.mean()))
    return rows


def inputs(ids,seed,r,epoch,side,members):
    # Epoch one is exactly paired with E5.2. Epoch two uses disjoint streams.
    order = np.stack([np.random.default_rng([seed,r,i]+([epoch] if epoch else [])).permutation(idx)
                      for i,idx in zip(members,ids)])
    draws = f.c7.draws([seed*100+2*i for i in members],r+epoch*100000,len(ids[0]),side)
    return order,draws


class Clients(BaseClients):
    def __init__(self,x,y,ids,seed,state,lanes,members):
        self.members=members
        self.x,self.y,self.seed=x,y,seed
        self.ids=[ids[i] for i in members]
        width=len(state["conv.0.bias"])
        self.models=[f.network(x,width) for _ in range(lanes)]
        self.streams=[torch.cuda.Stream() for _ in range(lanes)] if x.is_cuda else [None]
        self.buffers={k:torch.empty((len(members),*v.shape),device=x.device,dtype=torch.float32)
                      for k,v in state.items()}

    def train(self,state,r,setting):
        batch,epochs = GRID[setting]
        x,y,seed = self.x,self.y,self.seed
        count,n = len(self.ids),len(self.ids[0])
        base = {k:torch.as_tensor(v,device=x.device) for k,v in state.items()}
        schedule = []
        for epoch in range(epochs):
            order,draws = inputs(self.ids,seed,r,epoch,x.shape[-1],self.members)
            schedule.append((torch.as_tensor(order,device=x.device),draws.to(x.device)))
        losses = torch.zeros(count,device=x.device)
        if x.is_cuda:
            main = torch.cuda.current_stream()
            for stream in self.streams:
                stream.wait_stream(main)
        for i in range(count):
            j = i%len(self.streams)
            with torch.cuda.stream(self.streams[j]) if x.is_cuda else f.nullcontext():
                nets = self.models[j]
                nets.train()
                f.restore(nets[0],base,1)
                opt = f.c7.optimiser(nets,7)
                opt.param_groups[0]["lr"] = lr(r)
                # Keep local momentum across O3 epochs, reset at each round.
                for indices,draws in schedule:
                    batches = indices[i:i+1].split(batch,1)
                    for ix,aug in zip(batches,draws[i:i+1].split(batch,1),strict=True):
                        losses[i:i+1] += f.c7.step(nets,opt,x,y,ix,aug)*ix.shape[1]
                for key,p in nets[0].named_parameters():
                    dest = self.buffers[key][i]
                    dest.copy_(p.detach().reshape_as(dest))
        if x.is_cuda:
            for stream in self.streams:
                main.wait_stream(stream)
        host = {k:a.cpu().numpy() for k,a in self.buffers.items()}
        values = (losses/(n*epochs)).tolist()
        check(np.isfinite(values).all(),"Nonfinite loss")
        return {self.members[i]:({k:v[i] for k,v in host.items()},values[i]) for i in range(count)}


def qualify(x,y,ids,seed,state,setting,members):
    serial = Clients(x,y,ids,seed,state,1,members)
    serial.train(state,0,setting)
    start = perf_counter()
    ref = serial.train(state,0,setting)
    options = [dict(lanes=1,seconds=perf_counter()-start,exact=True)]
    del serial
    for lanes in (2,4):
        engine = None
        try:
            engine = Clients(x,y,ids,seed,state,lanes,members)
            engine.train(state,0,setting)
            start = perf_counter()
            trial = engine.train(state,0,setting)
            elapsed = perf_counter()-start
            failed,err = f.compare(ref,trial)
            exact = not failed and err==0 and all(ref[i][1]==trial[i][1] for i in ref)
            options.append(dict(lanes=lanes,seconds=elapsed,max_abs=err,exact=exact))
            del trial
        except torch.cuda.OutOfMemoryError:
            options.append(dict(lanes=lanes,rejected="CUDA memory"))
        finally:
            del engine
            torch.cuda.empty_cache()
    winner = min((v for v in options if v.get("exact",False)),key=lambda v:v["seconds"])
    print("Execution benchmark",options,"selected",winner,flush=True)
    return dict(options=options,lanes=winner["lanes"])


def trajectory(out,source,name,mode,method,seed,data,owner,allocation,widths,env):
    setting=SETTINGS[name]
    baseline = f"{name}-{seed}-HOMO"+("-O2" if name=="cifar10" else "")
    key = f"{name}-{seed}-{mode}-{method}"
    folder = out/key
    folder.mkdir(exist_ok=True)
    x,y,dev,truth,flags = data
    ids = [np.flatnonzero(owner==i) for i in range(30)]
    master = f.network(x,64,seed=seed)[0]
    state = f.parameters(master)
    mark = json.loads(source.read(baseline+"/allocation.json"))
    cal = np.random.default_rng([seed,817]).permutation(len(x))[:1024]
    check(mark["calibration_positions"]==cal.tolist(),"Calibration drift")
    if mode=="HM":
        check(mark["allocation"]==allocation and np.array_equal(mark["owner"],owner),"Unmatched IID")
    cal=torch.as_tensor(cal,device=x.device)
    save(folder/"allocation.json",dict(owner=owner,allocation=allocation,widths=widths,
         calibration_positions=mark["calibration_positions"],reference=baseline))
    groups={w:[i for i,v in enumerate(widths) if v==w] for w in sorted(set(widths))}
    bases,_=mapped(state,widths,0,method)
    path = folder/"execution.json"
    if not path.exists():
        check(not list(folder.glob("round-*")),"Missing execution policy")
        with monitor(folder,"qualification",save):
            policy = {str(w):qualify(x,y,ids,seed,bases[w],setting,g) for w,g in groups.items()}
        save(path,policy)
    policy = read(path)
    context = hashlib.sha256(encode([env,key,mark,policy,widths,allocation]).encode()).hexdigest()
    history = []
    # Each atomic checkpoint contains metrics and predictions. Retain full weights
    # at milestones and at the latest round, compacting only after the next commit.
    files = sorted(folder.glob("round-*.npz"))
    check(len(files)<=ROUNDS+1,"Unexpected checkpoint")
    for r,p in enumerate(files):
        check(p.name==f"round-{r:03}.npz","Missing round")
        with np.load(p,allow_pickle=False) as z:
            row = json.loads(str(z["record"]))
            check(row["context"]==context and row["round"]==r,"Changed context")
            if r in KEEP or r==len(files)-1:
                state = {k:z[k] for k in state}
            if r==0:
                compare_prefix(source,baseline,r,state,z["prediction"],(row["primary"],row["without_flags"]))
        history.append(row)
    if len(files)==ROUNDS+1:
        return history
    engines={w:Clients(x,y,ids,seed,bases[w],policy[str(w)]["lanes"],g) for w,g in groups.items()}
    with monitor(folder,"training",save):
        for r in range(len(files),ROUNDS+1):
            start = perf_counter()
            torch.cuda.reset_peak_memory_stats()
            clients,payload,agg,train = [],0,0.,0.
            if r:
                bases,aggregate = mapped(state,widths,r-1,method)
                tick = perf_counter()
                rows = {}
                for w,engine in engines.items():
                    rows.update(engine.train(bases[w],r-1,setting))
                check(sorted(rows)==list(range(30)),'Missing client')
                train = perf_counter()-tick
                for i,(v,loss) in rows.items():
                    delta = np.concatenate([(v[k]-bases[widths[i]][k]).ravel() for k in v]).astype(float)
                    norm = np.sqrt(np.square(delta).sum())
                    check(np.isfinite(norm),"Nonfinite client")
                    clients.append(dict(client=i,n=len(ids[i]),width=widths[i],loss=loss,l2=norm,rms=norm/np.sqrt(delta.size)))
                    payload += sum(a.nbytes for a in v.values())
                tick = perf_counter()
                state = aggregate({i:a[0] for i,a in rows.items()},list(map(len,ids)))
                agg = perf_counter()-tick
                del rows,aggregate
            primary,alt,pred = f.evaluate(master,state,x,cal,dev,truth,flags)
            if r==0:
                compare_prefix(source,baseline,r,state,pred,(primary,alt))
            row = dict(context=context,round=r,primary=primary,without_flags=alt,clients=clients,setting=setting,batch=GRID[setting][0],epochs=GRID[setting][1],
                       lr=lr(r-1) if r else None,upload_bytes=payload,download_bytes=payload,
                       aggregation_s=agg,local_s=train,compute_s=perf_counter()-start,
                       peak_gpu_bytes=torch.cuda.max_memory_allocated())
            checkpoint(folder,r,state,row,pred)
            history.append(row)
            if r in KEEP or r%10==0:
                print(key,r,"accuracy",primary["accuracy"],"macro-F1",primary["macro_f1"],flush=True)
    return history


def control(source,key):
    result={}
    for r in range(161,193):
        with np.load(io.BytesIO(source.read(f"{key}/round-{r:03}.npz")),allow_pickle=False) as z:
            row=json.loads(str(z["record"]))
            check(row["round"]==r,"Prior round mismatch")
            for scope in ("primary","without_flags"):
                result.setdefault(scope,[]).append(row[scope]["macro_f1"])
    return {k:float(np.mean(v)) for k,v in result.items()}


def paired(out,cases,refs):
    rows=[]
    for (name,seed),values in refs.items():
        for scope,homo in values.items():
            def value(mode,method):
                key=f"{name}-{seed}-{mode}-{method}"
                if key in cases:
                    return float(np.mean([v[scope]["macro_f1"] for v in cases[key][-32:]]))
            hs=value("HS","FedAvg")
            for method in METHODS:
                hm,hsm=value("HM",method),value("HSM",method)
                if None not in (hs,hm,hsm):
                    rows.append(dict(dataset=name,seed=seed,scope=scope,method=method,HOMO=homo,HS=hs,HM=hm,HSM=hsm,
                        hs_minus_homo_pp=100*(hs-homo),hm_minus_homo_pp=100*(hm-homo),
                        hsm_minus_hs_pp=100*(hsm-hs),interaction_pp=100*(hsm-hm-hs+homo)))
    if rows:
        write(out/"paired.csv",rows)
    return rows


def main():
    parser=argparse.ArgumentParser()
    for k in ("out","repo","root","source","optim"):
        parser.add_argument("--"+k,type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    args=parser.parse_args()
    out=args.out.resolve()
    archive=Path(str(out)+".zip")
    check(not archive.exists() and digest(args.source)==PIN and digest(args.optim)==CIFAR,"Archive or pin mismatch")
    check(f.git(args.repo,"rev-parse","HEAD")==f.DH and not f.git(args.repo,"status","--porcelain","--untracked-files=no"),"DataHub checkout")
    folder,doc=f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1,"GPU 0 required")
    here=Path(__file__).resolve().parent
    cases,refs,parts={},{},{}
    with ZipFile(args.source) as original,ZipFile(args.optim) as optim:
        prior=json.loads(original.read("run.json"))
        tuned=json.loads(optim.read("run.json"))
        current=dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
            cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
            host=platform.node(),gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK)
        for k,v in current.items():
            check(prior[k]==tuned[k]==v,"Environment mismatch "+k)
        check(prior["commit"]==BASE and tuned["source_sha256"]==PIN and tuned["grid"]["O2"]==[64,1],"Provenance")
        env=dict(current,commit=f.git(here,"rev-parse","HEAD"),rounds=192,alpha=.1,widths=[16,32,64],
                 controls=[PIN,CIFAR],reserved_test_accessed=False,settings=SETTINGS,
                 batch={"fashion-mnist":256,"cifar10":64},epochs=1,optimiser=prior["optimiser"],
                 bn=prior["bn"],lr_schedule=prior["lr_schedule"],
                 code={n:digest(here/(n+".py")) for n in [*prior["code"],"image_homo","image_matrix"]})
        if args.resume:
            check(read(out/"run.json")==env,"Resume context changed")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",env)
        save(out/"handoff.json",doc)
        verified={}
        audits,structure=[],[]
        for name in SETTINGS:
            source=original if name=="fashion-mnist" else optim
            train,dev,spec=f.dataset(folder,doc,args.root,name)
            verified[name]=(train,dev)
            check(spec==json.loads(source.read(name+"-adapter.json")),"Adapter mismatch")
            save(out/(name+"-adapter.json"),spec)
            np.savez(out/(name+"-membership.npz"),train_ids=train[2],train_labels=train[1],
                     development_ids=dev[2],development_labels=dev[1],flagged=dev[3])
            for seed in SEEDS:
                records,owners,widths=severity(out,name,train[1],seed)
                audits.extend(records)
                parts[name,seed]=(owners,widths)
                key=f"{name}-{seed}-HOMO"+("-O2" if name=="cifar10" else "")
                mark=json.loads(source.read(key+"/allocation.json"))
                check(mark["allocation"]==owners[None][1] and np.array_equal(mark["owner"],owners[None][0]),"Unmatched IID")
                refs[name,seed]=control(source,key)
                print("E5.3",name,seed,refs[name,seed],flush=True)
            x=torch.tensor(train[0][:1],device="cuda")
            state=f.parameters(f.network(x,64)[0])
            for top in (48,64):
                for method in METHODS:
                    audit=coverage(name,state,method,top)
                    structure.extend(audit)
                    missing=sum(row["uncovered"] for row in audit)
                    print("E5.4",name,method,top,"uncovered",missing,flush=True)
                    check(top!=64 or missing==0,"Uncovered parameters")
        write(out/"severity.csv",audits)
        write(out/"coverage.csv",structure)
        save(out/"controls.json",{f"{d}-{s}":v for (d,s),v in refs.items()})
        queue=[("HS","FedAvg")]+[(mode,method) for mode in ("HM","HSM") for method in METHODS]
        for name in SETTINGS:
            source=original if name=="fashion-mnist" else optim
            train,dev=verified.pop(name)
            data=(torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
                  torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
            for seed in SEEDS:
                owners,widths=parts[name,seed]
                for mode,method in queue:
                    key=f"{name}-{seed}-{mode}-{method}"
                    owner,sha=owners[None if mode=="HM" else .1]
                    print("Starting",len(cases)+1,"of 20",key,flush=True)
                    cases[key]=trajectory(out,source,name,mode,method,seed,data,owner,sha,
                                          [64]*30 if mode=="HS" else widths,env)
                    report(out,cases)
                    paired(out,cases,refs)
            del data,train,dev
    check(len(paired(out,cases,refs))==16 and len(list(out.glob("*/round-*.npz")))==3860,"Incomplete matrix")
    check(digest(args.source)==PIN and digest(args.optim)==CIFAR and f.handoff(args.root)[1]==doc,"Source changed")
    files = {p.relative_to(out).as_posix():digest(p) for p in out.rglob("*")
             if p.is_file() and p.suffix in (".csv",".json",".npz")}
    tmp = archive.with_suffix(".zip.partial")
    with ZipFile(tmp,"w",ZIP_DEFLATED,compresslevel=1) as z:
        for name in files:
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(tmp) as z:
        check(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),"ZIP verification")
    os.replace(tmp,archive)
    print("PASS",archive,digest(archive))


if __name__=="__main__":
    main()
