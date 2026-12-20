"""E6.0E: read-only clean tabular checkpoint replay and delivered-model evidence."""
import hashlib
import io
import json
import platform
import subprocess
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import numpy as np
import torch
import client_matrix as a
from client_matrix import check,h,m,opt,save
from homo_clean import scores,encode
from torch_device import cross_entropy

TIERS=("small","medium","large")
MULTI=("ClusterFedAvg","FedDF","DCFL-S4","DCFL-S4-F1")
HUB="68c2e00c77dadef4e2d3b340f986bbae2fd14bee"


def local(cm,counts):
    support=cm.sum(1)
    check(np.all(support>0) and np.all(counts.sum(1)>0),"No class or client support")
    q=cm/support[:,None]
    p=counts/counts.sum(1,keepdims=True)
    tp=p*q.diagonal()
    den=p+p@q
    f=np.divide(2*tp,den,out=np.zeros_like(tp),where=den>0)
    return np.column_stack([tp.sum(1),(p*f).sum(1),
                            (f*(p>0)).sum(1)/(p>0).sum(1)])


def dispatch(method,state,widths,r):
    """Checkpoint r supplies dispatch r+1. Cross-check explicit masks with FedAggHub."""
    _,bases,_=m.planner(method)(state,r+1,widths)
    layers=sorted((k[:-7] for k in state if k.endswith(".weight")),key=int)
    masks={}
    for w,sub in bases.items():
        prev=np.arange(state["0.weight"].shape[1])
        axes=[]
        for k in layers:
            key=k+".weight"
            n=len(state[key])
            size=len(sub[key])
            offset=r if method=="FedRolex" and k!=layers[-1] else 0
            units=(np.arange(size)+offset)%n
            check(np.array_equal(sub[key],state[key][np.ix_(units,prev)]) and
                  np.array_equal(sub[k+".bias"],state[k+".bias"][units]),"Incorrect dispatch")
            axes.append(units.tolist())
            prev=units
        masks[str(w)]=axes
    return bases,masks


def extract(z,method,widths,r):
    if method in MULTI:
        return {w:{k.split("/",1)[1]:z[k] for k in z.files if k.startswith(f"{w}/")}
                for w in sorted(set(widths))},None,{}
    parent={k:z[k] for k in z.files if k.endswith((".weight",".bias"))}
    if method=="FedAvg":
        return {widths[0]:parent},None,{}
    bases,maps=dispatch(method,parent,widths,r)
    return bases,parent,maps


@torch.no_grad()
def infer(model,state,y,truth):
    logits=model.restore(state).eval()(model.dev)
    loss=cross_entropy(logits,truth).item()
    check(np.isfinite(loss),"Nonfinite loss")
    pred=logits.argmax(1).cpu().numpy()
    k=model.k
    cm=np.bincount(k*y+pred,minlength=k*k).reshape(k,k)
    return pred.astype("u1"),dict(loss=loss,**scores(cm))


def readarray(src,key):
    return np.load(io.BytesIO(src.read(key+".npy")),allow_pickle=False)


def dataset(za,zb,zc,d):
    n,count,nd,w,k,_=h.SPEC[d]
    idx=h.select([readarray(za,d+"/"+role) for role in ("clients","kd","validation")],n,count)
    y=readarray(zc,d+"/train_labels").reshape(-1)[idx].astype("i8")
    dev=readarray(zc,d+"/development_features")
    labels=readarray(zc,d+"/development_labels").reshape(-1).astype("i8")
    source=readarray(zc,d+"/development_source_ids")
    check(dev.shape==(nd,w) and len(labels)==len(source)==nd and np.unique(source).size==nd,"Development rows")
    return y,dev,labels,source


