"""E5.7A. Paired two-epoch IDS qualification on PC02."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import os
import platform
import torch
import fedagghub
import numpy as np

import ids_matrix as m
import optimise as opt
import freeze_ids as f
from epoch_one import distributions, reference, PAIRS, LocalLogs
from ids_matrix import check, read, save, write, digest, encode

PINS=f.INPUTS[:2]
DATA=("5g-nidd","ton-iot")


@contextmanager
def two_epochs():
    previous=m.POLICY.copy()
    try:
        m.POLICY.update(dict.fromkeys(DATA,"epochs2"))
        yield
    finally:
        m.POLICY.update(previous)


def tag(d,s,mode,t,policy="epochs2"):
    suffix=policy if t=="FedAvg" else t
    return f"{d}-{s}-{'IID' if mode=='HOMO' else mode}-{suffix}"


def match(actual,parent):
    for k in ("initial","manifest","classes","architecture","seed","train","development",
              "allocation","mode","widths","hidden","method","step","rounds"):
        check(actual.get(k)==parent.get(k),"Pair mismatch "+k)
    check(actual["settings"]==["SGD",.05,2,128],"E2 policy")


def queue(out,datasets,env):
    names=[]
    with two_epochs():
        for d,data in datasets.items():
            for s in m.SEEDS:
                for mode,t in PAIRS[1:]:
                    name=tag(d,s,mode,t)
                    print("Starting",len(names)+1,"of 20",name,flush=True)
                    if mode=="HS":
                        opt.run_one(out,data,d,s,"epochs2",mode,env,None)
                    else:
                        m.run_one(out,data,d,s,mode,t,env,None)
                    names.append(name)
    return names


def compare(out,optim,matrix):
    tables={k:[] for k in ("comparison","class_pairs","updates","cost","epoch_windows","paired")}
    for d in DATA:
        arch,policy,ref_epochs,full=f.CONFIG[d]
        for s in m.SEEDS:
            by_mode={}
            for mode,t in PAIRS:
                name=tag(d,s,mode,t)
                old=tag(d,s,mode,t,policy)
                ref=optim if t=="FedAvg" else matrix
                parent=reference(ref,old)
                current=reference(optim,name) if mode=="HOMO" else [
                    read(out/name/(key+".json")) for key in ("manifest","qualification","history")]
                match(current[0],parent[0])
                check(parent[0]["settings"]==["SGD",.05,ref_epochs,128] and
                      current[0]["architecture"]==arch,"Reference policy")
                key=dict(dataset=d,seed=s,mode=mode,method=t)
                results=[]
                for e,(mark,q,h),logs,exp in (
                    (2,current,optim if mode=="HOMO" else LocalLogs(out),name),
                    (ref_epochs,parent,ref,old)):
                    ctx=hashlib.sha256(encode([mark,q["replay"]]).encode()).hexdigest()
                    f.check_history(h,192,ctx,mark.get("widths",[full]*30),exp)
                    check(h[0]["confusion"]==parent[2][0]["confusion"],"Initial predictions "+exp)
                    k=dict(**key,epochs=e)
                    for end in range(32,193,32):
                        row,classes=f.summarise(h,mark["classes"],k,end-31,end)
                        tables["epoch_windows"].append(row)
                    results.append((row,classes))
                    cost=f.cost(logs,exp,k,h[1:],"training")
                    check(cost["steps"]==e*(224640 if d=="ton-iot" else 1278720),"Step count "+exp)
                    tables["cost"].append(cost)
                    distributions(h,k,tables["updates"])
                (a,c1),(b,c2)=results
                by_mode[mode,t]=a["macro_f1"]
                tables["comparison"].append(dict(**key,reference_epochs=ref_epochs,
                    E2_F1=a["macro_f1"],ref_F1=b["macro_f1"],delta_pp=100*(a["macro_f1"]-b["macro_f1"]),
                    accuracy=a["accuracy"],worst_F1=a["worst_f1"],worst_label=a["worst_label"],sd32=a["sd32"]))
                for x,y in zip(c1,c2,strict=True):
                    r=dict(**x,reference_epochs=ref_epochs)
                    for field in f.CLASS:
                        r[field+"_ref"]=y[field]
                        r[field+"_delta_pp"]=100*(x[field]-y[field])
                    tables["class_pairs"].append(r)
            homo,hs=by_mode["HOMO","FedAvg"],by_mode["HS","FedAvg"]
            for t in m.METHODS:
                hm,hsm=by_mode["HM",t],by_mode["HSM",t]
                tables["paired"].append(dict(dataset=d,seed=s,method=t,HOMO=homo,HS=hs,HM=hm,HSM=hsm,
                    interaction_pp=100*(hsm-hm-hs+homo)))
    check(len(tables["comparison"])==24 and len(tables["class_pairs"])==228,"Matrix completeness")
    for name,rows in tables.items():
        write(out/(name+".csv"),rows)


def verify(root):
    for name,pin in PINS:
        check(digest(root/name)==pin,"Archive mismatch "+name)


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
    check(out.parent==root and out.name.startswith("E57-IDS-") and not archive.exists(),"Unsafe output")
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
                         ("epoch_two","epoch_one","freeze_ids","optimise","ids_matrix","clean_matrix","gpu_clients",
                          "homo_clean","gpu_meter","torch_device","severity","capacity","pilot","convergence")})
        datasets={d:m.load(d,args.root,False) for d in DATA}
        with two_epochs():
            for d,data in datasets.items():
                for s in m.SEEDS:
                    homo=json.loads(optim.read(tag(d,s,"HOMO","FedAvg")+"/manifest.json"))
                    for mode in ("HM","HSM"):
                        model,state,ids,widths,mark,audit=m.setup(data,d,s,mode,env,None)
                        for t in m.METHODS:
                            expected=json.loads(matrix.read(tag(d,s,mode,t)+"/manifest.json"))
                            match(dict(mark,method=t,step=int(t=="FedRolex")),expected)
                        prior=homo if mode=="HM" else json.loads(optim.read(
                            tag(d,s,"HS","FedAvg",f.CONFIG[d][1])+"/manifest.json"))
                        check(mark["initial"]==homo["initial"] and mark["allocation"]==prior["allocation"]
                              and homo["settings"]==mark["settings"],"Unmatched FedAvg")
                        print("Matched",d,s,mode,mark["allocation"],flush=True)
                        del model
        if args.preflight:
            return
        if args.resume:
            check(read(out/"run.json")==env,"Changed resume context")
        else:
            out.mkdir(exist_ok=False)
            save(out/"run.json",env)
        names=queue(out,datasets,env)
        check(len(list(out.glob("*/round-*.npz")))==3860,"Checkpoint count")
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
    print("PASS 20 new, 4 reused, 24 paired",archive,digest(archive))


if __name__=="__main__":
    main()
