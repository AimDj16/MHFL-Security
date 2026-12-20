"""E5.2B CIFAR-10, clean 192-round FedAvg. Keep the E5.1 data, model and client streams."""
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


def inputs(ids,seed,r,epoch,side):
    # Epoch one is exactly paired with E5.2. Epoch two uses disjoint streams.
    order = np.stack([np.random.default_rng([seed,r,i]+([epoch] if epoch else [])).permutation(idx)
                      for i,idx in enumerate(ids)])
    draws = f.c7.draws([seed*100+2*i for i in range(len(ids))],r+epoch*100000,len(ids[0]),side)
    return order,draws


class Clients(BaseClients):
    def train(self,state,r,setting):
        batch,epochs = GRID[setting]
        x,y,seed = self.x,self.y,self.seed
        count,n = len(self.ids),len(self.ids[0])
        base = {k:torch.as_tensor(v,device=x.device) for k,v in state.items()}
        schedule = []
        for epoch in range(epochs):
            order,draws = inputs(self.ids,seed,r,epoch,x.shape[-1])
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
        return {i:({k:v[i] for k,v in host.items()},values[i]) for i in range(count)}


def qualify(x,y,ids,seed,state,setting):
    serial = Clients(x,y,ids,seed,state,1)
    serial.train(state,0,setting)
    start = perf_counter()
    ref = serial.train(state,0,setting)
    options = [dict(lanes=1,seconds=perf_counter()-start,exact=True)]
    del serial
    for lanes in (2,4):
        engine = None
        try:
            engine = Clients(x,y,ids,seed,state,lanes)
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


def trajectory(out,source,setting,seed,data,owner,audit,env):
    baseline = f"cifar10-{seed}-HOMO"
    key = baseline+"-"+setting
    folder = out/key
    folder.mkdir(exist_ok=True)
    x,y,dev,truth,flags = data
    ids = [np.flatnonzero(owner==i) for i in range(30)]
    master = f.network(x,64,seed=seed)[0]
    state = f.parameters(master)
    mark = json.loads(source.read(baseline+"/allocation.json"))
    cal = np.random.default_rng([seed,817]).permutation(len(x))[:1024]
    check(mark["allocation"]==audit["allocation"] and mark["calibration_positions"]==cal.tolist()
          and np.array_equal(owner,mark["owner"]),"E5.2 allocation mismatch")
    cal = torch.as_tensor(cal,device=x.device)
    save(folder/"allocation.json",dict(owner=owner,counts=audit["counts"],tv=audit["tv"],
         allocation=audit["allocation"],calibration_positions=mark["calibration_positions"]))
    path = folder/"execution.json"
    if not path.exists():
        check(not list(folder.glob("round-*")),"Missing execution policy")
        with monitor(folder,"qualification",save):
            policy = qualify(x,y,ids,seed,state,setting)
        save(path,policy)
    policy = read(path)
    context = hashlib.sha256(encode([env,key,mark,policy]).encode()).hexdigest()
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
    lanes = policy["lanes"]
    engine = Clients(x,y,ids,seed,state,lanes)
    with monitor(folder,"training",save):
        for r in range(len(files),ROUNDS+1):
            start = perf_counter()
            torch.cuda.reset_peak_memory_stats()
            clients,payload,agg,train = [],0,0.,0.
            if r:
                _,aggregate = f.mapped(state,[64]*30,r-1)
                tick = perf_counter()
                rows = engine.train(state,r-1,setting)
                train = perf_counter()-tick
                for i,(v,loss) in rows.items():
                    delta = np.concatenate([(v[k]-state[k]).ravel() for k in v]).astype(float)
                    norm = np.sqrt(np.square(delta).sum())
                    check(np.isfinite(norm),"Nonfinite client")
                    clients.append(dict(client=i,n=len(ids[i]),width=64,loss=loss,l2=norm,rms=norm/np.sqrt(delta.size)))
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


def original(source,seed):
    base = f"cifar10-{seed}-HOMO"
    history = []
    for r in range(ROUNDS+1):
        with np.load(io.BytesIO(source.read(f"{base}/round-{r:03}.npz")),allow_pickle=False) as z:
            row = json.loads(str(z["record"]))
            check(row["round"]==r and len(row["clients"])==(30 if r else 0),"Invalid O0")
            history.append(row)
    return history