def replay(out,z,key,mark,data,owner,device):
    folder=out/key
    folder.mkdir()
    train,dev,y,_=data
    method=mark.get("method","FedAvg")
    rounds=mark["rounds"]
    k=len(mark["classes"])
    hidden=m.ARCH[mark["architecture"]]
    widths=mark.get("widths",[hidden[0]]*30)
    ws=sorted(set(widths))
    check(method in (*MULTI,*m.METHODS,"FedAvg") and
          widths==([hidden[0]]*30 if method=="FedAvg" else m.widths_for(hidden,mark["seed"])),"Tier drift")
    check(owner.shape==train.shape and hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()==mark["allocation"],"Ownership")
    counts=np.bincount(owner*k+train,minlength=30*k).reshape(30,k)
    sizes=counts.sum(1)
    tier=np.searchsorted(ws,widths)
    weighted=method not in m.METHODS
    weights=[float(sizes[i]/sizes[tier==tier[i]].sum()) for i in range(30)] if weighted else None
    save(folder/"population.json",dict(counts=counts,widths=widths,classes=mark["classes"],
          client_weights=weights,rule="within source before KD" if weighted else "reciprocal active contributors per coordinate"))
    model=m.TierMLP(dev[:1],dev,y,mark["seed"],device)
    model.k,model.hidden=k,hidden
    truth=torch.tensor(y,device=device)
    outputs=TIERS if len(ws)==3 else ("shared",)
    parent=method in m.METHODS
    order=outputs+(("parent",) if parent else ())
    predictions=np.empty((rounds+1,len(order),len(y)),dtype="u1")
    estimates=np.empty((rounds+1,30,3))
    np.save(folder/"owner.npy",owner,allow_pickle=False)
    utilities=[]
    exposure={}
    def accumulate(maps):
        # Each tier covers a nested set of coordinates for these width profiles.
        for w,axes in maps.items():
            for j,axis in enumerate(axes):
                n=hidden[j] if j<len(hidden) else k
                counter=exposure.setdefault(f"{w}/layer{j}/bias",np.zeros(n,dtype="i4"))
                counter[axis]+=1
                if j:
                    pair=exposure.setdefault(f"{w}/layer{j}/weight",np.zeros((n,hidden[j-1]),dtype="i4"))
                    pair[np.ix_(axis,axes[j-1])]+=1

    context=None
    with (folder/"rounds.jsonl").open("x") as log:
        for r in range(rounds+1):
            with np.load(io.BytesIO(z.read(f"{key}/round-{r:03}.npz")),allow_pickle=False) as ck:
                rec=json.loads(str(ck["record"]))
                bases,original,maps=extract(ck,method,widths,r)
            if not r:
                context=rec["context"]
            check(rec["context"]==context and rec["round"]==r and len(rec["clients"])==(30 if r else 0),"Round identity")
            if maps and r<rounds:
                accumulate(maps)
            states=[bases[w] for w in ws]+([original] if parent else [])
            metrics={}
            for j,(label,state) in enumerate(zip(order,states,strict=True)):
                pred,v=infer(model,state,y,truth)
                predictions[r,j]=pred
                metrics[label]=v
                if label in ("shared","parent") or method in MULTI:
                    ref=rec if label in ("shared","parent") else rec["tiers"][label]
                    check(np.array_equal(v["confusion"],ref["confusion"]),f"Confusion drift {key} {r} {label}")
                if label!="parent":
                    estimates[r,tier==j]=local(v["confusion"],counts[tier==j])
            payload=0
            for i,c in enumerate(rec["clients"]):
                check(c.get("id",c.get("client"))==i and c.get("samples",c.get("n"))==sizes[i]
                      and c["width"]==widths[i],"Client identity")
                dim=sum(t.size for t in bases[widths[i]].values())
                payload+=sum(t.nbytes for t in bases[widths[i]].values())
                c["rms"]=c["l2"]/np.sqrt(dim)
            check(rec.get("upload_bytes",payload)==rec.get("download_bytes",payload)==payload,"Payload mismatch")
            u=np.mean([metrics[outputs[i]]["macro_f1"] for i in tier])
            utilities.append(u)
            print(encode(dict(round=r,dispatch=r+1,axes=maps,metrics=metrics,clients=rec["clients"],
                              model_bytes_each_way=payload,common_macro_f1=u,server=rec.get("server"))),file=log)
    np.save(folder/"predictions.npy",predictions,allow_pickle=False)
    if exposure:
        np.savez(folder/"exposure.npz",**exposure)
    stored=np.load(folder/"predictions.npy",mmap_mode="r",allow_pickle=False)
    with (folder/"rounds.jsonl").open() as log:
        for r,line in enumerate(log):
            row=json.loads(line)
            for j,label in enumerate(order):
                cm=np.bincount(y*k+stored[r,j],minlength=k*k).reshape(k,k)
                check(np.array_equal(cm,row["metrics"][label]["confusion"]),"Prediction readback")
    np.save(folder/"local.npy",estimates,allow_pickle=False)
    last=min(rounds,32)
    return dict(experiment=key,method=method,seed=mark["seed"],condition="HOMO" if mark["mode"]=="IID" else mark["mode"],
                rounds=rounds,window=last,common_macro_f1=np.mean(utilities[-last:]),
                local_accuracy=estimates[-last:,:,0].mean(),model_order=",".join(order))


def expected(name):
    if name==a.HOMO:
        return {f"{d}-{s}-IID-{m.POLICY[d]}" for d in h.SPEC for s in m.SEEDS}
    if name.startswith("E60D3A-IDS-"):
        return {f"{d}-{s}-{mode}-{m.POLICY[d] if mode=='HS' else rule}"
                for d in h.SPEC for s in m.SEEDS for mode,rule in a.MODES}
    check(name.startswith(("E60D3B-Pilot","E60D3B-Full")),"Unexpected source")
    rules=MULTI[3:] if "F1-" in name else MULTI[:3]
    return {f"{d}-{s}-{mode}-{rule}" for d in h.SPEC for s in m.SEEDS
            for mode in ("HM","HSM") for rule in rules}


