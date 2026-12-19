"""E5.2, clean 192-round FedAvg. Keep the E5.1 data, model and client streams."""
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

PIN = "c274cabe8261f7321ff042e66a5e23566532d52f75fad68b1a77f3f91d0e76cb"
BASE = "7b02b82c251055d8fa43933076b79e04f107e12f"
ROUNDS = 192
KEEP = {0,1,2,3,20,32,50,64,96,128,160,192} | set(range(16,193,16))
SEEDS = (42,211)


def lr(r):
    return .025*(1+math.cos(math.pi*r/192))


class Clients:
    """Independent width-64 kernels. Stage all uploads together before CPU FedAvg."""
    def __init__(self,x,y,ids,seed,state,lanes):
        self.x,self.y,self.ids,self.seed = x,y,ids,seed
        self.models = [f.network(x,64) for _ in range(lanes)]
        self.streams = [torch.cuda.Stream() for _ in range(lanes)] if x.is_cuda else [None]
        self.buffers = {k:torch.empty((len(ids),*a.shape),device=x.device,
                        dtype=torch.from_numpy(a).dtype) for k,a in state.items()}
        check(len(set(map(len,ids)))==1,"Unequal client counts")

    def train(self,state,r):
        x,y,seed = self.x,self.y,self.seed
        count,n = len(self.ids),len(self.ids[0])
        base = {k:torch.as_tensor(v,device=x.device) for k,v in state.items()}
        order = np.stack([np.random.default_rng([seed,r,i]).permutation(idx)
                          for i,idx in enumerate(self.ids)])
        indices = torch.as_tensor(order,device=x.device)
        draws = f.c7.draws([seed*100+2*i for i in range(count)],r,n,x.shape[-1]).to(x.device)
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
                for ix,aug in zip(indices[i:i+1].split(256,1),draws[i:i+1].split(256,1),strict=True):
                    losses[i:i+1] += f.c7.step(nets,opt,x,y,ix,aug)*ix.shape[1]
                for key,p in nets[0].named_parameters():
                    dest = self.buffers[key][i]
                    dest.copy_(p.detach().reshape_as(dest))
        if x.is_cuda:
            for stream in self.streams:
                main.wait_stream(stream)
        host = {k:a.cpu().numpy() for k,a in self.buffers.items()}
        values = (losses/n).tolist()
        check(np.isfinite(values).all(),"Nonfinite loss")
        return {i:({k:v[i] for k,v in host.items()},values[i]) for i in range(count)}


def qualify(x,y,ids,seed,state):
    def reference():
        return f.grouped(x,y,state,64,list(range(len(ids))),ids,seed,0,cache,1)
    cache = {}
    reference()
    start = perf_counter()
    ref = reference()
    options = [dict(lanes=0,seconds=perf_counter()-start)]
    for lanes in (1,2,4):
        engine = None
        try:
            engine = Clients(x,y,ids,seed,state,lanes)
            engine.train(state,0)
            start = perf_counter()
            trial = engine.train(state,0)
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
    winner = min((v for v in options if v.get("exact",v["lanes"]==0)),key=lambda v:v["seconds"])
    print("Execution benchmark",options,"selected",winner,flush=True)
    return dict(options=options,lanes=winner["lanes"])


def compare_prefix(source,key,r,state,pred,metrics):
    with np.load(io.BytesIO(source.read(f"{key}/round-{r:03}.npz")),allow_pickle=False) as z:
        check(all(np.array_equal(v,z[k]) for k,v in state.items()),f"{key} R{r} parameter drift")
        check(np.array_equal(pred,z["prediction"]),f"{key} R{r} prediction drift")
        old = json.loads(str(z["record"]))
        for scope,m in zip(("primary","without_flags"),metrics):
            check(np.array_equal(m["confusion"],old[scope]["confusion"]), "Confusion drift")


def trajectory(out,source,name,seed,data,owner,audit,env):
    key = f"{name}-{seed}-HOMO"
    folder = out/key
    folder.mkdir(exist_ok=True)
    x,y,dev,truth,flags = data
    ids = [np.flatnonzero(owner==i) for i in range(30)]
    master = f.network(x,64,seed=seed)[0]
    state = f.parameters(master)
    mark = json.loads(source.read(key+"/manifest.json"))
    cal = np.random.default_rng([seed,817]).permutation(len(x))[:1024]
    check(mark["allocation"]==audit["allocation"] and mark["calibration_positions"]==cal.tolist()
          and mark["widths"]==[64]*30 and mark["commit"]==BASE,"E5.1 manifest mismatch")
    cal = torch.as_tensor(cal,device=x.device)
    save(folder/"allocation.json",dict(owner=owner,counts=audit["counts"],tv=audit["tv"],
         allocation=audit["allocation"],calibration_positions=mark["calibration_positions"]))
    path = folder/"execution.json"
    if not path.exists():
        check(not list(folder.glob("round-*")),"Missing execution policy")
        with monitor(folder,"qualification",save):
            policy = qualify(x,y,ids,seed,state)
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
            if r<=3:
                compare_prefix(source,key,r,state,z["prediction"],(row["primary"],row["without_flags"]))
        history.append(row)
    if len(files)==ROUNDS+1:
        return history
    lanes = policy["lanes"]
    engine = Clients(x,y,ids,seed,state,lanes) if lanes else None
    cache = {}
    with monitor(folder,"training",save):
        for r in range(len(files),ROUNDS+1):
            start = perf_counter()
            torch.cuda.reset_peak_memory_stats()
            clients,payload,agg,train = [],0,0.,0.
            if r:
                _,aggregate = f.mapped(state,[64]*30,r-1)
                tick = perf_counter()
                rows = (engine.train(state,r-1) if engine else
                        f.grouped(x,y,state,64,list(range(30)),ids,seed,r-1,cache,1))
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
            if r<=3:
                compare_prefix(source,key,r,state,pred,(primary,alt))
            row = dict(context=context,round=r,primary=primary,without_flags=alt,clients=clients,
                       lr=lr(r-1) if r else None,upload_bytes=payload,download_bytes=payload,
                       aggregation_s=agg,local_s=train,compute_s=perf_counter()-start,
                       peak_gpu_bytes=torch.cuda.max_memory_allocated())
            checkpoint(folder,r,state,row,pred)
            history.append(row)
            if r in KEEP or r%10==0:
                print(key,r,"accuracy",primary["accuracy"],"macro-F1",primary["macro_f1"],flush=True)
    return history


