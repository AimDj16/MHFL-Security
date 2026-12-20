"""E6.0-Q clean IDS qualification. Inputs are read-only. One sidecar per trajectory."""
import csv
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from e60p import PINS as OLD, HI, K, matrix, table, require, sha, FIELDS
from e60n import architecture, model as check_model

PINS = {**OLD, "E60P-20261219-165555-726399.zip":
        "f7621173c85c9f4f6c320cc29a775037d2636acf2dbd8c6d9660fff7727919fc"}
MULTI = ("ClusterFedAvg","FedDF","DCFL-S4")
PARTIAL = ("FedRolex","HeteroFL")
STEPS = tuple(range(0,257,16))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(x):
    return json.dumps(x,sort_keys=True,allow_nan=False).encode()


def save(path,obj):
    with path.open("xb") as f:
        f.write(encode(obj))


def verify(root,pins):
    for name,h in pins.items():
        require(sha(root/name)==h,"Checksum mismatch "+name)
        print("Verified",name,flush=True)


def index(k):
    rows=table(k,"primary64.csv")
    require(len(rows)==64 and len({r["experiment"] for r in rows})==64 and
            {tuple(r[f] for f in FIELDS) for r in rows}==set(matrix()),"Incomplete matrix")
    return sorted(rows,key=lambda r:r["experiment"])


def alignment(y,ids,reference):
    with np.load(io.BytesIO(reference),allow_pickle=False) as z:
        require(np.array_equal(y,z["truth"]) and np.array_equal(ids,z["source_ids"])
                and len(ids)==len(y)==np.unique(ids).size,"Ordered development reference mismatch")
    return digest(reference)


def exact(actual,expected):
    require(actual.keys()==expected.keys(),"Restart tensor keys")
    for k,v in actual.items():
        ref=expected[k]
        require(v.shape==ref.shape and v.dtype==ref.dtype and v.tobytes()==ref.tobytes(),
                "Restart tensor mismatch "+k)


def checkpoint(raw,t,widths,d,multi,context):
    with np.load(io.BytesIO(raw),allow_pickle=False) as ck:
        row=json.loads(str(ck["record"]))
        require(row["round"]==t and row["context"]==context and
                len(row["clients"])==(30 if t else 0),"Checkpoint identity "+str(t))
        for w in sorted(set(widths)) if multi else [max(widths)]:
            check_model(ck,architecture(d,w),str(w)+"/" if multi else "")
        if not multi:
            for name in ("cpu","gpu"):
                a=ck[name]
                require(a.ndim==1 and a.size and a.dtype==np.uint8,"Incomplete RNG "+name)


def tensors(ck):
    return {k:ck[k] for k in ck.files if k.endswith((".weight",".bias"))}


def restart(raw,following,model,ids,data,inputs,row,widths,replay):
    import torch
    import ids_matrix as m
    import clean_matrix
    import e60k
    rule=row["method"]
    seed=int(row["seed"])
    with np.load(io.BytesIO(raw),allow_pickle=False) as ck:
        state=tensors(ck)
        if rule not in MULTI:
            torch.set_rng_state(torch.from_numpy(ck["cpu"]))
            torch.cuda.set_rng_state(torch.from_numpy(ck["gpu"]))
    if rule in MULTI:
        import tier_matrix as tier
        groups=tier.groups_for(widths)
        bases={w:{k.split("/",1)[1]:v for k,v in state.items() if k.startswith(str(w)+"/")} for w in groups}
        kd,val,labels=tier.server_inputs(inputs,row["dataset"],rule)
        backend=tier.server(rule,model.device,kd,val,labels)
        if rule=="FedDF":
            kd=kd.to(model.device)
        clients=m.fit(model,ids,data[1],seed,129,(groups,bases,None),replay)
        result,_=tier.aggregate(model,bases,groups,clients,ids,data[5],rule,backend,seed,129,kd)
        actual={f"{w}/{k}":v for w,s in result.items() for k,v in s.items()}
    else:
        prepare=(m.planner(rule) if rule in PARTIAL else
                 e60k.fedavg if row["archive"]=="E60K" else clean_matrix.round_plan)
        plan=prepare(state,129,widths)
        actual=plan[2](m.fit(model,ids,data[1],seed,129,plan,replay),ids)
    with np.load(io.BytesIO(following),allow_pickle=False) as ck:
        exact(actual,tensors(ck))


def logits_bytes(x,ref,n):
    require(x.dtype==np.float32 and x.shape==(len(ref),n) and np.isfinite(x).all(),
            "Invalid FP32 logits")
    require(np.array_equal(x.argmax(1),ref),"Archived prediction mismatch")
    buf=io.BytesIO()
    np.save(buf,x,allow_pickle=False)
    return buf.getvalue()


def readback(path):
    with ZipFile(path) as z:
        meta=json.loads(z.read("manifest.json"))
        inventory=meta["logits"]
        expected={f"{t:03}/{label}.npy" for t in STEPS for label in meta["order"]}
        require(set(inventory)==expected and len(z.namelist())==len(expected)+1 and
                set(z.namelist())==expected|{"manifest.json"},"Sidecar inventory")
        for name,h in inventory.items():
            require(digest(z.read(name))==h,"Sidecar payload mismatch")
    return meta


