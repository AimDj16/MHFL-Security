"""E4.4 clean matched HM / HSM qualification and training on PC02."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import os
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
from torch import nn
import fedagghub
from fedagghub.core import ArchitectureRelation,Assignment,Contribution,ModelSpec,ModelState,RoundPlan
from fedagghub.heterofl import HeteroFL, Layer
from fedagghub.fedrolex import FedRolex
from clean_matrix import BACKEND,fit,train,summary
from gpu_clients import differences
from optimise import MLP,MODELS,POLICIES
from capacity import ARCH
from convergence import analyse,read,write
from gpu_meter import monitor
from homo_clean import check,encode,save,measure,load,partition
from severity import digest,allocate_alpha
from torch_device import configure_device,arrays

PIN="7b75bc93c10def188dc93668b06cea09bf0657ba66fdf1e0333f717898c705f0"
POLICY={"ton-iot":"epochs5","5g-nidd":"base"}
METHODS=("HeteroFL","FedRolex")
SEEDS=(42,211)


class TierMLP(MLP):
    def net(self,width):
        check(width in (self.hidden[0]//4,self.hidden[0]//2,self.hidden[0]),"Tier")
        layers=[]
        incoming=self.x.shape[1]
        for full in self.hidden:
            outgoing=width*full//self.hidden[0]
            layers.extend([nn.Linear(incoming,outgoing),nn.ReLU()])
            incoming=outgoing
        return nn.Sequential(*layers,nn.Linear(incoming,self.k))


def widths_for(hidden,seed):
    return np.random.default_rng([seed,90]).permutation(
        np.repeat([hidden[0]//4,hidden[0]//2,hidden[0]],10)).tolist()


def planner(method):
    check(method in METHODS,"Unknown method")
    def prepare(state,r,widths):
        # r=1 uses offset zero, matching the original clean matrix.
        offset=r-1 if method=="FedRolex" else 0
        layers=tuple(Layer(k+".weight",(k+".bias",)) for k in
                     sorted([k.split(".")[0] for k in state if k.endswith(".weight")],key=int))
        spec=ModelSpec("P","mlp",r-1,tuple(BACKEND.describe(state)))
        parent=ModelState(spec,state)
        plan=RoundPlan(str(r-1),r-1,ArchitectureRelation.STRUCTURALLY_RELATED,
                       tuple(Assignment(str(i),spec) for i in range(30)))
        groups={}
        for i,w in enumerate(widths):
            groups.setdefault(w,[]).append(i)
        full=len(state["0.bias"])
        check(sorted(groups)==[full//4,full//2,full] and all(len(v)==10 for v in groups.values()),"Tier counts")
        rates={str(i):w/full for i,w in enumerate(widths)}
        strategy=(FedRolex.prepare(plan,layers,rates,convention="paper",step=1)
                  if method=="FedRolex" else HeteroFL.prepare(plan,layers,rates))
        bases={w:strategy.extract(parent,str(v[0]),backend=BACKEND) for w,v in groups.items()}
        expected={}
        for w in groups:
            previous=tuple(range(state["0.weight"].shape[1]))
            axes={}
            for layer in layers:
                n=len(state[layer.weight])
                units=(tuple(range(n)) if layer==layers[-1] else
                       tuple((offset+i)%n for i in range(n*w//full)))
                axes[layer.weight]=(units,previous)
                axes[layer.vectors[0]]=(units,)
                previous=units
            expected[w]=axes
        for client in strategy.mapped.clients:
            w=widths[int(client.client_id)]
            check({v.name:v.axes for v in client.fields}==expected[w],"Layer map mismatch")
        def aggregate(rows,ids):
            check([v[0] for v in rows]==list(range(30)),"Missing contribution")
            updates=[Contribution(str(r-1),r-1,plan.assignments[i],len(ids[i]),a)
                     for i,_,_,a,_ in rows]
            result=strategy.aggregate(parent,updates,backend=BACKEND).result
            check(result.total_samples==sum(map(len,ids)),"Sample count")
            return result.models[0].state
        return groups,bases,aggregate
    return prepare


def qualify(m,state,ids,y,seed,widths,prepare):
    failed=set()
    refs=[]
    audit=[]
    for r in range(1,4):
        plan=prepare(state,r,widths)
        ref=fit(m,ids,y,seed,r,plan,serial=True)
        trial=fit(m,ids,y,seed,r,plan)
        errors,diff=differences(ref,trial)
        failed.update(errors)
        audit.append(dict(round=r,raw=errors,max_abs=diff))
        refs.append((plan,ref))
        state=plan[2](ref,ids)
    for r,(plan,ref) in enumerate(refs,1):
        tested=fit(m,ids,y,seed,r,plan,failed)
        errors,diff=differences(ref,tested)
        check(not errors,"Sequential replay mismatch")
        audit[r-1]["corrected_max_abs"]=diff
    return dict(replay=sorted(failed),audit=audit)


def setup(data,d,seed,mode,env,source):
    x,y,dev,labels,groups,names,pin=data
    arch,key=MODELS[d],POLICY[d]
    m=TierMLP(x,dev,labels,seed,env["device"])
    m.k,m.hidden=len(names),ARCH[arch]
    m.set_policy(key)
    state=arrays(m.net(m.hidden[0]))
    init=hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest()
    if mode=="HM":
        ids,audit=partition(y,groups,seed,len(names))
        owner=np.full(len(y),-1,dtype="<i4")
        for i,a in enumerate(ids):
            owner[a]=i
    else:
        owner,err,fill=allocate_alpha(y,seed,len(names),.1)
        check(err<=1,"IPF requires review")
        ids=[np.flatnonzero(owner==i) for i in range(30)]
        audit=dict(alpha=.1,residual=fill,ipf_error=err)
    check(owner.min()==0 and owner.max()==29 and np.ptp(list(map(len,ids)))<=1,"Allocation")
    allocation=hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
    widths=widths_for(m.hidden,seed)
    counts=np.bincount(owner*len(names)+y,minlength=30*len(names)).reshape(30,-1)
    audit.update(allocation=allocation,counts=counts,tier_counts=[
        counts[np.array(widths)==w].sum(0) for w in sorted(set(widths))])
    tag=f"{d}-{seed}-{'IID' if mode=='HM' else 'HS'}-{key}"
    mark=dict(**env,mode=mode,classes=names,manifest=pin,initial=init,seed=seed,architecture=arch,
              policy=key,settings=list(POLICIES[key]),allocation=allocation,train=len(y),development=len(labels))
    baseline=None
    if source:
        ref=json.loads(source.read(tag+"/manifest.json"))
        for field in ("classes","manifest","initial","architecture","policy","settings","allocation",
                      "seed","train","development","python","numpy","torch","gpu","fedagghub","rounds"):
            check(ref[field]==mark[field],tag+" mismatch "+field)
        old=json.loads(source.read(tag+"/history.json"))
        check([v["round"] for v in old]==list(range(193)),"Reference rounds")
        initial=measure(m.restore(state),m.dev,torch.tensor(labels,device=m.device),m.k)
        check(np.array_equal(initial["confusion"],old[0]["confusion"]),"Reference round zero")
        baseline=summary(tag,old)["mean32_macro_f1"]
    mark.update(widths=widths,hidden=list(m.hidden),reference=tag,reference_f1=baseline)
    return m,state,ids,widths,mark,audit


def run_one(out,data,d,seed,mode,method,env,source):
    name=f"{d}-{seed}-{mode}-{method}"
    m,state,ids,widths,mark,audit=setup(data,d,seed,mode,env,source)
    mark.update(method=method,step=1 if method=="FedRolex" else 0)
    folder=out/name
    folder.mkdir(exist_ok=True)
    path=folder/"manifest.json"
    if path.exists():
        check(read(path)==mark,"Changed manifest")
    else:
        save(path,mark)
    save(folder/"allocation.json",audit)
    prepare=planner(method)
    cuda=m.device.type=="cuda"
    path=folder/"qualification.json"
    if not path.exists():
        check(not list(folder.glob("round-*.npz")),"Missing qualification")
        with monitor(out,name+"-qualification",save) if cuda else nullcontext():
            result=qualify(m,state,ids,data[1],seed,widths,prepare)
        save(path,result)
    replay=read(path)["replay"]
    print(name,"sequential replay",replay,flush=True)
    context=hashlib.sha256(encode([mark,replay]).encode()).hexdigest()
    rounds=env["rounds"]
    with monitor(out,name+"-training",save) if cuda and not (folder/f"round-{rounds:03}.npz").exists() else nullcontext():
        h=train(folder,m,state,ids,data[1],seed,widths,replay,context,rounds,planner=prepare)
    check(len(h)==rounds+1 and all(len(v["clients"])==30 for v in h[1:]),"Incomplete clients")
    s=summary(name,h)
    f1=np.mean([v["per_class"]["f1"] for v in h[-32:]],axis=0)
    base=mark["reference_f1"]
    return dict(**s,dataset=d,seed=seed,mode=mode,method=method,policy=POLICY[d],architecture=MODELS[d],
                reference=mark["reference"],reference_f1=base,
                delta_pp=None if base is None else 100*(s["mean32_macro_f1"]-base),
                worst_class=mark["classes"][int(f1.argmin())],worst_f1=f1.min(),replayed=len(replay),
                round_seconds=sum(v["round_s"] for v in h),
                payload_MiB=sum(v["upload_bytes"]+v["download_bytes"] for v in h)/2**20)


def paired(out,rows):
    contrasts=[]
    for d in MODELS:
        for seed in SEEDS:
            scores={(v["mode"],v["method"]):v for v in rows if v["dataset"]==d and v["seed"]==seed}
            for mode in ("HM","HSM"):
                a,b=[scores[mode,k] for k in METHODS]
                contrasts.append(dict(dataset=d,seed=seed,mode=mode,
                    heterofl=a["mean32_macro_f1"],fedrolex=b["mean32_macro_f1"],
                    fedrolex_minus_heterofl_pp=100*(b["mean32_macro_f1"]-a["mean32_macro_f1"]),
                    matched_fedavg=a["reference_f1"]))
    write(out/"paired.csv",contrasts)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("output",type=Path)
    p.add_argument("--root",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--smoke",action="store_true")
    p.add_argument("--resume",action="store_true")
    p.add_argument("--preflight",action="store_true")
    args=p.parse_args()
    device="cpu" if args.smoke else "cuda"
    configure_device(device)
    out=args.output.resolve()
    archive=Path(str(out)+".zip")
    check(not archive.exists(),"Archive already completed")
    if not args.smoke:
        check(torch.cuda.device_count()==1 and os.getenv("CUDA_VISIBLE_DEVICES","0")=="0","GPU 0 required")
        check(args.root and args.root.resolve()==Path(r"D:\ResearchData\DataHub").resolve(),"Local cache only")
        check(args.source and digest(args.source)==PIN and fedagghub.__version__=="0.1.0.dev8","Archive or FedAggHub mismatch")
    env=dict(device=device,host=platform.node(),python=platform.python_version(),torch=str(torch.__version__),
             gpu=torch.cuda.get_device_name(0) if device=="cuda" else None,numpy=np.__version__,
             fedagghub=fedagghub.__version__,rounds=2 if args.smoke else 192,smoke=args.smoke,
             source=None if args.smoke else PIN,root=None if args.smoke else str(args.root.resolve()),
             reserved_test_accessed=False,code={n:digest(Path(__file__).with_name(n+".py")) for n in
              ("ids_matrix","optimise","gpu_clients","clean_matrix","capacity","homo_clean","torch_device","severity","convergence","gpu_meter","pilot")})
    rows=[]
    with ZipFile(args.source) if not args.smoke else nullcontext() as source:
        # Verify both datasets and every baseline before starting the overnight queue.
        datasets={d:load(d,args.root,args.smoke) for d in MODELS}
        for d,data in datasets.items():
            for seed in SEEDS:
                for mode in ("HM","HSM"):
                    m,state,ids,widths,mark,_=setup(data,d,seed,mode,env,source)
                    for method in METHODS:
                        _,bases,_=planner(method)(state,192,widths)
                        for base in bases.values():
                            m.restore(base)
                    print("Verified",d,seed,mode,mark["allocation"],flush=True)
                    del m
        if args.preflight:
            return
        if args.resume:
            check(read(out/"run.json")==env,"Different run context")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",env)
        # Shorter A0 runs first. Complete each method pair before changing allocation.
        for d in reversed(MODELS):
            for mode in ("HM","HSM"):
                for seed in SEEDS:
                    for method in METHODS:
                        print("Starting",len(rows)+1,"of 16",d,seed,mode,method,flush=True)
                        rows.append(run_one(out,datasets[d],d,seed,mode,method,env,source))
                        write(out/"comparison.csv",rows)
    paired(out,rows)
    check(len(list(out.glob("*/round-*.npz")))==16*(env["rounds"]+1),"Checkpoint count")
    if not args.smoke:
        analyse(out,[v["experiment"] for v in rows],"training")
        check(digest(args.source)==PIN,"Previous archive changed")
    files={p.relative_to(out).as_posix():digest(p) for p in out.rglob("*")
           if p.is_file() and p.suffix in (".csv",".json",".npz")}
    tmp=archive.with_suffix(".zip.partial")
    with ZipFile(tmp,"w",ZIP_DEFLATED,compresslevel=1) as z:
        for key in files:
            z.write(out/key,key)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(tmp) as z:
        check(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),"Bad ZIP")
    os.replace(tmp,archive)
    print("PASS",len(rows),archive,digest(archive))


if __name__=="__main__":
    main()
