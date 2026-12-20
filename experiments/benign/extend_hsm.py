"""E4.5B. Continue clean E4.4 HSM runs without changing the original archive."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import platform
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import fedagghub
import ids_matrix as m
from ids_matrix import check, digest, encode, save, read, write

PIN="05f1ca5ba3033c96050f72c25d4ab11a4b532be4b17e4363a068c113dace2722"
END=256
PARENT=192


def stage(z, folder, last):
    """Copy the original prefix atomically. Never replace a divergent checkpoint."""
    folder.mkdir(exist_ok=True)
    for key in ["manifest.json","qualification.json","allocation.json"] + [
            f"round-{i:03}.npz" for i in range(last+1)]:
        blob=z.read(folder.name+"/"+key)
        path=folder/key
        if path.exists():
            check(path.read_bytes()==blob,"Changed prefix "+str(path))
        else:
            tmp=path.with_suffix(".copy")
            tmp.write_bytes(blob)
            os.replace(tmp,path)


def prepare(z,data,d,seed,method,env):
    name=f"{d}-{seed}-HSM-{method}"
    model,state,ids,widths,mark,audit=m.setup(data,d,seed,"HSM",env,None)
    original=json.loads(z.read(name+"/manifest.json"))
    mark.update(reference_f1=original["reference_f1"],method=method,step=int(method=="FedRolex"))
    check(encode(mark)==encode(original),name+" parent manifest mismatch")
    check(encode(audit)==encode(json.loads(z.read(name+"/allocation.json"))),name+" allocation mismatch")
    replay=json.loads(z.read(name+"/qualification.json"))["replay"]
    context=hashlib.sha256(encode([original,replay]).encode()).hexdigest()
    return name,model,state,ids,widths,replay,context


def report(out,names):
    windows,classes,rows=[],[],[]
    for name in names:
        folder=out/name
        h=read(folder/"history.json")
        labels=read(folder/"manifest.json")["classes"]
        check(all(len(r["clients"])==30 for r in h[1:]),name+" incomplete clients")
        check([r["round"] for r in h]==list(range(END+1)),name+" incomplete")
        for end in (160,192,224,256):
            block=h[end-31:end+1]
            avg={k:np.mean([v["per_class"][k] for v in block],axis=0)
                 for k in ("precision","recall","f1")}
            worst=int(avg["f1"].argmin())
            windows.append(dict(**m.summary(name,block),start=end-31,end=end,
                                worst_class=labels[worst],worst_f1=avg["f1"][worst]))
            for i,label in enumerate(labels):
                classes.append(dict(experiment=name,end=end,label=label,
                                    **{k:v[i] for k,v in avg.items()}))
        a,b,c=[w["mean32_macro_f1"] for w in windows[-3:]]
        rows.append(dict(experiment=name,F1_161_192=a,F1_193_224=b,F1_225_256=c,
                         gain_pp=100*(c-a),sd32=windows[-1]["sd32_macro_f1"],
                         accuracy32=windows[-1]["mean32_accuracy"],final_f1=h[-1]["macro_f1"]))
    write(out/"windows.csv",windows)
    write(out/"per_class.csv",classes)
    write(out/"comparison.csv",rows)
    energy=[]
    for p in sorted(out.glob("gpu-*-extension-*.json")):
        r=read(p)
        energy.append(dict(session=p.name,seconds=r["wall_s"],summary=encode(r["summary"])))
    if energy:
        write(out/"energy.csv",energy)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("output",type=Path)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--resume",action="store_true")
    p.add_argument("--preflight",action="store_true")
    args=p.parse_args()
    out=args.output.resolve()
    archive=Path(str(out)+".zip")
    check(not archive.exists(),"Archive already completed")
    check(digest(args.source)==PIN,"Wrong E4.4 archive")
    check(args.root.resolve()==Path(r"D:\ResearchData\DataHub").resolve(),"Local cache only")
    m.configure_device("cuda")
    check(torch.cuda.device_count()==1,"One GPU required")
    with ZipFile(args.source) as z:
        env=json.loads(z.read("run.json"))
        expected=dict(device="cuda",host=platform.node(),python=platform.python_version(),
                      torch=str(torch.__version__),gpu=torch.cuda.get_device_name(0),
                      numpy=np.__version__,fedagghub=fedagghub.__version__,rounds=PARENT,
                      smoke=False,source=m.PIN,root=str(args.root.resolve()),reserved_test_accessed=False)
        for k,v in expected.items():
            check(env[k]==v,"Parent mismatch "+k)
        for n,v in env["code"].items():
            check(digest(Path(__file__).with_name(n+".py"))==v,"Parent code mismatch "+n)
        run=dict(**{**env,"rounds":END,"source":PIN},parent_rounds=PARENT,
                 extension_code=digest(Path(__file__)),mode="HSM",primary_rounds=PARENT)
        datasets={d:m.load(d,args.root,False) for d in ("5g-nidd","ton-iot")}
        queue=[(d,s,t) for d in datasets for s in m.SEEDS for t in m.METHODS]
        for d,s,t in queue:
            name=prepare(z,datasets[d],d,s,t,env)[0]
            print("Verified",name)
        if args.preflight:
            return
        if args.resume:
            check(read(out/"run.json")==run,"Changed extension")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",run)
        rows=[]
        for d,s,t in queue:
            data=datasets[d]
            name,model,state,ids,widths,replay,context=prepare(z,data,d,s,t,env)
            folder=out/name
            stage(z,folder,PARENT)
            print("Starting",len(rows)+1,"of 8",name,"replay",replay,flush=True)
            # The original trainer restores both RNGs and uses absolute round numbers.
            with m.monitor(out,name+"-extension",save) if not (folder/"round-256.npz").exists() else nullcontext():
                m.train(folder,model,state,ids,data[1],s,widths,replay,context,END,planner=m.planner(t))
            rows.append(name)
            del model
    check(len(list(out.glob("*/round-*.npz")))==2056,"Checkpoint count")
    report(out,rows)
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