def main():
    import sys
    from contextlib import ExitStack
    out=Path(sys.argv[1]).resolve()
    root=out.parent
    paths=[Path(p).resolve() for p in sys.argv[2:]]
    check(paths and len(set(paths))==len(paths),"Supply distinct archives")
    opt.configure_device("cuda")
    a.verify(root)
    check(m.fedagghub.__version__=="0.1.0.dev9","Expected isolated dev9")
    out.mkdir()
    rows=[]
    index={}
    with ExitStack() as stack:
        za,zb,zc=[stack.enter_context(ZipFile(root/n)) for n in list(h.PINS)[:3]]
        archives=[]
        for p in paths:
            sha=opt.digest(p)
            check(sha==(a.PIN if p.name==a.HOMO else Path(str(p)+".sha256").read_text().split()[0].lower()),"Source checksum")
            z=stack.enter_context(ZipFile(p))
            keys=expected(p.name)
            check(len(set(z.namelist()))==len(z.namelist()) and
                  {n.split('/')[0] for n in z.namelist() if n.endswith('/manifest.json')}==keys,"Trajectory set")
            run=json.loads(z.read("run.json"))
            rounds=3 if p.name.startswith("E60D3B-Pilot") else 192
            check(run["inputs"]==h.PINS and run["rounds"]==rounds and
                  run["torch"]==str(torch.__version__) and run["numpy"]==np.__version__
                  and run["gpu"]==torch.cuda.get_device_name(0),"Source environment")
            check(run["commit"]==("6ed1f67a2d6037ec0bd8f57a10ed8482e3faccf8" if p.name==a.HOMO
                  else "2515bfc8c3b105fb160ff1ac97e0335a08eefbe3" if p.name.startswith("E60D3A-") else HUB),
                  "Source commit mismatch")
            check(sum(n.endswith(".npz") for n in z.namelist())==len(keys)*(rounds+1),"Checkpoint count")
            if p.name.startswith("E60D3B"):
                check(run["commit"]==HUB,"Unexpected tier runner")
            index[p.name]=dict(sha256=sha,run=run,telemetry=[n for n in z.namelist() if n.startswith("gpu-")])
            for name in index[p.name]["telemetry"]:
                check(Path(name).name==name,"Unexpected telemetry path")
                dest=out/p.stem/"telemetry"
                dest.mkdir(parents=True,exist_ok=True)
                (dest/name).write_bytes(z.read(name))
            archives.append((p,z,keys,rounds))
        for d in h.SPEC:
            data=dataset(za,zb,zc,d)
            np.savez(out/(d+".npz"),truth=data[2],source_ids=data[3])
            for p,z,keys,rounds in archives:
                source=out/p.stem
                source.mkdir(exist_ok=True)
                for key in sorted(k for k in keys if k.startswith(d+"-")):
                    mark=json.loads(z.read(key+"/manifest.json"))
                    check(mark["rounds"]==rounds and mark["manifest"]==list(h.PINS.values())[2],"B2 mismatch")
                    policy="IID" if mark["mode"] in ("IID","HM") else "skew"
                    owner=readarray(zb,f"{d}/{mark['seed']}-{policy}")
                    print("Replaying",p.stem,key,flush=True)
                    row=replay(source,z,key,mark,data,owner,"cuda")
                    rows.append(dict(archive=p.name,dataset=d,**row))
                    opt.write(out/"summary.csv",rows)
            del data
    for p in paths:
        check(opt.digest(p)==index[p.name]["sha256"],"Source changed")
    save(out/"index.json",dict(sources=index,inputs=h.PINS,python=platform.python_version(),
         replay_fedagghub=m.fedagghub.__version__,commit=subprocess.check_output(
         ["git","-C",str(Path(__file__).parent),"rev-parse","HEAD"],text=True).strip()))
    files={f.relative_to(out).as_posix():opt.digest(f) for f in out.rglob("*") if f.is_file()}
    dest=Path(str(out)+".zip")
    tmp=Path(str(dest)+".partial")
    with ZipFile(tmp,"x",ZIP_DEFLATED,compresslevel=1) as z:
        for name in files:
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(tmp) as z:
        for name,sha in files.items():
            check(hashlib.sha256(z.read(name)).hexdigest()==sha,"Output verification")
    check(not dest.exists(),"Archive exists")
    tmp.rename(dest)
    sha=opt.digest(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        print(sha,dest.name,file=f)
    print("PASS",len(rows),"trajectories",dest,sha)


if __name__=="__main__":
    main()
