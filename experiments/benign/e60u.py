"""PC02 clean-only IDS numerical qualification. No scheduling or parameter selection."""
import io
import json
import math
import os
import platform
import subprocess
import sys
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import e60q as q
import e60r as r
import e60t as t
from e60p import measures
from e60m import HI, K, sha, require, table, WIDTH
from e60s import R, Q

T = "E60T-20261219-192105-925091.zip"
T_HASH = "f84b5bdd4e4180673ca5a65757c62932a4235e1d4494edef928814a03e47ec6c"
T_REV = "3722b27210c8dfd117009358e146083f111ea880"
REF = {"5g-nidd":0.004520997320771613, "ton-iot":0.0014635288167280688}
N = 65536
ALPHA = 0.001
SEED = 602021


def snapshot(root):
    import client_homo as h
    require(sha(root/T)==T_HASH,"T checksum mismatch")
    pins=t.snapshot(root)
    with ZipFile(root/T) as z:
        meta=json.loads(z.read("verification.json"))
        require(meta["revision"]==T_REV and meta["inputs"].items()<=pins.items()
                and meta["matrices"]==41120 and meta["development_only"],"T provenance")
    extra={n:v for n,v in h.PINS.items() if n.endswith(".zip")}
    q.verify(root,extra)
    print("Verified",T,flush=True)
    return {**pins,**extra,T:T_HASH}


def rms(x):
    a=np.asarray(x,dtype=np.float64)
    require(a.size and np.isfinite(a).all(),"Empty or nonfinite array")
    scale=float(np.max(np.abs(a)))
    return scale*math.sqrt(float(np.mean((a/scale)**2))) if scale else 0.0


def distribution(x):
    require(x.shape==(N,) and np.isfinite(x).all(),"Invalid synthetic sample")
    # Two-sided Hoeffding bounds for five fixed normal CDF checkpoints.
    limit=math.sqrt(math.log(10/ALPHA)/(2*N))
    gaps=[abs(float(np.mean(x<=z))-(1+math.erf(z/math.sqrt(2)))/2) for z in (-2,-1,0,1,2)]
    return dict(size=N,seed=SEED,alpha=ALPHA,cdf_gaps=gaps,limit=limit,
                mean=float(x.mean()),sd=float(x.std()),passed=max(gaps)<=limit)


