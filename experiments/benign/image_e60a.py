"""Fresh E6.0-A Large HOMO references under the shared image partition."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import resnet_pilot as p
from resnet_pilot import f, check, digest, encode, save, read, write, KEEP, report
from unified_resnet import key
from e510_checks import DATASETS, SCOPES, images, verify, sidecar
from capacity_checks import inspect_round, source_hash
from image_e60_contracts import gate, partition, fit, SEEDS, SPLIT_SEED, ROLES, PRODUCER


def immutable(path,obj):
    if path.exists():
        check(encode(read(path))==encode(obj),"Changed evidence "+str(path))
    else:
        save(path,obj)


def prepare(args,folder,doc,name,prior):
    train,dev,spec = f.dataset(folder,doc,args.root,name)
    if prior is not None:
        check(spec==json.loads(prior.read(name+"-adapter.json")),"Adapter drift")
    raw = args.root/"processed"/name/spec["version"]
    def pixels(part,split):
        x,y,ids = f.adapter.read(raw,part,len(split[1]),split[0].shape[1:])
        check(np.array_equal(y,split[1]) and np.array_equal(ids,split[2]),"DataHub drift")
        return x
    x = pixels("train",train)
    y,ids = train[1:3]
    parts,duplicates = partition(x,y,ids)
    ix = parts[ROLES[0]]
    check(len(ix)=={"cifar10":40500,"fashion-mnist":48600}[name],"Client pool size")
    stats = fit(x,ix)
    stats["channels"] = spec["normalisation"]["channels"]
    # Replay the original adapter for integrity only. Fit and apply the new transform from uint8.
    def inputs(a):
        z = images(f.adapter.transform(a,stats),name,stats)
        check(np.isfinite(z).all(),"Normalisation")
        return z
    xx = inputs(x[ix])
    dd = inputs(pixels("development",dev))
    labels = y[ix]
    manifest = dict(dataset=name,split_seed=SPLIT_SEED,normalisation=stats,
        adapter_sha256=doc["adapters"][name]["sha256"],duplicate_excess=duplicates,
        reserved_test_accessed=False,development_ids=dev[2],flagged_ids=dev[2][dev[3]],
        client_input_sha256=hashlib.sha256(xx.tobytes()).hexdigest(),
        development_input_sha256=hashlib.sha256(dd.tobytes()).hexdigest(),
        roles={role:dict(positions=pos,source_ids=ids[pos],counts=np.bincount(y[pos]))
               for role,pos in parts.items()})
    path = args.out/(name+"-partition.json")
    immutable(path,manifest)
    immutable(args.out/(name+"-adapter.json"),spec)
    marks = {}
    for seed in SEEDS:
        owner,audit = f.assignment(labels,seed,False,.5)
        counts = np.bincount(10*owner+labels,minlength=300).reshape(30,10)
        check(np.all(counts==len(ix)//300),"IID counts")
        strata = np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))
        cal = np.random.default_rng([seed,817]).permutation(len(ix))[:1024]
        marks[seed] = dict(owner=owner,allocation=audit["allocation"],counts=counts,
            widths=[64]*30,stage_channels=[16,32,64],matching_strata=strata,
            partition_sha256=digest(path),calibration_positions=cal,calibration_ids=ids[ix[cal]])
    print("PARTITION",name,{k:len(v) for k,v in parts.items()},digest(path),flush=True)
    return (xx,labels,dd,dev[1],dev[3]),marks


def study(args,folder,doc,z,env,*,prepared=None):
    out = args.out
    cases,rows = {},[]
    # Validate both datasets before launching any GPU trajectories.
    mode = env["mode"]
    if prepared is None:
        check(mode=="HOMO","HS requires verified partitions")
        prepared = {name:prepare(args,folder,doc,name,z) for name in DATASETS}
    check(set(prepared)==set(DATASETS),"Missing dataset")
    for name in DATASETS:
        cpu,marks = prepared.pop(name)
        data = tuple(torch.tensor(a,device="cuda") for a in cpu[:3])+cpu[3:]
        del cpu
        n = len(data[0])
        for seed in SEEDS:
            k = f"{name}-{seed}-{mode}-ResNet20"
            print(env["stage"],k,"clients",30,"rows/client",n//30,flush=True)
            p.trajectory(out,seed,data,marks[seed],env,dataset=name,client_rows=n,mode=mode)
            history = [inspect_round((out/k/f"round-{r:03}.npz").read_bytes(),
                       16,r,data[3],data[4],KEEP,client_size=n//30) for r in range(193)]
            cases[k] = history
            report(out,cases)
            for scope in SCOPES:
                last = [v[scope] for v in history[-32:]]
                mean = np.mean([v["macro_f1"] for v in last])
                rows.append(dict(dataset=name,seed=seed,mode=mode,method="FedAvg",
                    scope=scope,clients=30,rows_per_client=n//30,
                    local_steps=2*((n//30+63)//64),accuracy32=np.mean([v["accuracy"] for v in last]),
                    delivered_macro_f1_32=mean,global_macro_f1_32=mean,
                    worst_class_f1=np.mean([v["per_class"]["f1"] for v in last],axis=0).min()))
            write(out/"baseline.csv",rows)
            print("VALIDATED",len(cases),"/4",rows[-2],flush=True)
        del data
        torch.cuda.empty_cache()
    check(len(cases)==4 and len(list(out.glob("*/round-*.npz")))==772,"Incomplete image baseline")


def main():
    parser = argparse.ArgumentParser()
    for arg in ("out","root","repo","source"):
        parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    args = parser.parse_args()
    out = args.out
    archive = Path(str(out)+".zip")
    here = Path(__file__).resolve().parent
    for repo in (here,args.repo):
        check(not f.git(repo,"status","--porcelain","--untracked-files=no"),"Dirty checkout")
    check(f.git(args.repo,"rev-parse","HEAD")==f.DH,"DataHub revision")
    sha = source_hash(args.source)
    with ZipFile(args.source) as z:
        old = gate(z)
        print("PASS E5.11 hashes, replay, 12 trajectories, 2316 records",sha,flush=True)
        folder,doc = f.handoff(args.root)
        f.bind(args.repo)
        f.c7.base.configure(True)
        check(torch.cuda.device_count()==1,"One visible GPU required")
        runtime = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
            cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
            host=platform.node(),gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK)
        for k,v in runtime.items():
            check(old[k]==v,"Changed runtime "+k)
        env = dict(runtime,commit=f.git(here,"rev-parse","HEAD"),source=sha,producer=PRODUCER,
            source_name=args.source.name,stage="E6.0-A-images",datasets=list(DATASETS),
            mode="HOMO",aggregation="FedAvg",architecture="ResNet-20 Option A",parameters=269722,
            stages=[16,32,64],batch=64,epochs=2,rounds=192,seeds=list(SEEDS),clients=30,
            split_seed=SPLIT_SEED,split=[90,5,5],window=[161,192],reserved_test_accessed=False,
            bn="1024 client-only images for evaluator recalibration",full_participation=True)
        if args.resume:
            check(read(out/"run.json")==env,"Resume mismatch")
        else:
            check(not archive.exists(),"Archive exists")
            out.mkdir(exist_ok=False)
            save(out/"run.json",env)
        if not archive.exists():
            study(args,folder,doc,z,env)
    check(source_hash(args.source)==sha and f.handoff(args.root)[1]==doc,"Inputs changed")
    publish(out,archive)


def publish(out,archive):
    files = {v.relative_to(out).as_posix():digest(v) for v in out.rglob("*")
             if v.is_file() and v.suffix in (".csv",".json",".npz")}
    if not archive.exists():
        tmp = archive.with_suffix(".zip.partial")
        with ZipFile(tmp,"w",ZIP_DEFLATED,compresslevel=1) as z:
            for name in files:
                z.write(out/name,name)
            z.writestr("SHA256.json",encode(files))
        with ZipFile(tmp) as z:
            check(verify(z)==files,"Archive verification")
        tmp.rename(archive)
    with ZipFile(archive) as z:
        check(verify(z)==files, "Archive differs from output")
    print("PASS",archive,sidecar(archive))


if __name__ == "__main__":
    main()
