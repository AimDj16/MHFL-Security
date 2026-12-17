"""PC02 E4.7. One local epoch, paired against clean E4 ToN-IoT evidence."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import fedagghub
import freeze_ids as f
import ids_matrix as m
import optimise as opt
from ids_matrix import check, read, save, write, digest, encode

D = "ton-iot"
PINS = f.INPUTS + [("E46-IDS-20261217-085044-709406.zip",
                    "737a6f81148ed2e0c368b5dc6d8a96c8073f9de86c49219f1c1e9a9d16e02b46")]
PAIRS = [("HOMO","FedAvg"),("HS","FedAvg")] + [
    (mode,t) for mode in ("HM","HSM") for t in m.METHODS]


@contextmanager
def one_epoch():
    # Scope the policy override to this single-process queue. Never edit E4.4.
    old = m.POLICY[D]
    m.POLICY[D] = "base"
    try:
        yield
    finally:
        m.POLICY[D] = old


def tag(seed,mode,method,epochs):
    if method=="FedAvg":
        return f"{D}-{seed}-{'IID' if mode=='HOMO' else mode}-{'base' if epochs==1 else 'epochs5'}"
    return f"{D}-{seed}-{mode}-{method}"


def verify(root):
    for name,pin in PINS:
        check(digest(root/name)==pin,"Previous evidence mismatch "+name)
        print("Verified",name,flush=True)


def matched(a,b,name):
    for k in ("initial","classes","allocation","architecture","manifest","seed","train",
              "development","mode","rounds","python","torch","numpy","fedagghub","gpu",
              "widths","hidden","method","step"):
        check(a.get(k)==b.get(k),name+" mismatch "+k)
    check(a["settings"]==["SGD",.05,1,128] and b["settings"]==["SGD",.05,5,128]
          and a["architecture"]=="A4",name+" wrong training policy")


def queue(out,data,env):
    names=[]
    with one_epoch():
        for seed in m.SEEDS:
            for mode,method in PAIRS[1:]:
                name=tag(seed,mode,method,1)
                print("Starting",len(names)+1,"of 10",name,flush=True)
                if mode=="HS":
                    opt.run_one(out,data,D,seed,"base",mode,env,None)
                else:
                    m.run_one(out,data,D,seed,mode,method,env,None)
                names.append(name)
    return names


def reference(z,name):
    return [json.loads(z.read(name+"/"+key+".json")) for key in
            ("manifest","qualification","history")]


def distributions(rows,key,table):
    for start in range(1,193,32):
        groups={}
        for r in rows[start:start+32]:
            for c in r["clients"]:
                groups.setdefault(c["width"],[]).append(c)
        for width,clients in sorted(groups.items()):
            result=dict(**key,start=start,end=start+31,width=width,observations=len(clients))
            for metric in ("l2","rms","relative"):
                values=np.asarray([c[metric] for c in clients])
                check(np.isfinite(values).all(),"Nonfinite update")
                result[metric+"_mean"]=float(values.mean())
                for p,x in zip((5,50,95),np.percentile(values,[5,50,95])):
                    result[f"{metric}_p{p}"]=float(x)
            table.append(result)


class LocalLogs:
    def __init__(self,out):
        self.out=out

    def namelist(self):
        return [p.name for p in self.out.glob("gpu-*.json")]

    def read(self,name):
        return (self.out/name).read_bytes()


def compare(out,optim,matrix):
    tables={k:[] for k in ("comparison","epoch_metrics","class_pairs","updates","cost","epoch_windows")}
    for seed in m.SEEDS:
        for mode,method in PAIRS:
            ref=optim if method=="FedAvg" else matrix
            old=tag(seed,mode,method,5)
            name=tag(seed,mode,method,1)
            five=reference(ref,old)
            one=reference(optim,name) if mode=="HOMO" else [
                read(out/name/(key+".json")) for key in ("manifest","qualification","history")]
            matched(one[0],five[0],name)
            key=dict(seed=seed,mode=mode,method=method)
            scores=[]
            detail=[]
            for epochs,(mark,q,h),logs,experiment in (
                (1,one,optim if mode=="HOMO" else LocalLogs(out),name),(5,five,ref,old)):
                ctx=hashlib.sha256(encode([mark,q["replay"]]).encode()).hexdigest()
                f.check_history(h,192,ctx,mark.get("widths",[128]*30),experiment)
                check(h[0]["confusion"]==five[2][0]["confusion"],"Initial predictions "+experiment)
                k=dict(**key,epochs=epochs)
                for end in range(32,193,32):
                    row,classes=f.summarise(h,mark["classes"],k,end-31,end)
                    tables["epoch_windows"].append(row)
                scores.append(row)
                detail.append(classes)
                tables["epoch_metrics"].append(row)
                cost=f.cost(logs,experiment,k,h[1:],"training")
                check(cost["steps"]==224640*epochs,"Wrong optimiser step count "+name)
                tables["cost"].append(cost)
                distributions(h,k,tables["updates"])
            a,b=scores
            tables["comparison"].append(dict(**key,F1_E1=a["macro_f1"],F1_E5=b["macro_f1"],
                E1_minus_E5_pp=100*(a["macro_f1"]-b["macro_f1"]),accuracy_E1=a["accuracy"],
                worst_E1=a["worst_f1"],worst_E5=b["worst_f1"],sd32_E1=a["sd32"]))
            for a,b in zip(*detail,strict=True):
                record=dict(**key,label=a["label"],support=a["support"])
                for field in f.CLASS:
                    record[field+"_E1"]=a[field]
                    record[field+"_E5"]=b[field]
                    record[field+"_delta_pp"]=100*(a[field]-b[field])
                tables["class_pairs"].append(record)
    check(len(tables["comparison"])==12 and len(tables["class_pairs"])==120,"Incomplete comparisons")
    for key,rows in tables.items():
        write(out/(key+".csv"),rows)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("output",type=Path)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--resume",action="store_true")
    p.add_argument("--preflight",action="store_true")
    args=p.parse_args()
    out=args.output.resolve()
    root=args.source.resolve().parent
    archive=out.with_suffix(".zip")
    check(out.parent==root and out.name.startswith("E47-TON-") and not archive.exists(),"Unsafe output")
    check(args.root.resolve()==Path(r"D:\ResearchData\DataHub").resolve(),"Use local cache")
    verify(root)
    m.configure_device("cuda")
    check(torch.cuda.device_count()==1,"One CUDA GPU required")
    env=dict(device="cuda",gpu=torch.cuda.get_device_name(0),host=platform.node(),
             python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
             fedagghub=fedagghub.__version__,rounds=192,smoke=False)
    with ZipFile(root/PINS[0][0]) as optim, ZipFile(root/PINS[1][0]) as matrix:
        for z in (optim,matrix):
            parent=json.loads(z.read("run.json"))
            for k,v in env.items():
                check(parent[k]==v,"Environment mismatch "+k)
        env.update(sources=dict(PINS),root=str(args.root.resolve()),reserved_test_accessed=False,
                   code={n:digest(Path(__file__).with_name(n+".py")) for n in
                         ("epoch_one","freeze_ids","optimise","ids_matrix","clean_matrix","gpu_clients",
                          "homo_clean","gpu_meter","torch_device","severity","capacity","pilot","convergence")})
        data=m.load(D,args.root,False)
        with one_epoch():
            for seed in m.SEEDS:
                homo=json.loads(optim.read(tag(seed,"HOMO","FedAvg",1)+"/manifest.json"))
                for mode in ("HM","HSM"):
                    model,state,ids,widths,mark,audit=m.setup(data,D,seed,mode,env,None)
                    for method in m.METHODS:
                        name=tag(seed,mode,method,5)
                        expected=json.loads(matrix.read(name+"/manifest.json"))
                        matched(dict(mark,method=method,step=int(method=="FedRolex")),expected,name)
                    avg="HOMO" if mode=="HM" else "HS"
                    prior=json.loads(optim.read(tag(seed,avg,"FedAvg",5)+"/manifest.json"))
                    matched(homo if avg=="HOMO" else dict(homo,mode="HS",allocation=mark["allocation"]),
                            prior,avg)
                    check(mark["initial"]==homo["initial"] and mark["allocation"]==prior["allocation"],
                          "FedAvg pairing")
                    print("Matched",seed,mode,mark["allocation"])
                    del model
        if args.preflight:
            return
        if args.resume:
            check(read(out/"run.json")==env,"Changed resume context")
        else:
            out.mkdir(exist_ok=False)
            save(out/"run.json",env)
        names=queue(out,data,env)
        check(len(list(out.glob("*/round-*.npz")))==1930,"Checkpoint count")
        m.analyse(out,names,"training")
        compare(out,optim,matrix)
    verify(root)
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
    print("PASS 10 new, 2 reused, 12 paired",archive,digest(archive))


if __name__=="__main__":
    main()