def checkpoint(folder,r,state,row,pred):
    def store(i,arrays):
        path = folder/f"round-{i:03}.npz"
        tmp = path.with_suffix(".part")
        with tmp.open("wb") as handle:
            np.savez(handle,**arrays)
        os.replace(tmp,path)
    store(r,dict(**state,record=encode(row),prediction=pred))
    if r>0 and r-1 not in KEEP:
        with np.load(folder/f"round-{r-1:03}.npz",allow_pickle=False) as z:
            compact = {k:z[k] for k in ("record","prediction")}
        store(r-1,compact)


def report(out,histories):
    rows,classes,summary,gpu = [],[],[],[]
    for key,history in histories.items():
        check(len(history)==ROUNDS+1,"Incomplete trajectory")
        for scope in ("primary","without_flags"):
            series = []
            for r,row in enumerate(history):
                check(row["round"]==r and len(row["clients"])==(30 if r else 0),"Bad client count")
                s = row[scope]
                info = dict(experiment=key,scope=scope,round=r)
                series.append(s["macro_f1"])
                rows.append(dict(**info,**{k:v for k,v in s.items() if k not in ("confusion","per_class")},
                        **{k:row[k] for k in ("lr","local_s","aggregation_s","compute_s","peak_gpu_bytes","upload_bytes","download_bytes")}))
                for i in range(10):
                    classes.append(dict(**info,class_id=i,**{k:v[i] for k,v in s["per_class"].items()}))
            summary.append(dict(experiment=key,scope=scope,accuracy=s["accuracy"],macro_f1=series[-1],
                       mean32=np.mean(series[-32:]),sd32=np.std(series[-32:]),
                       change32_pp=100*(np.mean(series[-32:])-np.mean(series[-64:-32])),
                       **{f"F1_R{i}":series[i] for i in sorted(KEEP)}))
        sessions = [read(p) for p in sorted((out/key).glob("gpu-*.json"))]
        check({"qualification","training"}<={v["phase"] for v in sessions},"Missing GPU session")
        for g in sessions:
            s = g["summary"]
            gpu.append(dict(experiment=key,phase=g["phase"],session=g["start_utc"],seconds=g["wall_s"],
                    coverage_s=s["power_coverage_s"],Wh=s["estimated_Wh"],
                    **{k+"_"+a:s.get(k,{}).get(a) for k in ("util_percent","watts","memory_MiB","temp_C")
                       for a in ("mean","peak")}))
    for name,values in (("metrics",rows),("per_class",classes),("summary",summary),("gpu",gpu)):
        write(out/(name+".csv"),values)


def main():
    parser = argparse.ArgumentParser()
    for key in ("out","repo","root","source"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    archive = Path(str(out)+".zip")
    check(not archive.exists() and digest(args.source)==PIN,"Output exists or E5.1 checksum mismatch")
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
            check(prior[k]==v,"E5.1 mismatch "+k)
        env = dict(prior,commit=f.git(here,"rev-parse","HEAD"),rounds=ROUNDS,alpha=None,condition="HOMO",
                   source_sha256=PIN,lr_schedule="cosine 192 peak .05",runner=digest(Path(__file__)),
                   code={n:digest(here/(n+".py")) for n in prior["code"]})
        if args.resume:
            check(read(out/"run.json")==env,"Resume context mismatch")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",env)
        save(out/"handoff.json",doc)
        verified = {n:f.dataset(folder,doc,args.root,n) for n in f.SPEC}
        for name in f.SPEC:
            train,dev,spec = verified.pop(name)
            save(out/(name+"-adapter.json"),spec)
            np.savez(out/(name+"-membership.npz"),train_ids=train[2],train_labels=train[1],
                     development_ids=dev[2],development_labels=dev[1],flagged=dev[3])
            data = (torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
                    torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
            for seed in SEEDS:
                owner,audit = f.assignment(train[1],seed,False,.5)
                cases[f"{name}-{seed}-HOMO"] = trajectory(out,source,name,seed,data,owner,audit,env)
                report(out,cases)
            del data,train,dev
    check(len(cases)==4 and len(list(out.glob("*/round-*.npz")))==772,"Incomplete queue")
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
