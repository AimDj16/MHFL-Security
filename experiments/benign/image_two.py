"""PC01 E5.7B two-epoch, paired clean C7 matrix."""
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


from image_matrix import (Clients, mapped, qualify, severity, coverage, control,
                          paired, METHODS, GRID)
PIN="0c7cfe63120ea80a20d1f526456669f4f41a8b6ea18fcb6f33e252f551eeb568"
SETTINGS={"fashion-mnist":"B256E2","cifar10":"B64E2"}
GRID.update(B256E2=(256,2), B64E2=(64,2))


def trajectory(out,source,name,mode,method,seed,data,owner,allocation,widths,env):
    replay=mode=="HOMO"
    limit=3 if replay else ROUNDS
    setting=SETTINGS[name]
    baseline = f"{name}-{seed}-HOMO-E2"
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
    if mode in ("HM","HOMO"):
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
            if r==0 or replay:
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
                norms={w:np.sqrt(sum(np.square(a,dtype=float).sum() for a in params.values())) for w,params in bases.items()}
                for i,(v,loss) in rows.items():
                    delta = np.concatenate([(v[k]-bases[widths[i]][k]).ravel() for k in v]).astype(float)
                    norm = np.sqrt(np.square(delta).sum())
                    check(np.isfinite(norm),"Nonfinite client")
                    clients.append(dict(client=i,n=len(ids[i]),width=widths[i],loss=loss,relative=norm/(norms[widths[i]]+1e-12),l2=norm,rms=norm/np.sqrt(delta.size)))
                    payload += sum(a.nbytes for a in v.values())
                tick = perf_counter()
                state = aggregate({i:a[0] for i,a in rows.items()},list(map(len,ids)))
                agg = perf_counter()-tick
                del rows,aggregate
            primary,alt,pred = f.evaluate(master,state,x,cal,dev,truth,flags)
            if r==0 or replay:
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


def check_environment(prior,current):
    check(prior["host"]=="STU-CZC623738D" and current["host"]=="STU-CZC6237384",
          "Expected PC02 evidence and PC01 execution")
    for k,v in current.items():
        if k!="host":
            check(prior[k]==v,"Environment mismatch "+k)


def verify_replays(out,source,verified,parts,env):
    # Keep replay artefacts distinct from the 20 experimental trajectories.
    folder=out/"verification"
    folder.mkdir(exist_ok=True)
    evidence=[]
    for name,(train,dev) in verified.items():
        data=(torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
              torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
        for seed in SEEDS:
            owner,sha=parts[name,seed][0][None]
            key=f"{name}-{seed}-HOMO-E2"
            history=trajectory(folder,source,name,"HOMO","FedAvg",seed,data,owner,sha,[64]*30,env)
            check([row["round"] for row in history]==[0,1,2,3],"Incomplete replay")
            evidence.append(dict(reference=key,rounds=[0,1,2,3],allocation=sha,
                parameters_exact=True,predictions_exact=True,confusions_exact=True))
            print("PC01 vs PC02 EXACT PASS",key,"R0-R3",flush=True)
        del data
    check(len(evidence)==4,"Missing reference")
    save(folder/"replay.json",dict(reference_sha256=PIN,source_host=env["reference_host"],
                                    execution_host=env["host"],checks=evidence))


def main():
    parser=argparse.ArgumentParser()
    for k in ("out","repo","root","source"):
        parser.add_argument("--"+k,type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    args=parser.parse_args()
    out=args.out.resolve()
    archive=Path(str(out)+".zip")
    check(not archive.exists() and digest(args.source)==PIN,"Archive or pin mismatch")
    check(f.git(args.repo,"rev-parse","HEAD")==f.DH and not f.git(args.repo,"status","--porcelain","--untracked-files=no"),"DataHub checkout")
    folder,doc=f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1,"GPU 0 required")
    here=Path(__file__).resolve().parent
    cases,refs,parts={},{},{}
    with ZipFile(args.source) as source:
        prior=json.loads(source.read("run.json"))

        current=dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
            cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
            host=platform.node(),gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK)
        check_environment(prior,current)
        check(prior["commit"]=="4071af7d20c933b2e21ad1599ea23970a677b5ab" and prior["rounds"]==192 and prior["epochs"]==[2,5] and prior["batch"]=={"fashion-mnist":256,"cifar10":64},"Provenance")
        env=dict(current,commit=f.git(here,"rev-parse","HEAD"),rounds=192,alpha=.1,widths=[16,32,64],
                 controls=[PIN],reference_host=prior["host"],replay_rounds=3,reserved_test_accessed=False,settings=SETTINGS,
                 batch={"fashion-mnist":256,"cifar10":64},epochs=2,optimiser=prior["optimiser"],
                 bn=prior["bn"],lr_schedule=prior["lr_schedule"],
                 code={n:digest(here/(n+".py")) for n in [*prior["code"],"image_two"]})
        if args.resume:
            check(read(out/"run.json")==env,"Resume context changed")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",env)
        save(out/"handoff.json",doc)
        verified={}
        audits,structure=[],[]
        for name in SETTINGS:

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
                key=f"{name}-{seed}-HOMO-E2"
                mark=json.loads(source.read(key+"/allocation.json"))
                check(mark["allocation"]==owners[None][1] and np.array_equal(mark["owner"],owners[None][0]),"Unmatched IID")
                refs[name,seed]=control(source,key)
                print("E5.7B",name,seed,refs[name,seed],flush=True)
            x=torch.tensor(train[0][:1],device="cuda")
            state=f.parameters(f.network(x,64)[0])
            for top in (48,64):
                for method in METHODS:
                    audit=coverage(name,state,method,top)
                    structure.extend(audit)
                    missing=sum(row["uncovered"] for row in audit)
                    print("E5.7B",name,method,top,"uncovered",missing,flush=True)
                    check(top!=64 or missing==0,"Uncovered parameters")
        write(out/"severity.csv",audits)
        write(out/"coverage.csv",structure)
        save(out/"controls.json",{f"{d}-{s}":v for (d,s),v in refs.items()})
        verify_replays(out,source,verified,parts,env)
        queue=[("HS","FedAvg")]+[(mode,method) for mode in ("HM","HSM") for method in METHODS]
        for name in SETTINGS:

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
    check(len(list((out/"verification").glob("*/round-*.npz")))==16,"Incomplete replay evidence")
    check(len(paired(out,cases,refs))==16 and len(list(out.glob("*/round-*.npz")))==3860,"Incomplete matrix")
    check(digest(args.source)==PIN and f.handoff(args.root)[1]==doc,"Source changed")
    updates=[]
    for key,h in cases.items():
        for end in range(32,193,32):
            groups={}
            for row in h[end-31:end+1]:
                check(row["epochs"]==2,"Unexpected epoch count")
                for c in row["clients"]:
                    groups.setdefault(c["width"],[]).append(c)
            for width,group in groups.items():
                updates.append(dict(experiment=key,end=end,width=width,
                    **{metric:np.mean([c[metric] for c in group]) for metric in ("l2","rms","relative")}))
    write(out/"updates.csv",updates)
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

