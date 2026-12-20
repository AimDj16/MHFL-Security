"""PC01 benign C7 integration. Only the locked DataHub adapter may read pixels."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
from torch import nn
import fedagghub
from fedagghub.core import (ArchitectureRelation, Assignment, Contribution, ModelSpec,
                            ModelState, RoundPlan, run_round)
from fedagghub.backends.numpy import NumPyBackend
from fedagghub.averaging import FedAvg
from fedagghub.fedrolex import FedRolex
from fedagghub.heterofl import Layer
from homo_clean import check, encode, save, scores
from gpu_meter import monitor
from convergence import read,write
from severity import allocate_alpha,digest,stats

DH = "b21a0917906e8bc97ca92642addfe00afa2fab49"
LOCK = "663c8c426e1f234879da1bbcda87d9a0aa591cf317fed9bcfd5d9e69e3637b90"
SPEC = {"fashion-mnist":(54000,6000,1,28),"cifar10":(45000,5000,3,32)}
CONDITIONS = ("HOMO","HS","HM","HSM")
BACKEND = NumPyBackend()
LAYERS = tuple(Layer(f"conv.{j}.weight",(f"conv.{j}.bias",f"conv.{j+1}.weight",f"conv.{j+1}.bias"))
               for j in (0,3,6))+(Layer("hidden.weight",("hidden.bias",)),Layer("head.weight",("head.bias",)))


def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()


def bind(repo):
    global adapter,c7
    sys.path.insert(0,str(repo.resolve()))
    from scripts import image_adapter_v1 as adapter
    from scripts import run_images_idqp04c as c7
    for m in (adapter,adapter.audit,c7,c7.cap,c7.base):
        check(Path(m.__file__).resolve().parent==repo.resolve()/"scripts","Unexpected DataHub module")


def handoff(root):
    folder = root/"reports/image-classification/research_qualification/idqp-05ab-v1"/DH
    path = folder/"handoff.json"
    check(digest(path)==LOCK,"Handoff SHA256 mismatch")
    doc = read(path)
    check(doc["commit"]==DH and doc["reserved_test_accessed"] is False and
          doc["training_performed"] is False and set(doc["adapters"])==set(SPEC),"Handoff scope")
    return folder,doc


def dataset(folder,doc,root,name):
    lock = doc["adapters"][name]
    check(lock["file"]==name+"-adapter-v1.json","Adapter filename")
    path = folder/lock["file"]
    check(digest(path)==lock["sha256"],"Adapter SHA256")
    spec = read(path)
    check(spec["dataset"]==name and len(spec["classes"])==10,"Wrong dataset")
    train,dev = [adapter.load_split(root,path,lock["sha256"],part) for part in ("train","development")]
    n,m,c,h = SPEC[name]
    for (x,y,ids,flags),size in zip((train,dev),(n,m)):
        check(x.shape==(size,c,h,h) and x.dtype==np.float32 and np.isfinite(x).all(),"Image data")
        check(len(y)==size and np.array_equal(np.unique(y),np.arange(10)),"Labels")
    check(np.array_equal(np.sort(np.r_[train[2],dev[2]]),np.arange(n+m)) and not train[3].any(),
          "Membership mismatch")
    check(np.array_equal(dev[2][dev[3]],spec["flagged_development_ids"]),"Flag order")
    return train,dev,spec


def assignment(y,seed,skew,alpha):
    if skew:
        owner,err,left = allocate_alpha(y,seed,10,alpha)
    else:
        from pilot import _stratified
        owner = _stratified(y,seed)
        err,left = 0.,0
    counts = np.bincount(10*owner+y,minlength=300).reshape(30,10)
    check(np.ptp(counts.sum(1))==0 and np.array_equal(counts.sum(0),np.bincount(y)),"Client sizes")
    s = stats(counts)
    check(err<=1 and (s["tv"].mean()>.1 if skew else s["tv"].max()<.005),"Allocation qualification")
    strata = np.random.default_rng([seed,90]).permutation(np.repeat([16,32,48],10))
    return owner,dict(widths=strata.tolist(),counts=counts,alpha=alpha if skew else None,
                      residual_rows=left,ipf_error=err,allocation=hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest(),
                      tier_counts=[counts[strata==w].sum(0) for w in (16,32,48)],**s)


def network(x,width,b=1,seed=42):
    return c7.initialise(x,7,(seed,)*b,True,width)[0]


def parameters(net):
    out = {k:v.detach().cpu().numpy().copy() for k,v in net.named_parameters()}
    # Recover the 4x4 spatial block belonging to each incoming channel.
    a = out["hidden.weight"]
    out["head.weight"] = out["head.weight"].reshape(net.groups*10,-1)
    out["hidden.weight"] = a.reshape(len(a),-1,4,4)
    return out


@torch.no_grad()
def restore(net,base,b):
    for k,p in net.named_parameters():
        v = torch.as_tensor(base[k],device=p.device).reshape(len(p)//b,*p.shape[1:])
        p.view(b,*v.shape).copy_(v.expand(b,*v.shape))
    for layer in net.modules():
        if isinstance(layer,nn.BatchNorm2d):
            layer.reset_running_stats()


def mapped(state,widths,r):
    spec = ModelSpec("C7","cnn",r,tuple(BACKEND.describe(state)))
    parent = ModelState(spec,state)
    rolling = min(widths)<64
    relation = ArchitectureRelation.STRUCTURALLY_RELATED if rolling else ArchitectureRelation.IDENTICAL
    plan = RoundPlan(str(r),r,relation,tuple(Assignment(str(i),spec) for i in range(30)))
    if rolling:
        method = FedRolex.prepare(plan,LAYERS,{str(i):w/64 for i,w in enumerate(widths)},convention="paper")
        bases = {w:method.extract(parent,str(widths.index(w)),backend=BACKEND) for w in sorted(set(widths))}
        for cm in method.mapped.clients:
            w = widths[int(cm.client_id)]
            fields = {f.name:f.axes for f in cm.fields}
            prev = tuple(range(state["conv.0.weight"].shape[1]))
            for layer,mul in zip(LAYERS,(1,2,4,8,0)):
                units = tuple((r+i)%(mul*64) for i in range(w*mul)) if mul else tuple(range(10))
                check(fields[layer.weight][:2]==(units,prev) and
                      all(fields[v]==(units,) for v in layer.vectors),"Incompatible C7 axes")
                prev = units
    else:
        bases = {64:state}
    def aggregate(local,sizes):
        contributions = [Contribution(str(r),r,a,int(sizes[i]),local[i]) for i,a in enumerate(plan.assignments)]
        if rolling:
            result = method.aggregate(parent,contributions,backend=BACKEND).result
        else:
            result = run_round(plan,{"C7":parent},contributions,backend=BACKEND,strategy=FedAvg(BACKEND))
        check(result.total_samples==sum(sizes),"Aggregation denominator")
        return result.models[0].state
    return bases,aggregate


def fit(x,y,base,width,members,ids,seed,r,cache):
    b = len(members)
    if (width,b) not in cache:
        cache[width,b] = network(x,width,b)
    nets = cache[width,b]
    nets.train()
    restore(nets[0],base,b)
    opt = c7.optimiser(nets,7)
    opt.param_groups[0]["lr"] = .025*(1+math.cos(math.pi*r/192))
    order = np.stack([np.random.default_rng([seed,r,i]).permutation(ids[i]) for i in members])
    index = torch.as_tensor(order,device=x.device)
    draws = c7.draws([seed*100+2*i for i in members],r,len(order[0]),x.shape[-1]).to(x.device)
    loss = torch.zeros(b,device=x.device)
    for ix,aug in zip(index.split(256,1),draws.split(256,1),strict=True):
        loss += c7.step(nets,opt,x,y,ix,aug)*ix.shape[1]
    check(torch.isfinite(loss).all().item(),"Nonfinite local loss")
    parts = {k:np.split(v,b) for k,v in parameters(nets[0]).items()}
    return {i:({k:v[j] for k,v in parts.items()},float(a)) for j,(i,a) in
            enumerate(zip(members,(loss/index.shape[1]).tolist()))}


def grouped(x,y,base,w,members,ids,seed,r,cache,b):
    rows = {}
    for j in range(0,len(members),b):
        rows.update(fit(x,y,base,w,members[j:j+b],ids,seed,r,cache))
    return rows


def compare(ref,trial):
    failed = []
    worst = 0.
    for i,(state,loss) in ref.items():
        other,value = trial[i]
        ok = np.isclose(value,loss,rtol=1e-4,atol=1e-4)
        for key,v in state.items():
            check(np.isfinite(other[key]).all(),"Nonfinite grouped result")
            worst = max(worst,float(np.max(np.abs(v-other[key]))))
            ok = ok and np.allclose(v,other[key],rtol=1e-4,atol=1e-5)
        if not ok:
            failed.append(i)
    return failed,worst


def benchmark(x,y,state,widths,ids,seed,cache):
    bases,_ = mapped(state,widths,0)
    policy = {}
    for w,base in bases.items():
        members = [i for i,v in enumerate(widths) if v==w]
        def run(b):
            return grouped(x,y,base,w,members,ids,seed,0,cache,b)
        # Warm the kernels before measuring a complete first local epoch.
        fit(x,y,base,w,members[:1],ids,seed,0,cache)
        start = perf_counter()
        reference = run(1)
        choices = [dict(batch=1,replay=[],seconds=perf_counter()-start,max_abs=0.)]
        for b in (2,5):
            try:
                fit(x,y,base,w,members[:b],ids,seed,0,cache)
                trial = run(b)
                replay,worst = compare(reference,trial)
                start = perf_counter()
                result = run(b)
                if replay:
                    result.update(grouped(x,y,base,w,replay,ids,seed,0,cache,1))
                seconds = perf_counter()-start
                failed,err = compare(reference,result)
                check(not failed,"Sequential replay mismatch")
                choices.append(dict(batch=b,replay=replay,seconds=seconds,max_abs=err,raw_max=worst))
                del trial,result
            except torch.cuda.OutOfMemoryError:
                cache.pop((w,b),None)
                torch.cuda.empty_cache()
                choices.append(dict(batch=b,rejected="CUDA memory"))
        winner = min(choices,key=lambda t:t.get("seconds",float("inf")))
        policy[str(w)] = dict(selected=winner,choices=choices)
        print("width",w,"selected",winner,flush=True)
    return policy


@torch.no_grad()
def evaluate(net,state,x,cal,dev,truth,flags):
    restore(net,state,1)
    net.train()
    for layer in net.modules():
        if isinstance(layer,nn.BatchNorm2d):
            layer.momentum = None
    for index in cal.split(256):
        net(x.index_select(0,index))
    net.eval()
    outputs = torch.cat([net(chunk)[:,0] for chunk in dev.split(256)])
    check(torch.isfinite(outputs).all().item(),"Nonfinite predictions")
    pred = outputs.argmax(1).cpu().numpy()
    losses = -outputs.log_softmax(-1).cpu().numpy()[np.arange(len(truth)),truth]
    def metrics(keep):
        cm = np.bincount(10*truth[keep]+pred[keep],minlength=100).reshape(10,10)
        check(cm.sum()==keep.sum(),"Confusion denominator")
        return dict(**scores(cm),loss=float(losses[keep].mean()))
    return metrics(np.ones(len(flags),bool)),metrics(~flags),pred


def run(folder,data,seed,condition,owner,audit,env):
    x,y,dev,truth,flags = data
    ids = [np.flatnonzero(owner==i) for i in range(30)]
    widths = audit["widths"] if condition in ("HM","HSM") else [64]*30
    master = network(x,64,seed=seed)[0]
    state = parameters(master)
    initial = hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest()
    cal = np.random.default_rng([seed,817]).permutation(len(x))[:1024]
    mark = dict(**env,seed=seed,condition=condition,widths=widths,initial=initial,
                allocation=audit["allocation"],calibration_positions=cal.tolist())
    cal = torch.as_tensor(cal,device=x.device)
    folder.mkdir(exist_ok=True)
    manifest = folder/"manifest.json"
    if manifest.exists():
        check(read(manifest)==mark,"Changed run context")
    else:
        save(manifest,mark)
    cache = {}
    policy_file = folder/"execution.json"
    if not policy_file.exists():
        check(not list(folder.glob("round-*.npz")),"Lost group policy")
        with monitor(folder,"qualification",save) if x.is_cuda else nullcontext():
            qualified = benchmark(x,y,state,widths,ids,seed,cache)
        save(policy_file,qualified)
    policy = read(policy_file)
    context = hashlib.sha256(encode([mark,policy]).encode()).hexdigest()
    files = sorted(folder.glob("round-*.npz"))
    check([p.name for p in files]==[f"round-{i:03}.npz" for i in range(len(files))]
          and len(files)<=env["rounds"]+1,"Incomplete checkpoint chain")
    history = []
    track = x.is_cuda and len(files)<=env["rounds"]
    if x.is_cuda and not track:
        check(any(folder.glob("gpu-training-*.json")),"Missing training telemetry, start a fresh qualification")
    with monitor(folder,"training",save) if track else nullcontext():
        for r in range(env["rounds"]+1):
            dest = folder/f"round-{r:03}.npz"
            if dest.exists():
                with np.load(dest,allow_pickle=False) as z:
                    row = json.loads(str(z["record"]))
                    check(row["context"]==context and row["round"]==r,"Wrong checkpoint")
                    state = {k:z[k] for k in state}
                history.append(row)
                continue
            start = perf_counter()
            records,local,payload,agg = [],{},0,0.
            if x.is_cuda:
                torch.cuda.reset_peak_memory_stats()
            if r:
                bases,aggregate = mapped(state,widths,r-1)
                for w,base in bases.items():
                    members = [i for i,width in enumerate(widths) if width==w]
                    rule = policy[str(w)]["selected"]
                    rows = grouped(x,y,base,w,members,ids,seed,r-1,cache,rule["batch"])
                    if rule["replay"]:
                        rows.update(grouped(x,y,base,w,rule["replay"],ids,seed,r-1,cache,1))
                    for i,(v,loss) in rows.items():
                        local[i] = v
                        payload += sum(p.nbytes for p in v.values())
                        delta = np.concatenate([(v[k]-base[k]).ravel() for k in v]).astype(float)
                        norm = np.sqrt(np.square(delta).sum())
                        check(np.isfinite(norm),"Nonfinite client update")
                        records.append(dict(client=i,width=w,n=len(ids[i]),loss=loss,l2=norm,
                            rms=norm/np.sqrt(delta.size),replay=i in rule["replay"]))
                check(sorted(local)==list(range(30)),"Incomplete contributions")
                tick = perf_counter()
                state = aggregate(local,list(map(len,ids)))
                agg = perf_counter()-tick
            primary,sensitivity,pred = evaluate(master,state,x,cal,dev,truth,flags)
            row = dict(round=r,context=context,primary=primary,without_flags=sensitivity,
                       clients=records,upload_bytes=payload,download_bytes=payload,aggregation_s=agg,
                       peak_gpu_bytes=torch.cuda.max_memory_allocated() if x.is_cuda else None,
                       compute_s=perf_counter()-start)
            tmp = dest.with_suffix(".part")
            with tmp.open("wb") as f:
                np.savez(f,**state,record=encode(row),prediction=pred)
            os.replace(tmp,dest)
            history.append(row)
            print(folder.name,r,"accuracy",primary["accuracy"],"macro-F1",primary["macro_f1"],flush=True)
    save(folder/"history.json",history)
    return history


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo","root","out"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--resume",action="store_true")
    args = p.parse_args()
    out = args.out.resolve()
    archive = Path(str(out)+".zip")
    check(not archive.exists(),"Archive already complete")
    check(git(args.repo,"rev-parse","HEAD")==DH and not git(args.repo,"status","--porcelain","--untracked-files=no"),
          "Unexpected DataHub version or tracked changes")
    check(fedagghub.__version__=="0.1.0.dev8","Expected FedAggHub dev8")
    folder,doc = handoff(args.root)
    bind(args.repo)
    c7.base.configure(True)
    check(torch.cuda.device_count()==1 and os.getenv("CUDA_VISIBLE_DEVICES","0")=="0","Expected GPU 0")
    here = Path(__file__).resolve().parent
    env = dict(commit=git(here,"rev-parse","HEAD"),datahub=DH,handoff=LOCK,python=platform.python_version(),
               cuda=torch.version.cuda,numpy=np.__version__,torch=str(torch.__version__),gpu=torch.cuda.get_device_name(),
               cudnn=torch.backends.cudnn.version(),host=platform.node(),fedagghub=fedagghub.__version__,fedagghub_commit="6e49f2cc529520fed37ecca4af634550af3148ca",
               epochs=1,batch=256,rounds=3,alpha=.5,lr_schedule="first 3 of 192 cosine, peak .05",
               bn="local mini-batch; aggregate affine only; server recalibrates on 1024 fixed training rows",
               optimiser="C7 SGD momentum .9 weight decay .0005 reset every round",
               reserved_test_accessed=False,code={n:digest(here/(n+".py")) for n in
               ("image_fl","pilot","homo_clean","severity","gpu_meter","convergence","torch_device","gpu_clients")})
    if args.resume:
        check(read(out/"run.json")==env,"Cannot resume under changed settings")
    else:
        out.mkdir(parents=True,exist_ok=False)
        save(out/"run.json",env)
    save(out/"handoff.json",doc)
    summary,per_class,telemetry = [],[],[]
    verified = {name:dataset(folder,doc,args.root,name) for name in SPEC}
    for name in SPEC:
        train,dev,spec = verified.pop(name)
        print(name,"verified",len(train[1]),len(dev[1]),"flags",dev[3].sum(),flush=True)
        save(out/(name+"-adapter.json"),spec)
        np.savez(out/(name+"-membership.npz"),train_ids=train[2],train_labels=train[1],
                 development_ids=dev[2],development_labels=dev[1],flagged=dev[3])
        data = (torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
                torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
        for seed in (42,211):
            partitions = [assignment(train[1],seed,skew,.5) for skew in (False,True)]
            for skew,(owner,audit) in enumerate(partitions):
                save(out/f"{name}-{seed}-{skew}.json",dict(**audit,owner=owner))
            for condition in CONDITIONS:
                key = f"{name}-{seed}-{condition}"
                owner,audit = partitions[int(condition in ("HS","HSM"))]
                history = run(out/key,data,seed,condition,owner,audit,env)
                for row in history:
                    for scope in ("primary","without_flags"):
                        s = row[scope]
                        info = dict(dataset=name,seed=seed,condition=condition,round=row["round"],scope=scope)
                        summary.append(dict(**info,mean_tv=float(np.mean(audit["tv"])),
                            **{k:v for k,v in s.items() if k not in ("per_class","confusion")}))
                        for i in range(10):
                            per_class.append(dict(**info,class_id=i,**{k:v[i] for k,v in s["per_class"].items()}))
                for path in (out/key).glob("gpu-*.json"):
                    g = read(path)
                    s = g["summary"]
                    telemetry.append(dict(experiment=key,phase=g["phase"],session=g["start_utc"],
                        wall_s=g["wall_s"],coverage_s=s["power_coverage_s"],estimated_Wh=s["estimated_Wh"],
                        mean_gpu=s.get("util_percent",{}).get("mean"),mean_W=s.get("watts",{}).get("mean")))
                write(out/"summary.csv",summary)
                write(out/"per_class.csv",per_class)
        del data,train,dev
    check(len(summary)==128 and len(per_class)==1280 and len(list(out.glob("*/round-*.npz")))==64,"Incomplete queue")
    check({(t["experiment"],t["phase"]) for t in telemetry} >=
          {(f"{d}-{s}-{c}",p) for d in SPEC for s in (42,211) for c in CONDITIONS
           for p in ("training","qualification")},"Missing GPU session files")
    write(out/"gpu.csv",telemetry)
    check(handoff(args.root)[1]==doc,"Changed DataHub handoff")
    files = {f.relative_to(out).as_posix():digest(f) for f in out.rglob("*") if f.is_file() and f.suffix in (".json",".npz",".csv")}
    tmp = Path(str(archive)+".partial")
    with ZipFile(tmp,"w",ZIP_DEFLATED) as z:
        for name in files:
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(tmp) as z:
        check(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),"Integrity failure")
    os.replace(tmp,archive)
    print("PASS",archive,digest(archive))


if __name__=="__main__":
    main()
