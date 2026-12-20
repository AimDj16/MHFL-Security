"""Benign Fashion-MNIST pilot. Read the two official training IDX archives only."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import struct
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from pilot import allocate, run
from run_e13 import experiment, require
from run_study import preflight
from e12 import read

FILES = {
    "train-images-idx3-ubyte.gz": ("8d4fb7e6c68d591d4c3dfef9ec88bf0d", (2051,60000,28,28)),
    "train-labels-idx1-ubyte.gz": ("25c81989df183df01b3e8a0aad5dffbe", (2049,60000)),
}
URLS = ("https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/",
        "https://storage.googleapis.com/tensorflow/tf-keras-datasets/")


def fetch(name, digest, cache, root):
    target=cache/name
    locations=[target]
    if root is not None:
        for folder in (root/"raw"/"fashion-mnist",root):
            if folder.is_dir():
                locations.append(folder/name)
                if folder != root:
                    locations.extend(folder.rglob(name))
    for f in locations:
        if f.is_file():
            raw=f.read_bytes()
            if hashlib.md5(raw).hexdigest()==digest:
                return raw
            if f==target:
                raise ValueError(f"Invalid cached file {target}. Use a fresh cache.")
    errors=[]
    for url in URLS:
        try:
            with urlopen(url+name,timeout=90) as response:
                raw=response.read(32000000)
            require(hashlib.md5(raw).hexdigest()==digest,"Unexpected Fashion-MNIST checksum")
        except (OSError,ValueError) as exc:
            errors.append(str(exc))
            continue
        cache.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:
            f.write(raw)
        return raw
    raise RuntimeError(f"{name}: {errors}")


def split(images,y):
    require(images.shape==(60000,784) and y.shape==(60000,) and
            np.array_equal(np.bincount(y),np.full(10,6000)),"Invalid training population")
    rng=np.random.default_rng(211)
    byclass=np.stack([rng.permutation(np.flatnonzero(y==i)) for i in range(10)])
    train=rng.permutation(byclass[:,600:].ravel())
    val=rng.permutation(byclass[:,:600].ravel())
    require(np.unique(np.r_[train,val]).size==60000,"Split overlap")
    return (images[train].astype("f4")/np.float32(255),y[train],
            images[val].astype("f4")/np.float32(255),y[val],
            hashlib.sha256(val.astype("<i4").tobytes()).hexdigest())


def data(args):
    decoded=[]
    for name,(digest,header) in FILES.items():
        blob=gzip.decompress(fetch(name,digest,args.cache,args.root))
        require(blob.startswith(struct.pack(">"+"I"*len(header),*header)),"Wrong IDX header")
        decoded.append(np.frombuffer(blob,dtype=np.uint8,offset=4*len(header)))
    return split(decoded[0].reshape(60000,784),decoded[1].astype("int64"))


def study(args):
    out=args.output
    archive=Path(str(out)+".zip")
    if out.exists() or archive.exists():
        raise FileExistsError("Use a new output path")
    info=preflight(args.device)
    if args.smoke:
        rng=np.random.default_rng(8)
        x=rng.random((1200,784),dtype=np.float32)
        dev=rng.random((150,784),dtype=np.float32)
        y,labels=np.arange(1200)%10,np.arange(150)%10
        fingerprint="synthetic"
    else:
        x,y,dev,labels,fingerprint=data(args)
    rounds=2 if args.smoke else 32
    info.update(source="synthetic" if args.smoke else "Fashion-MNIST",train=len(y),
                development=len(labels),validation_hash=fingerprint,rounds=rounds,
                allocations={},input_dim=784,policy="observation",split_seed=211)
    out.mkdir(parents=True)
    (out/"diagnostics").mkdir()
    table=[]
    for seed in (42,211):
        strata=np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))
        for skew in (False,True):
            key=f"{seed}-{'skew' if skew else 'iid'}"
            clients,plan=allocate(y,np.arange(len(y)),seed,skew)
            require(plan["mean_tv"]>.1 if skew else plan["max_tv"]<.005,"Check label allocation")
            info["allocations"][key]=dict(plan,strata=strata.tolist())
            initial=None
            for rolling in (False,True):
                tag="C0" if rolling else "FedAvg"
                print(key,tag,flush=True)
                path=out/(key+("-FedRolex.jsonl" if rolling else "-FedAvg.jsonl"))
                run(x,y,dev,labels,clients,strata,seed,rolling,rounds,path,
                    diagnostics=rolling,device=args.device)
                rows=read(path)
                require([v["round"] for v in rows]==list(range(rounds+1)) and
                        rows[0]["allocation"]==plan["allocation"],"Invalid trajectory")
                initial=initial or rows[0]["initial"]
                require(initial==rows[0]["initial"],"Mismatched parent")
                for row in rows[1:]:
                    require([c["client"] for c in row["clients"]]==list(range(30)),"Missing client")
                    table.append((key,tag,row["round"],32,row["macro_f1"]))
            for mode in ("C1","C2"):
                print(key,mode,flush=True)
                history=experiment(x,y,dev,labels,clients,strata,seed,mode,out,key,out,device=args.device)
                for row in history:
                    for w,f1 in row["dev_f1_after"].items():
                        table.append((key,mode,row["round"],w,f1))
    require(len(table)==24*rounds and all(0<=t[-1]<=1 for t in table),"Invalid development scores")
    (out/"fashion.json").write_text(json.dumps(info,indent=2))
    with (out/"development.csv").open("x",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["setting","control","round","evaluated_width","macro_f1"])
        writer.writerows(table)
    with ZipFile(archive,"x",compression=ZIP_DEFLATED) as z:
        for path in out.rglob("*"):
            if path.is_file():
                z.write(path,path.relative_to(out))
    print("PASS",info["source"],len(table),"development measurements",archive)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--device",choices=("cpu","cuda"),default="cuda")
    p.add_argument("--smoke",action="store_true",help="Synthetic wiring check only")
    p.add_argument("--root",type=Path)
    p.add_argument("--cache",type=Path,default=Path.home()/".cache"/"mhfl-fashion")
    p.add_argument("--output",type=Path,required=True)
    study(p.parse_args())
