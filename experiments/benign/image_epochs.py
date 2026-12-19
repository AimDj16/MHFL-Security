"""E5.6 clean PC02 local epoch sensitivity at a fixed 192-round budget."""
import argparse
import hashlib
import io
import json
import os
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import image_fl as f
from image_fl import check, digest, encode, read, save, write, monitor

from image_homo import (lr, checkpoint, report, compare_prefix,
                        SEEDS, KEEP, ROUNDS)

PIN = "f40817f8e852b47c4a5515b0447e467356d9a58032ef6e3d8d81586afc1969fd"
BASE = "7468cd30db8a4a16a7c3af9b40a76dbf48ce6f70"




from image_matrix import Clients, qualify, mapped, GRID, SETTINGS, CIFAR

# Reuse the E5.5 independent client streams and optimiser, extending the grid
# only in this standalone process. Epoch zero remains paired with the baseline.
for batch in (64,256):
    for epochs in (1,2,5):
        GRID[f"B{batch}E{epochs}"]=(batch,epochs)


def trajectory(out,source,name,seed,data,owner,allocation,epochs,env):
    method="FedAvg"
    widths=[64]*30
    setting=f"B{env['batch'][name]}E{epochs}"
    limit=3 if epochs==1 else ROUNDS
    baseline = f"{name}-{seed}-HOMO"+("-O2" if name=="cifar10" else "")
    key = f"{name}-{seed}-HOMO-E{epochs}"
    folder = out/key
    folder.mkdir(exist_ok=True)
    x,y,dev,truth,flags = data
    ids = [np.flatnonzero(owner==i) for i in range(30)]
    master = f.network(x,64,seed=seed)[0]
    state = f.parameters(master)
    mark = json.loads(source.read(baseline+"/allocation.json"))
    cal = np.random.default_rng([seed,817]).permutation(len(x))[:1024]
    check(mark["calibration_positions"]==cal.tolist(),"Calibration drift")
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
    check(len(files)<=limit+1,"Unexpected checkpoint")
    for r,p in enumerate(files):
        check(p.name==f"round-{r:03}.npz","Missing round")
        with np.load(p,allow_pickle=False) as z:
            row = json.loads(str(z["record"]))
            check(row["context"]==context and row["round"]==r,"Changed context")
            if r in KEEP or r==len(files)-1:
                state = {k:z[k] for k in state}
            if r==0 or epochs==1:
                compare_prefix(source,baseline,r,state,z["prediction"],(row["primary"],row["without_flags"]))
        history.append(row)
    if len(files)==limit+1:
        return history
    engines={w:Clients(x,y,ids,seed,bases[w],policy[str(w)]["lanes"],g) for w,g in groups.items()}
    with monitor(folder,"training",save):
        for r in range(len(files),limit+1):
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
                base_norm=np.sqrt(sum(np.square(a,dtype=float).sum() for a in bases[64].values()))+1e-12
                for i,(v,loss) in rows.items():
                    delta = np.concatenate([(v[k]-bases[widths[i]][k]).ravel() for k in v]).astype(float)
                    norm = np.sqrt(np.square(delta).sum())
                    check(np.isfinite(norm),"Nonfinite client")
                    clients.append(dict(client=i,n=len(ids[i]),width=widths[i],loss=loss,relative=norm/base_norm,l2=norm,rms=norm/np.sqrt(delta.size)))
                    payload += sum(a.nbytes for a in v.values())
                tick = perf_counter()
                state = aggregate({i:a[0] for i,a in rows.items()},list(map(len,ids)))
                agg = perf_counter()-tick
                del rows,aggregate
            primary,alt,pred = f.evaluate(master,state,x,cal,dev,truth,flags)
            if r==0 or epochs==1:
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