def qualify(out,z,row,data,inputs,reference,env):
    import torch
    import evidence as ev
    import ids_matrix as m
    import e60k
    start=time.perf_counter()
    key,d,rule=row["experiment"],row["dataset"],row["method"]
    prefix="training/"+key+"/"
    evidence="evidence/"+key+"/"
    mark=json.loads(z.read(prefix+"manifest.json"))
    replay=json.loads(z.read(prefix+"qualification.json"))["replay"]
    require(all(mark[f]==env[f] for f in ("python","torch","numpy","gpu")),key+" frozen runtime mismatch")
    require(mark["allocation"]==row["allocation"] and mark["initial"]==row["initial"]
            and mark["classes"]==data[5] and mark["fedagghub"]==env["fedagghub"],key+" provenance")
    pop=json.loads(z.read(evidence+"population.json"))
    widths=pop["widths"]
    require(set(replay)<=set(range(30)) and len(widths)==30 and mark["seed"]==int(row["seed"]),key+" replay")
    context=digest(m.encode([mark,replay]).encode())
    seed=int(row["seed"])
    mode="HM" if row["condition"] in ("HOMO","HM") else "HSM"
    model,_,ids,_,fresh,_=m.setup(data,d,seed,mode,{"device":"cuda"},None)
    require(fresh["allocation"]==row["allocation"] and fresh["settings"]==mark["settings"],key+" setup")
    owner=np.load(io.BytesIO(z.read(evidence+"owner.npy")),allow_pickle=False)
    e60k.verify_owner(owner,ids,row["allocation"])
    if rule=="FedAvg":
        model.hidden=architecture(d,widths[0])[1:-1]
    order=["shared"] if rule=="FedAvg" else ["small","medium","large"]
    if rule in PARTIAL:
        order.append("parent")
    pred=np.load(io.BytesIO(z.read(evidence+"predictions.npy")),allow_pickle=False)
    require(pred.shape==(257,len(order),len(data[3])),key+" prediction shape")
    def raw(t):
        return z.read(prefix+f"round-{t:03}.npz")
    checkpoints={}
    for t in range(257):
        payload=raw(t)
        checkpoint(payload,t,widths,d,rule in MULTI,context)
        checkpoints[str(t)]=digest(payload)
    tick=time.perf_counter()
    restart(raw(128),raw(129),model,ids,data,inputs,row,widths,replay)
    torch.cuda.synchronize()
    resumed=time.perf_counter()
    partial=out/(key+".partial")
    final=out/(key+".zip")
    hashes={}
    inference=write=0.
    with ZipFile(partial,"x") as dest, torch.no_grad():
        for t in STEPS:
            with np.load(io.BytesIO(raw(t)),allow_pickle=False) as ck:
                bases,parent,_=ev.extract(ck,rule,widths,t)
            models=[bases[w] for w in sorted(bases)]+([parent] if parent is not None else [])
            for j,(name,state) in enumerate(zip(order,models,strict=True)):
                a=time.perf_counter()
                logits=model.restore(state).eval()(model.dev).cpu().numpy()
                b=time.perf_counter()
                part=f"{t:03}/{name}.npy"
                value=logits_bytes(logits,pred[t,j],len(data[5]))
                hashes[part]=digest(value)
                dest.writestr(part,value)
                inference+=b-a
                write+=time.perf_counter()-b
        meta=dict(env=env,row=row,classes=data[5],order=order,checkpoints=checkpoints,
                  development_sha256=reference,logits=hashes,source_sha256=PINS[K if row["archive"]=="E60K" else HI],
                  reconstructed=True,transition=[128,129],saved_torch_rng=rule not in MULTI)
        dest.writestr("manifest.json",encode(meta))
    require(readback(partial)==meta,"Readback mismatch")
    require(not final.exists(),"Already sealed")
    partial.rename(final)
    h=sha(final)
    return dict(experiment=key,method=rule,host=env["host"],file=final.name,sha256=h,bytes=final.stat().st_size,
                arrays=len(hashes),restart_s=resumed-tick,inference_s=inference,write_check_s=write,
                total_s=time.perf_counter()-start,content=digest(encode({k:v for k,v in meta.items() if k!="env"})))


