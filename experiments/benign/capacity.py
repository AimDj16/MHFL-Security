"""E3.1 exact allocations and E4.1 clean homogeneous capacity pilot on PC02."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from zipfile import ZipFile,ZIP_DEFLATED

import numpy as np
import torch
from torch import nn
import fedagghub
from clean_matrix import HOMO,qualify,train,summary
from convergence import analyse,read,write
from gpu_meter import monitor
from homo_clean import load,check,partition,save,encode
from severity import SOURCE,digest
from torch_device import LocalMLP,arrays,configure_device

ARCH = dict(A0=(32,),A1=(64,),A2=(128,),A3=(64,32),A4=(128,64))


class CapacityMLP(LocalMLP):
    def net(self,width):
        check(width==self.hidden[0],"Wrong first layer width")
        layers = []
        incoming = self.x.shape[1]
        for outgoing in self.hidden:
            layers.extend([nn.Linear(incoming,outgoing),nn.ReLU()])
            incoming = outgoing
        return nn.Sequential(*layers,nn.Linear(incoming,self.k))


def exact(out,source,root):
    """Use the previously qualified allocator; never accept preview output."""
    path = out/"severity.zip"
    if not path.exists():
        # A fresh path allows retry after an interrupted allocation run.
        stage = out/"severity"
        if stage.exists() or Path(str(stage)+".zip.partial").exists():
            import uuid
            stage = out/("severity-"+uuid.uuid4().hex)
        subprocess.run([sys.executable,str(Path(__file__).with_name("severity.py")),
                        str(source),str(stage),"--root",str(root)],check=True)
        created = Path(str(stage)+".zip")
        if created!=path:
            created.rename(path)
    with ZipFile(path) as z:
        protocol = json.loads(z.read("protocol.json"))
        check(protocol["mode"]=="EXACT ALLOCATIONS" and protocol["source"]==SOURCE,"Expected exact E3.1")
        hashes = json.loads(z.read("SHA256.json"))
        check(all(hashlib.sha256(z.read(p)).hexdigest()==v for p,v in hashes.items()),"Severity integrity")
        check(sum(p.endswith(".npy") for p in hashes)==24,"Incomplete allocations")
        (out/"severity_summary.csv").write_bytes(z.read("summary.csv"))
        (out/"severity_means.csv").write_bytes(z.read("means.csv"))
        return {p[:-4]:hashlib.sha256(z.read(p)).hexdigest() for p in hashes if p.endswith("IID.npy")}


def run_one(out,key,data,ids,audit,seed,arch,env,reference):
    x,y,dev,labels,_,classes,pin = data
    hidden = ARCH[arch]
    model = CapacityMLP(x,dev,labels,seed,env["device"])
    model.hidden,model.k = hidden,len(classes)
    state = arrays(model.net(hidden[0]))
    initial = hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest()
    if reference:
        check(reference["manifest"]==pin and reference["classes"]==classes and
              reference["allocation"]==audit["allocation"],"Unmatched HOMO reference")
        if arch=="A0":
            check(reference["initial"]==initial,"A0 initial state changed")
    name = key+"-"+arch
    folder = out/name
    folder.mkdir(exist_ok=True)
    rounds = env["rounds"]
    mark = dict(**env,classes=classes,manifest=pin,seed=seed,architecture=arch,hidden=list(hidden),
                initial=initial,parameters=sum(v.size for v in state.values()),train=len(y),
                development=len(labels),allocation=audit["allocation"])
    path = folder/"manifest.json"
    if path.exists():
        check(read(path)==mark,"Resume context changed")
    else:
        save(path,mark)
    save(folder/"allocation.json",audit)
    widths = [hidden[0]]*30
    report = folder/"qualification.json"
    if not report.exists():
        check(not list(folder.glob("round-*.npz")),"Missing replay policy")
        with monitor(out,name+"-qualification",save) if model.device.type=="cuda" else nullcontext():
            save(report,qualify(model,state,ids,y,seed,widths))
    exceptions = read(report)["replay"]
    context = hashlib.sha256(encode([mark,exceptions]).encode()).hexdigest()
    print(name,"parameters",mark["parameters"],"sequential exceptions",exceptions,flush=True)
    track = model.device.type=="cuda" and not (folder/f"round-{rounds:03}.npz").exists()
    with monitor(out,name+"-training",save) if track else nullcontext():
        history = train(folder,model,state,ids,y,seed,widths,exceptions,context,rounds)
    last = history[-32:]
    f1 = np.mean([row["per_class"]["f1"] for row in last],axis=0)
    recall = np.mean([row["per_class"]["recall"] for row in last],axis=0)
    return dict(**summary(name,history),dataset=key.rsplit("-",1)[0],seed=seed,architecture=arch,
                parameters=mark["parameters"],replayed=len(exceptions),worst_class=classes[int(f1.argmin())],
                worst_f1=float(f1.min()),worst_recall=float(recall.min()),
                mean_mcc=float(np.mean([r["mcc"] for r in last if r["mcc"] is not None]))
                if any(r["mcc"] is not None for r in last) else None,
                payload_MiB=sum(r["upload_bytes"]+r["download_bytes"] for r in history)/2**20)


def aggregate_report(out,rows):
    means = []
    for dataset in ("ton-iot","5g-nidd"):
        for arch in ARCH:
            pair = [r for r in rows if r["dataset"]==dataset and r["architecture"]==arch]
            check(len(pair)==2,"Missing seed")
            means.append(dict(dataset=dataset,architecture=arch,parameters=pair[0]["parameters"],
                **{k:float(np.mean([r[k] for r in pair])) for k in (
                "mean32_accuracy","mean32_macro_f1","mean32_weighted_f1","mean32_loss",
                "worst_f1","gain_vs_A0_pp","payload_MiB")}))
    write(out/"means.csv",means)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    for key in ("root","matrix","homo"):
        p.add_argument("--"+key,type=Path)
    p.add_argument("--resume",action="store_true")
    p.add_argument("--smoke",action="store_true")
    p.add_argument("--device",choices=("cuda","cpu"),default="cuda")
    args = p.parse_args()
    configure_device(args.device)
    if args.device=="cuda":
        check(torch.cuda.device_count()==1 and os.environ.get("CUDA_VISIBLE_DEVICES","0")=="0","Use GPU 0")
    out = args.output.resolve()
    archive = Path(str(out)+".zip")
    check(not archive.exists(),"Completed archive exists")
    env = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
               fedagghub=fedagghub.__version__,device=args.device,host=platform.node(),
               gpu=torch.cuda.get_device_name(0) if args.device=="cuda" else None,
               rounds=2 if args.smoke else 192,smoke=args.smoke,
               protocol="IID observation, FedAvg 30/30, FP32 SGD .05 batch 128 epoch 1",
               code={f:digest(Path(__file__).with_name(f+".py")) for f in
                     ("capacity","clean_matrix","gpu_clients","severity","torch_device","homo_clean","convergence","gpu_meter")})
    references,old = {},{}
    if not args.smoke:
        check(args.root and args.homo and args.matrix and args.device=="cuda","Real pilot requires both archives, DataHub and CUDA")
        check(env["fedagghub"]=="0.1.0.dev8","Use PC02 dev8")
        check(digest(args.homo)==HOMO and digest(args.matrix)==SOURCE,"Previous archive checksum mismatch")
        env.update(homo=HOMO,matrix=SOURCE,git=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
        with ZipFile(args.homo) as z:
            for d in ("ton-iot","5g-nidd"):
                for seed in (42,211):
                    key = f"{d}-{seed}"
                    references[key] = json.loads(z.read(key+"/manifest.json"))
                    old[key] = summary(key,json.loads(z.read(key+"/history.json")))["mean32_macro_f1"]
    if args.resume:
        check(read(out/"run.json")==env,"Changed environment or wrong resume folder")
    else:
        out.mkdir(parents=True,exist_ok=False)
        save(out/"run.json",env)
    if not args.smoke:
        exact_iid = exact(out,args.matrix,args.root)
    rows = []
    for dataset in ("ton-iot","5g-nidd"):
        data = load(dataset,args.root,args.smoke)
        for seed in (42,211):
            key = f"{dataset}-{seed}"
            ids,audit = partition(data[1],data[4],seed,len(data[5]))
            if not args.smoke:
                import io
                buf = io.BytesIO()
                owner = np.empty(len(data[1]),dtype="<i4")
                for i,index in enumerate(ids):
                    owner[index] = i
                np.save(buf,owner,allow_pickle=False)
                check(hashlib.sha256(buf.getvalue()).hexdigest()==exact_iid[key+"-IID"],"E3.1 IID differs")
            for arch in ARCH:
                print("Starting",len(rows)+1,"of 20",key,arch,flush=True)
                row = run_one(out,key,data,ids,audit,seed,arch,env,references.get(key))
                if arch=="A0":
                    baseline = row["mean32_macro_f1"]
                row["gain_vs_A0_pp"] = 100*(row["mean32_macro_f1"]-baseline)
                row["A0_drift_vs_archive_pp"] = 100*(baseline-old[key]) if key in old else None
                rows.append(row)
                write(out/"comparison.csv",rows)
        del data
    aggregate_report(out,rows)
    if not args.smoke:
        analyse(out,[r["experiment"] for r in rows],"training")
    files = {p.relative_to(out).as_posix():digest(p) for p in out.rglob("*")
             if p.is_file() and (p.parent==out or p.parent.name in {r["experiment"] for r in rows})
             and p.suffix in (".npz",".json",".csv",".zip")}
    temp = Path(str(archive)+".partial")
    with ZipFile(temp,"w",ZIP_DEFLATED) as z:
        for file in files:
            z.write(out/file,file)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(temp) as z:
        check(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),"Archive mismatch")
    os.replace(temp,archive)
    print("PASS",len(rows),"trajectories",archive,digest(archive))


if __name__=="__main__":
    main()