def summaries(out,cases,controls):
    rows=[]
    for (name,seed),hist in controls.items():
        for scope in ("primary","without_flags"):
            def metrics(h):
                block=h[-32:]
                check([r["round"] for r in block]==list(range(161,193)),"Window")
                series=[r[scope]["macro_f1"] for r in block]
                return dict(macro_f1=np.mean(series),accuracy=np.mean([r[scope]["accuracy"] for r in block]),
                            sd32=np.std(series),worst_f1=np.mean([r[scope]["per_class"]["f1"] for r in block],axis=0).min())
            ref=metrics(hist)
            for e in (1,2,5):
                key=f"{name}-{seed}-HOMO-E{e}"
                if e!=1 and key not in cases:
                    continue
                v=ref if e==1 else metrics(cases[key])
                rows.append(dict(dataset=name,seed=seed,epochs=e,scope=scope,**v,
                    f1_gain_pp=100*(v["macro_f1"]-ref["macro_f1"]),
                    accuracy_gain_pp=100*(v["accuracy"]-ref["accuracy"])))
    write(out/"comparison.csv",rows)
    updates=[]
    for key,h in cases.items():
        for r in h[1:]:
            clients=r["clients"]
            updates.append(dict(experiment=key,round=r["round"],
                **{k:np.mean([v[k] for v in clients]) for k in ("loss","l2","rms","relative")}))
    write(out/"updates.csv",updates)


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
            if k=="host":
                check(prior[k]==tuned[k]=="STU-CZC6237384" and v=="STU-CZC623738D","Unexpected workstation")
                continue
            check(prior[k]==tuned[k]==v,"Environment mismatch "+k)
        check(prior["commit"]==BASE and tuned["source_sha256"]==PIN and tuned["grid"]["O2"]==[64,1],"Provenance")
        env=dict(current,commit=f.git(here,"rev-parse","HEAD"),rounds=192,mode='HOMO',widths=[64],reference_host=prior['host'],
                 controls=[PIN,CIFAR],reserved_test_accessed=False,settings=SETTINGS,
                 batch={"fashion-mnist":256,"cifar10":64},epochs=[2,5],replay_rounds=3,optimiser=prior["optimiser"],
                 bn=prior["bn"],lr_schedule=prior["lr_schedule"],
                 code={n:digest(here/(n+".py")) for n in [*prior["code"],"image_homo","image_matrix","image_epochs"]})
        if args.resume:
            check(read(out/"run.json")==env,"Resume context changed")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",env)
        save(out/"handoff.json",doc)
        verified={}

        for name in SETTINGS:
            source=original if name=="fashion-mnist" else optim
            train,dev,spec=f.dataset(folder,doc,args.root,name)
            check(spec==json.loads(source.read(name+"-adapter.json")),"Adapter mismatch")
            save(out/(name+"-adapter.json"),spec)
            verified[name]=train,dev
            for seed in SEEDS:
                owner=f.assignment(train[1],seed,False,.5)[0]
                allocation=hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
                parts[name,seed]=owner,allocation
                key=f"{name}-{seed}-HOMO"+("-O2" if name=="cifar10" else "")
                refs[name,seed]=[]
                for r in range(161,193):
                    with np.load(io.BytesIO(source.read(f"{key}/round-{r:03}.npz")),allow_pickle=False) as z:
                        refs[name,seed].append(json.loads(str(z["record"])))
        # No full trajectory starts until every PC01 prefix has matched.
        for epochs in (1,2,5):
            for name,(train,dev) in verified.items():
                source=original if name=="fashion-mnist" else optim
                data=(torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
                      torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
                for seed in SEEDS:
                    key=f"{name}-{seed}-HOMO-E{epochs}"
                    print("Replay" if epochs==1 else f"Starting {len(cases)+1}/8",key,flush=True)
                    h=trajectory(out,source,name,seed,data,*parts[name,seed],epochs,env)
                    if epochs==1:
                        print("Exact PC01 prefix PASS",key,flush=True)
                    else:
                        cases[key]=h
                        report(out,cases)
                        summaries(out,cases,refs)
                del data
    check(len(cases)==8 and len(list(out.glob("*/round-*.npz")))==1560,"Incomplete queue")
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

