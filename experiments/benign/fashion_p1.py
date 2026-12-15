"""Isolated Fashion-MNIST P1 benchmark. No client filtering or test-set access."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
from statistics import mean
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from fashion import data, allocate, require, preflight
from torch_device import LocalMLP, arrays
from fedagghub.averaging import FedAvg
from fedagghub.backends.numpy import NumPyBackend
from fedagghub.core import (ArchitectureRelation, Assignment, Contribution,
                            ModelSpec, ModelState, RoundPlan, run_round)
from fedagghub.fedrolex import FedRolex
from fedagghub.heterofl import Layer

BASE_SHA = "bdf6d5c063d471462da508a07a6a6e57058af4ca529c6d8fe358869349ef8696"
BASE = Path.home()/"MHFL-results"/"fashion-20261215-184757"/"fashion.zip"
CONDITIONS = {"HOMO": ("iid", False), "HS": ("skew", False),
              "HM": ("iid", True), "HSM": ("skew", True)}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_reference(path, smoke):
    if not smoke:
        require(digest(path)==BASE_SHA, "Expected the original 18:47:57 Fashion-MNIST ZIP")
    with ZipFile(path) as z:
        require(z.testzip() is None,"Archive checksum error")
        meta=json.loads(z.read("fashion.json"))
        require(meta["source"]==("synthetic" if smoke else "Fashion-MNIST"),"Wrong dataset")
        require(meta["input_dim"]==784 and meta["policy"]=="observation","Wrong protocol")
        require(meta["rounds"]==(2 if smoke else 32),"Wrong round count")
        jobs=[]
        for seed in (42,211):
            for condition,(distribution,rolling) in CONDITIONS.items():
                key=f"{seed}-{distribution}"
                plan=meta["allocations"][key]
                method="FedRolex" if rolling else "FedAvg"
                rows=list(map(json.loads,z.read(f"{key}-{method}.jsonl").splitlines()))
                require([r["round"] for r in rows]==list(range(meta["rounds"]+1)),"Incomplete reference")
                require(rows[0]["allocation"]==plan["allocation"],"Reference allocation mismatch")
                jobs.append((seed,condition,key,rolling,rows))
    return meta,jobs


def save_csv(path, records):
    with path.open("x", newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)


def benchmark(args):
    if args.deps:
        sys.path.append(str(args.deps.resolve()))
    from attacks import Attack, KINDS, LEVELS
    require(tuple(KINDS)==("label","gaussian","sign") and tuple(LEVELS)==(10,20,30),"Protocol drift")
    smoke=args.smoke_reference is not None
    source=args.smoke_reference if smoke else BASE
    out=args.output.resolve()
    archive=Path(str(out)+".zip")
    require(not out.exists() and not archive.exists() and source.resolve().parent not in out.parents,
            "Use a fresh output outside the baseline folder")
    before=digest(source)
    meta,jobs=check_reference(source,smoke)
    device="cpu" if smoke else "cuda"
    info=preflight(device)
    if smoke:
        rng=np.random.default_rng(8)
        x=rng.random((1200,784),dtype=np.float32)
        dev=rng.random((150,784),dtype=np.float32)
        y,labels=np.arange(1200)%10,np.arange(150)%10
    else:
        for name in ("device","torch","numpy","cuda","deterministic"):
            require(info[name]==meta[name],f"Baseline environment differs: {name}")
        args.cache=Path.home()/".cache"/"mhfl-fashion"
        args.root=Path(os.environ.get("DATA_ROOT",r"E:\DataHub"))
        x,y,dev,labels,fingerprint=data(args)
        require(fingerprint==meta["validation_hash"] and x.shape==(54000,784)
                and dev.shape==(6000,784),"Fashion split mismatch")
    plans={}
    for key,plan in meta["allocations"].items():
        seed,dist=key.split("-")
        clients,actual=allocate(y,np.arange(len(y)),int(seed),dist=="skew")
        require(actual["allocation"]==plan["allocation"] and actual["counts"]==plan["counts"],
                "Client assignment mismatch")
        strata=np.array(plan["strata"])
        require(np.array_equal(strata,np.random.default_rng([int(seed),90]).permutation(
            np.repeat(np.arange(3),10))),"Width assignment mismatch")
        plans[key]=(clients,strata)
    out.mkdir(parents=True)
    curves=[]
    summary=[]
    info.update(source=meta["source"],baseline_sha256=before,rounds=meta["rounds"],
                validation_hash=meta["validation_hash"],seeds=[42,211],full_participation=True,
                propagated=True,defence=False)
    (out/"manifest.json").write_text(json.dumps(info,indent=2))
    backend=NumPyBackend()
    layers=(Layer("0.weight",("0.bias",)),Layer("2.weight",("2.bias",)))
    # Complete every clean replay before proceeding to the nine fixed benchmark cases.
    for kind,pct in [("clean",0)]+[(k,p) for k in KINDS for p in LEVELS]:
        for seed,condition,key,rolling,ref in jobs:
            clients,strata=plans[key]
            scenario=Attack(kind,pct,seed,strata) if pct else None
            affected=scenario.affected if pct else np.zeros(30,dtype=bool)
            require(np.array_equal(np.bincount(strata[affected],minlength=3),
                                   np.full(3,pct//10)),"Unexpected group counts")
            train_y=scenario.training_labels(y,clients) if pct else y
            model=LocalMLP(x,dev,labels,seed,device)
            state=arrays(model.net(32))
            initial=hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest()
            require(initial==ref[0]["initial"] and model.evaluate(state)==ref[0]["macro_f1"],
                    "Initial state differs from reference")
            parent=ModelState(ModelSpec("P","mlp",0,tuple(backend.describe(state))),state)
            rates={str(i):(.25,.5,1.)[s] for i,s in enumerate(strata)}
            ident=dict(seed=seed,condition=condition,scenario=kind,percent=pct)
            name=f"{seed}-{condition}-{kind}-{pct}"
            print(f"[{len(summary)+1}/80] {name}",flush=True)
            observed=[]
            with (out/(name+".jsonl")).open("x") as f:
                print(json.dumps(dict(**ref[0],**ident,affected=np.flatnonzero(affected).tolist())),file=f)
                for r,expected in enumerate(ref[1:]):
                    assignments=tuple(Assignment(str(i),parent.spec) for i in range(30))
                    plan=RoundPlan(str(r),r,ArchitectureRelation.STRUCTURALLY_RELATED,assignments)
                    strategy=FedRolex.prepare(plan,layers,rates,convention="paper") if rolling else FedAvg(backend)
                    updates=[]
                    records=[]
                    for i,a in enumerate(assignments):
                        base=strategy.extract(parent,str(i),backend=backend) if rolling else parent.state
                        ids=np.random.default_rng([seed,r,i]).permutation(np.flatnonzero(clients==i))
                        local=arrays(model.fit(base,*model.client_batch(ids,train_y)))
                        submitted=scenario.submission(base,local,i,r+1) if pct else local
                        delta=np.concatenate([(v-base[k]).ravel() for k,v in submitted.items()])
                        require(np.isfinite(delta).all(),"Nonfinite update")
                        record=dict(client=i,width=len(submitted["0.bias"]),stratum=int(strata[i]),
                                    norm=float(np.linalg.norm(delta)),dimension=len(delta))
                        if not pct or (r==0 and not affected[i]):
                            require(record==expected["clients"][i],f"Reference mismatch {name} round {r+1} client {i}")
                        records.append(record)
                        updates.append(Contribution(str(r),r,a,len(ids),submitted))
                    if rolling:
                        result=strategy.aggregate(parent,updates,backend=backend).result
                    else:
                        result=run_round(plan,{"P":parent},updates,backend=backend,strategy=strategy)
                    parent=result.models[0]
                    value=model.evaluate(parent.state)
                    require(0<=value<=1,"Invalid F1")
                    clean=expected["macro_f1"]
                    if not pct:
                        require(value==clean,f"Clean F1 mismatch in {name} round {r+1}")
                    observed.append(value)
                    curves.append(dict(**ident,round=r+1,clean=clean,observed=value,drop_pp=100*(clean-value)))
                    print(json.dumps(dict(round=r+1,macro_f1=value,clients=records),allow_nan=False),file=f)
            clean=[row["macro_f1"] for row in ref[1:]]
            drops=np.subtract(clean,observed)*100
            summary.append(dict(**ident,clean_final4=mean(clean[-4:]),observed_final4=mean(observed[-4:]),
                                drop_pp=mean(drops[-4:]),last_drop_pp=drops[-1],
                                area_drop_pp=(sum(drops)-drops[-1]/2)/len(drops)))
        if not pct:
            print("PASS all eight matched clean replays",flush=True)
    require(digest(source)==before and len(summary)==80 and len(curves)==80*meta["rounds"],"Incomplete")
    save_csv(out/"paired.csv",summary)
    save_csv(out/"curves.csv",curves)
    contrasts=[]
    for seed in (42,211):
        for k in KINDS:
            for p in LEVELS:
                vals={r["condition"]:r["drop_pp"] for r in summary
                      if (r["seed"],r["scenario"],r["percent"])==(seed,k,p)}
                iid=vals["HM"]-vals["HOMO"]
                skew=vals["HSM"]-vals["HS"]
                contrasts.append(dict(seed=seed,scenario=k,percent=p,iid_pp=iid,skew_pp=skew,
                                      interaction_pp=skew-iid))
    save_csv(out/"contrasts.csv",contrasts)
    with ZipFile(archive,"x",ZIP_DEFLATED) as z:
        for f in out.iterdir():
            z.write(f,f.name)
    with ZipFile(archive) as z:
        require(z.testzip() is None and len(z.namelist())==84,"Invalid export")
    print("PASS",meta["source"],"8 clean and 72 comparisons",archive)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--deps",type=Path)
    parser.add_argument("--smoke-reference",type=Path)
    benchmark(parser.parse_args())