def worker(root,out,version,commit):
    import client_homo as h
    import ids_matrix as m
    import evidence as ev
    import torch
    if version=="9":
        require(Path(m.fedagghub.__file__).resolve().is_relative_to(Path(os.environ["PYTHONPATH"]).resolve()),"Wrong isolated dev9 package")
    require(m.fedagghub.__version__=="0.1.0.dev"+version,"FedAggHub mismatch")
    m.configure_device("cuda")
    env=dict(host=platform.node(),commit=commit,python=platform.python_version(),torch=str(torch.__version__),
             cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(0),numpy=np.__version__,
             fedagghub=m.fedagghub.__version__,run=out.name)
    print(env,flush=True)
    with ExitStack() as stack:
        def opened(n):
            return stack.enter_context(ZipFile(root/n))
        hi,k=opened(HI),opened(K)
        inputs=[opened(n) for n in h.PINS if n.endswith(".zip")]
        jobs=[r for r in index(k) if (r["method"] in MULTI)==(version=="9")]
        for d in ("5g-nidd","ton-iot"):
            data=h.dataset(inputs,d)
            ids=ev.readarray(inputs[2],d+"/development_source_ids")
            reference=alignment(data[3],ids,hi.read("evidence/"+d+".npz"))
            for row in jobs:
                if row["dataset"]!=d:
                    continue
                print("QUALIFY",row["experiment"],flush=True)
                report=qualify(out,k if row["archive"]=="E60K" else hi,row,data,inputs,reference,env)
                save(out/(row["experiment"]+".json"),report)
                print("PASS",report["experiment"],report["arrays"],"arrays",flush=True)
            del data


def collect(folders):
    seen={}
    for folder in folders:
        inventory=(folder/"SHA256SUMS.txt").read_text().splitlines()
        covered=set()
        for line in inventory:
            expected,name=line.split("  ",1)
            require(Path(name).name==name and name not in covered and sha(folder/name)==expected,
                    "Inventory mismatch "+name)
            covered.add(name)
        require(covered=={f.name for f in folder.iterdir() if f.name!="SHA256SUMS.txt"} and
                "verification.json" in covered,"Incomplete inventory")
        ledger=json.loads((folder/"verification.json").read_bytes())
        require(ledger["pins"].items()>=PINS.items() and ledger["status"]=="PASS","Unqualified inputs")
        require(len(ledger["reports"])==64,"Incomplete receipt")
        for report in ledger["reports"]:
            key=report["experiment"]
            if key in seen:
                raise ValueError(("Duplicate " if seen[key]==report["content"] else "Conflict ")+key)
            seen[key]=report["content"]
            path=folder/report["file"]
            require(path.parent==folder and path.name==key+".zip" and path.name in covered and sha(path)==report["sha256"],
                    "Transfer mismatch "+key)
            meta=readback(path)
            require(meta["row"]["experiment"]==key and meta["env"]["commit"]==ledger["commit"] and
                    meta["env"]["host"]==ledger["host"] and meta["env"]["run"]==ledger["run"] and
                    digest(encode({k:v for k,v in meta.items() if k!="env"}))==report["content"],
                    "Inconsistent receipt "+key)
    return len(seen)


def main(root,out,pkg):
    import client_homo as h
    pins={**PINS,**{n:v for n,v in h.PINS.items() if n.endswith(".zip")}}
    commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    verify(root,pins)
    require(shutil.disk_usage(root).free>10*2**30,"Need 10 GiB local staging space")
    out.mkdir()
    started=time.perf_counter()
    try:
        with ZipFile(root/K) as k:
            rows=index(k)
        for version in ("8","9"):
            subprocess.run([sys.executable,"-B","-u",__file__,"worker",str(root),str(out),version,commit],
                           check=True,env=dict(os.environ,PYTHONPATH=pkg if version=="9" else ""))
        reports=[json.loads((out/(r["experiment"]+".json")).read_bytes()) for r in rows]
        require(sum(r["arrays"] for r in reports)==2720,"Logit coverage")
        for r,ref in zip(reports,rows):
            require(r["experiment"]==ref["experiment"] and sha(out/r["file"])==r["sha256"],"Seal drift")
    finally:
        verify(root,pins)
    with (out/"summary.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(reports[0]))
        w.writeheader()
        w.writerows(reports)
    ledger=dict(status="PASS",pins=pins,commit=commit,host=platform.node(),run=out.name,
                elapsed_s=time.perf_counter()-started,reports=reports)
    save(out/"verification.json",ledger)
    with (out/"SHA256SUMS.txt").open("x") as f:
        for p in sorted(out.iterdir()):
            if p.name!="SHA256SUMS.txt":
                f.write(sha(p)+"  "+p.name+"\n")
    require(collect([out])==64,"Failed final verification")
    print("PASS 16448 checkpoints | 64 transitions 128 -> 129 | 2720 FP32 arrays")
    print("Sidecar GiB",sum(r["bytes"] for r in reports)/2**30,"seconds",ledger["elapsed_s"])
    print(out,"SHA256SUMS digest",sha(out/"SHA256SUMS.txt"))


if __name__=="__main__":
    if sys.argv[1]=="worker":
        worker(Path(sys.argv[2]),Path(sys.argv[3]),*sys.argv[4:])
    elif sys.argv[1]=="collect":
        require(len(sys.argv)>2,"Expected evidence directory")
        count=collect(list(map(Path,sys.argv[2:])))
        print("Verified",count,"sidecars")
        for path in sys.argv[2:]:
            print(path,"SHA256SUMS digest",sha(Path(path)/"SHA256SUMS.txt"))
    else:
        main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