def comparison(out,cases):
    rows = []
    for seed in SEEDS:
        base = f"cifar10-{seed}-HOMO-"
        for scope in ("primary","without_flags"):
            ref = np.mean([v[scope]["macro_f1"] for v in cases[base+"O0"][-32:]])
            for setting,(batch,epochs) in GRID.items():
                key = base+setting
                if key not in cases:
                    continue
                history = cases[key]
                window = [v[scope] for v in history[-32:]]
                mean = np.mean([v["macro_f1"] for v in window])
                per = np.mean([v["per_class"]["f1"] for v in window],axis=0)
                rows.append(dict(seed=seed,scope=scope,setting=setting,batch=batch,epochs=epochs,
                    steps=epochs*math.ceil(1500/batch),mean32=mean,gain_pp=100*(mean-ref),
                    sd32=np.std([v["macro_f1"] for v in window]),accuracy32=np.mean([v["accuracy"] for v in window]),
                    worst_class=int(np.argmin(per)),worst_f1=min(per),compute_s=sum(v["compute_s"] for v in history[1:])))
    write(out/"paired.csv",rows)
    means = []
    for setting in GRID:
        pair = [r for r in rows if r["scope"]=="primary" and r["setting"]==setting]
        if len(pair)==2:
            means.append(dict(setting=setting,**{k:np.mean([r[k] for r in pair])
                         for k in ("mean32","gain_pp","accuracy32","worst_f1","compute_s")}))
    write(out/"overview.csv",means)


def main():
    parser = argparse.ArgumentParser()
    for key in ("out","repo","root","source"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    archive = Path(str(out)+".zip")
    check(not archive.exists() and digest(args.source)==PIN,"Output exists or E5.2 checksum mismatch")
    here = Path(__file__).resolve().parent
    check(f.git(args.repo,"rev-parse","HEAD")==f.DH and not f.git(args.repo,"status","--porcelain","--untracked-files=no"),"DataHub checkout")
    folder,doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1,"Expected one visible GPU")
    cases = {}
    with ZipFile(args.source) as source:
        prior = json.loads(source.read("run.json"))
        current = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
            cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
            host=platform.node(),gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK,commit=BASE)
        for k,v in current.items():
            check(prior[k]==v,"E5.2 mismatch "+k)
        check(prior["rounds"]==192 and prior["epochs"]==1 and prior["batch"]==256
              and prior["condition"]=="HOMO" and prior["reserved_test_accessed"] is False,"Prior settings")
        env = dict(prior,batch=None,epochs=None,grid={k:list(v) for k,v in GRID.items()},dataset="cifar10",
                   shared_runner=digest(here/"image_homo.py"),commit=f.git(here,"rev-parse","HEAD"),rounds=ROUNDS,alpha=None,condition="HOMO",
                   source_sha256=PIN,lr_schedule="cosine 192 peak .05",runner=digest(Path(__file__)),
                   code={n:digest(here/(n+".py")) for n in prior["code"]})
        if args.resume:
            check(read(out/"run.json")==env,"Resume context mismatch")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",env)
        save(out/"handoff.json",doc)
        train,dev,spec = f.dataset(folder,doc,args.root,"cifar10")
        save(out/"cifar10-adapter.json",spec)
        check(spec==json.loads(source.read("cifar10-adapter.json")),"Changed data adapter")
        np.savez(out/"cifar10-membership.npz",train_ids=train[2],train_labels=train[1],
                 development_ids=dev[2],development_labels=dev[1],flagged=dev[3])
        data = (torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
                torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
        for seed in SEEDS:
            base = f"cifar10-{seed}-HOMO"
            cases[base+"-O0"] = original(source,seed)
            # Include original telemetry in the comparison, labelled O0.
            origin = out/(base+"-O0")
            origin.mkdir(exist_ok=True)
            for path in source.namelist():
                if path.startswith(base+"/gpu-") and path.endswith(".json"):
                    save(origin/Path(path).name,json.loads(source.read(path)))
        for setting in ("O1","O2","O3"):
            for seed in SEEDS:
                owner,audit = f.assignment(train[1],seed,False,.5)
                key = f"cifar10-{seed}-HOMO-{setting}"
                print("Starting",key,GRID[setting],flush=True)
                cases[key] = trajectory(out,source,setting,seed,data,owner,audit,env)
                report(out,cases)
                comparison(out,cases)
    check(len(cases)==8 and len(list(out.glob("*/round-*.npz")))==1158,"Incomplete queue")
    check(digest(args.source)==PIN and f.handoff(args.root)[1]==doc,"Source changed")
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