def fixtures():
    checks=[]
    for dt in (np.float32,np.float64):
        for x,expected in (([0]*801,0),([-2]*3177,2),([3,4],math.sqrt(12.5)),
                           ([2**20,2**-20,0,0],2**19)):
            value=rms(np.array(x,dtype=dt))
            require(math.isclose(value,expected,rel_tol=1e-14,abs_tol=0),"Known RMS")
            checks.append([np.dtype(dt).name,len(x),value])
    for invalid in ([],[np.nan],[np.inf],[-np.inf]):
        try:
            rms(invalid)
        except ValueError:
            continue
        raise ValueError("Invalid input accepted")
    def generator(seed):
        return np.random.Generator(np.random.PCG64(seed))
    g=generator(SEED)
    first=g.standard_normal(N//2)
    state=json.loads(json.dumps(g.bit_generator.state))
    unrelated=generator(SEED+1)
    unrelated.standard_normal(1024)
    last=g.standard_normal(N//2)
    resumed=generator(0)
    resumed.bit_generator.state=state
    require(last.tobytes()==resumed.standard_normal(N//2).tobytes(),"RNG resume drift")
    x=np.concatenate((first,last))
    require(x.tobytes()==generator(SEED).standard_normal(N).tobytes(),"Stream drift")
    return dict(rms=checks,invalid_rejected=4,generator="NumPy PCG64 float64",
                sample_sha256=q.digest(x.astype("<f8").tobytes()),distribution=distribution(x))


def references(root):
    with ZipFile(root/R) as z:
        recorded=table(z,"references.csv")
        controls=table(z,"controls.csv")
    fresh=r.analyse(root)
    def control_map(rows):
        result={r.key(row):float(row["median"]) for row in rows}
        require(len(rows)==len(result)==24,"Control coverage")
        return result
    require(control_map(controls)==control_map(fresh["controls"]),"Control medians changed")
    require(len(recorded)==2 and {x["dataset"] for x in recorded}==set(REF),"R datasets")
    result={}
    for row in recorded:
        d=row["dataset"]
        ref=REF[d]
        new,=[v for v in fresh["references"] if v["dataset"]==d]
        require(int(row["histories"])==12 and int(row["rounds"])==1536 and
                float(row["reference"])==ref==new["reference"]==json.loads(json.dumps(ref))
                and math.isclose(ref,new["reconstructed"],rel_tol=1e-10,abs_tol=1e-14),
                d+" reference mismatch")
        result[d]=dict(reference=ref,float64_hex=ref.hex(),float32_readback=float(np.float32(ref)),
                       reconstructed=float(new["reconstructed"]),histories=12,history_rounds=1536)
    return result


def selection(rows):
    chosen=[v for v in rows if str(v["seed"])=="42" and v["condition"] in ("HOMO","HSM")]
    expected={(d,"FedAvg",c) for d in WIDTH for c in ("Small","Medium","Large")}
    expected.update((d,m,"Mixed") for d in WIDTH for m in (*q.PARTIAL,*q.MULTI))
    require(len(chosen)==16 and {(v["dataset"],v["method"],v["capacity"]) for v in chosen}==expected,
            "Replay selection")
    return chosen


def monitor(rows,bases,widths):
    require([row[0] for row in rows]==list(range(30)),"Client order")
    values=[]
    for i,_,_,local,_ in rows:
        base=bases[widths[i]]
        require(base.keys()==local.keys() and all(base[k].shape==local[k].shape for k in base),
                "Local schema")
        values.append(rms(np.concatenate([(local[k]-base[k]).ravel() for k in base])))
    return values


def verify_scores(y,labels,n,metric):
    y=np.asarray(y,dtype=np.int64)
    cm=np.bincount(n*y+labels,minlength=n*n).reshape(n,n)
    require(np.array_equal(cm,metric["confusion"]),"Confusion mismatch")
    score=float(measures(cm[None])["f1"].mean())
    require(abs(score-metric["macro_f1"])<=1e-12,"Macro-F1 drift")
    return score


def replay(z,row,data,inputs,env):
    import torch
    import ids_matrix as m
    import clean_matrix
    import e60k
    import evidence as ev
    name,d,method=row["experiment"],row["dataset"],row["method"]
    prefix="training/"+name+"/"
    evidence="evidence/"+name+"/"
    mark=json.loads(z.read(prefix+"manifest.json"))
    exceptions=json.loads(z.read(prefix+"qualification.json"))["replay"]
    widths=json.loads(z.read(evidence+"population.json"))["widths"]
    require(all(mark[k]==env[k] for k in ("python","torch","numpy","gpu","fedagghub")),
            name+" runtime mismatch")
    seed=int(row["seed"])
    mode="HM" if row["condition"]=="HOMO" else "HSM"
    model,_,ids,_,fresh,_=m.setup(data,d,seed,mode,{"device":"cuda"},None)
    require(mark["initial"]==row["initial"] and fresh["allocation"]==row["allocation"]==mark["allocation"]
            and fresh["settings"]==mark["settings"] and mark["classes"]==data[5],name+" provenance")
    e60k.verify_owner(np.load(io.BytesIO(z.read(evidence+"owner.npy")),allow_pickle=False),ids,row["allocation"])
    multi=method in q.MULTI
    if method=="FedAvg":
        model.hidden=q.architecture(d,widths[0])[1:-1]
    if multi:
        import tier_matrix as tier
        groups=tier.groups_for(widths)
        kd,val,labels=tier.server_inputs(inputs,d,method)
        backend=tier.server(method,model.device,kd,val,labels)
        if method=="FedDF":
            kd=kd.to(model.device)
    else:
        prepare=(m.planner(method) if method in q.PARTIAL else
                 e60k.fedavg if row["archive"]=="E60K" else clean_matrix.round_plan)
    raw={i:z.read(prefix+f"round-{i:03}.npz") for i in (128,129,130)}
    context=q.digest(m.encode([mark,exceptions]).encode())
    for i,b in raw.items():
        q.checkpoint(b,i,widths,d,multi,context)

    def restore(i,reset=True):
        with np.load(io.BytesIO(raw[i]),allow_pickle=False) as ck:
            if reset and not multi:
                torch.set_rng_state(torch.from_numpy(ck["cpu"]))
                torch.cuda.set_rng_state(torch.from_numpy(ck["gpu"]))
            return q.tensors(ck)

    def step(state,i,logging):
        if multi:
            bases={w:{k.split("/",1)[1]:v for k,v in state.items()
                      if k.startswith(str(w)+"/")} for w in groups}
            plan=(groups,bases,None)
        else:
            plan=prepare(state,i,widths)
        rows=m.fit(model,ids,data[1],seed,i,plan,exceptions)
        stats=monitor(rows,plan[1],widths) if logging else []
        if multi:
            result,_=tier.aggregate(model,bases,groups,rows,ids,data[5],method,backend,seed,i,kd)
            actual={f"{w}/{k}":v for w,part in result.items() for k,v in part.items()}
        else:
            actual=plan[2](rows,ids)
        q.exact(actual,restore(i,False))
        return actual,stats

    # Each path is checked against the original archived tensor bytes at each step.
    off,_=step(restore(128),129,False)
    off,_=step(off,130,False)
    on,diag129=step(restore(128),129,True)
    on,diag130=step(on,130,True)
    resumed,again=step(restore(129),130,True)
    q.exact(off,on)
    q.exact(on,resumed)
    require(again==diag130,name+" diagnostic restart mismatch")
    with np.load(io.BytesIO(raw[130]),allow_pickle=False) as ck:
        bases,parent,_=ev.extract(ck,method,widths,130)
    models=[bases[w] for w in sorted(bases)]+([parent] if parent is not None else [])
    pred=np.load(io.BytesIO(z.read(evidence+"predictions.npy")),allow_pickle=False)[130]
    with torch.no_grad():
        for state,expected in zip(models,pred,strict=True):
            logits=model.restore(state).eval()(model.dev).cpu().numpy()
            q.logits_bytes(logits,expected,len(data[5]))
    with z.open(evidence+"rounds.jsonl") as stream:
        record=json.loads(next(line for i,line in enumerate(stream) if i==130))
    require(record["round"]==130,"Round mismatch")
    order=["shared"] if method=="FedAvg" else ["small","medium","large"]
    if method in q.PARTIAL:
        order.append("parent")
    scores=[verify_scores(data[3],v,len(data[5]),record["metrics"][label])
            for label,v in zip(order,pred,strict=True)]
    return dict(experiment=name,dataset=d,method=method,condition=row["condition"],seed=seed,
                macro_f1_130=scores,
                capacity=row["capacity"],checkpoint_sha256={i:q.digest(v) for i,v in raw.items()},
                exact_tensor_checks=5,outputs_checked=len(models),client_rms=[diag129,diag130])


def worker(root,out,version):
    import torch
    import client_homo as h
    import evidence as ev
    import ids_matrix as m
    if version=="9":
        require(Path(m.fedagghub.__file__).resolve().is_relative_to(
            Path(os.environ["PYTHONPATH"]).resolve()),"Wrong isolated package")
    require(m.fedagghub.__version__=="0.1.0.dev"+version,"FedAggHub version")
    m.configure_device("cuda")
    env=dict(host=platform.node(),python=platform.python_version(),torch=str(torch.__version__),
             cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(0),numpy=np.__version__,
             fedagghub=m.fedagghub.__version__,deterministic=torch.are_deterministic_algorithms_enabled(),
             driver=subprocess.check_output(["nvidia-smi","--query-gpu=driver_version","--format=csv,noheader"],
                                            text=True).strip())
    print(env,flush=True)
    q.save(out/f"runtime-{version}.json",env)
    with ExitStack() as stack:
        def opened(n):
            return stack.enter_context(ZipFile(root/n))
        hi,k=opened(HI),opened(K)
        inputs=[opened(n) for n in h.PINS if n.endswith(".zip")]
        jobs=[v for v in selection(q.index(k)) if (v["method"] in q.MULTI)==(version=="9")]
        for d in WIDTH:
            data=h.dataset(inputs,d)
            ordered=ev.readarray(inputs[2],d+"/development_source_ids")
            development=q.alignment(data[3],ordered,hi.read("evidence/"+d+".npz"))
            for row in jobs:
                if row["dataset"]!=d:
                    continue
                name=row["experiment"]
                print("REPLAY",name,flush=True)
                source=k if row["archive"]=="E60K" else hi
                report=replay(source,row,data,inputs,env)
                with ZipFile(root/Q/(name+".zip")) as z:
                    meta=json.loads(z.read("manifest.json"))
                    require(meta["row"]==row and meta["development_sha256"]==development
                            and all(meta["checkpoints"][str(i)]==v for i,v in report["checkpoint_sha256"].items()),
                            name+" Q provenance")
                    pred=np.load(io.BytesIO(source.read("evidence/"+name+"/predictions.npy")),allow_pickle=False)
                    for j,label in enumerate(meta["order"]):
                        part="128/"+label+".npy"
                        raw=z.read(part)
                        require(q.digest(raw)==meta["logits"][part],"Q logits digest")
                        q.logits_bytes(np.load(io.BytesIO(raw),allow_pickle=False),pred[128,j],len(data[5]))
                report["runtime"]=version
                q.save(out/(name+".json"),report)
                print("PASS",name,"128 -> 129 -> 130 and resumed 129 -> 130",flush=True)


def seal(out):
    files={f.name:sha(f) for f in out.iterdir()}
    dest=out.with_suffix(".zip")
    with ZipFile(dest,"x",ZIP_DEFLATED) as z:
        for name in sorted(files):
            z.write(out/name,name)
        z.writestr("SHA256.json",q.encode(files))
    with ZipFile(dest) as z:
        require(json.loads(z.read("SHA256.json"))==files and
                all(q.digest(z.read(n))==h for n,h in files.items()),"ZIP readback")
    h=sha(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        print(h,dest.name,file=f)
    return dest,h


def run(root,out,pkg):
    require(out.parent==root and not out.exists() and not out.with_suffix(".zip").exists(),
            "Expected a new report directory")
    rev=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    inputs=snapshot(root)
    out.mkdir()
    try:
        check=fixtures()
        q.save(out/"fixtures.json",check)
        require(check["distribution"]["passed"],"Synthetic CDF check flagged. Preserve evidence.")
        refs=references(root)
        q.save(out/"references.json",refs)
        print("Reconstructed clean references",refs,flush=True)
        for version in ("8","9"):
            subprocess.run([sys.executable,"-B","-u",__file__,"worker",str(root),str(out),version],
                           check=True,env=dict(os.environ,PYTHONPATH=str(pkg) if version=="9" else ""))
        with ZipFile(root/K) as k:
            jobs=selection(q.index(k))
        results=[]
        for row in jobs:
            record=json.loads((out/(row["experiment"]+".json")).read_bytes())
            require(record["experiment"]==row["experiment"] and record["exact_tensor_checks"]==5
                    and record["runtime"]==("9" if row["method"] in q.MULTI else "8"),"Replay receipt")
            results.append(record)
        require(sum(v["outputs_checked"] for v in results)==40,"Output coverage")
    finally:
        require(snapshot(root)==inputs,"Prior evidence changed. Hold run.")
    q.save(out/"verification.json",dict(status="PASS",revision=rev,inputs=inputs,source_sha256=sha(Path(__file__)),
           host=platform.node(),utc=datetime.now(timezone.utc).isoformat(),reference_controls=24,
           replay_histories=len(results),tensor_comparisons=80,outputs_per_checkpoint=40,seed=42,
           replay_rounds=[128,129,130],diagnostics="client RMS observer",prior_evidence_unchanged=True,
           cross_host="UNTESTED",images="UNTESTED",release_authorised=False))
    dest,h=seal(out)
    print("PASS | 24 reference controls | 16 clean histories | 80 exact state comparisons")
    print("No production jobs or migration authorised.")
    print(dest,"SHA256",h)


if __name__=="__main__":
    if sys.argv[1]=="worker":
        worker(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4])
    else:
        run(*map(Path,sys.argv[1:]))
