"""E6.0D.2 clean IID FedAvg, PC02. Use the frozen B.2 representation."""
import argparse
import hashlib
import io
import json
import platform
import subprocess
from contextlib import ExitStack
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import optimise as opt
from homo_clean import check, save, partition

PINS = {
    "E60D1-Partitions-20261217-175847-376.zip":"011b5f48bbd376c2c2dd88d4fbe57eca03c1c9dffad3018e2bd8c48655e8862c",
    "E60D1B-20261217-181113-031.zip":"22ae922bc3b986caf6a3704ab79e5bfc1cbc0d5df6b5483e34b7f457fc2a2acb",
    "E60D1B2-20261217-182114-984.zip":"29faea9958c95312d5435b1b74730e3bfc2027273f6ef7bd4c0be5fa0dd75548",
    "E4-Optimisation-20261216-171602.zip":"7b75bc93c10def188dc93668b06cea09bf0657ba66fdf1e0333f717898c705f0",
    "B2-width-20261217-182346-118578.json":"29bf5d005afcaea18ff67316f000295d6068dd034438defccb3a74972ea927d9",
}
SPEC = {"5g-nidd":(851090,765981,121609,89,9,"base"),
        "ton-iot":(147701,132931,21110,881,10,"epochs5")}


def verify(root):
    for name,pin in PINS.items():
        check(opt.digest(root/name)==pin,"Missing or changed input "+name)
    print("Five input hashes verified",flush=True)


def select(parts,n,count):
    idx,kd,val=parts
    check(all(p.ndim==1 and p.dtype.kind=="i" and len(p)>0 for p in parts)
          and len(idx)==count and np.array_equal(np.sort(np.concatenate(parts)),np.arange(n)),
          "Role overlap or incomplete coverage")
    return idx


def owners(y,groups,seed,k,expected):
    ids,audit=partition(y,groups,seed,k)
    check(len(ids)==30 and expected.shape==y.shape and
          all(np.array_equal(ix,np.flatnonzero(expected==i)) for i,ix in enumerate(ids))
          and hashlib.sha256(expected.astype("<i4").tobytes()).hexdigest()==audit["allocation"],
          "Stage B ownership drift")
    return audit["allocation"]


def dataset(zips,d):
    a,b,c,e4=zips
    n,count,dev,w,k,key=SPEC[d]
    def arr(z,name):
        return np.load(io.BytesIO(z.read(f"{d}/{name}.npy")),allow_pickle=False)
    idx=select([arr(a,r) for r in ("clients","kd","validation")],n,count)
    fit=json.loads(c.read(d+"/fit.json"))
    check(hashlib.sha256(idx.tobytes()).hexdigest()==fit["client_index_sha256"],"Fit rows")
    x=arr(c,"train_features")[idx]
    y=arr(c,"train_labels").reshape(-1)[idx].astype("i8")
    dx=arr(c,"development_features")
    dy=arr(c,"development_labels").reshape(-1).astype("i8")
    groups=arr(c,"groups_train_then_development")[:n][idx]
    for xx,yy,size in ((x,y,count),(dx,dy,dev)):
        check(xx.dtype==np.float32 and xx.shape==(size,w) and np.isfinite(xx).all()
              and yy.shape==(size,) and np.array_equal(np.unique(yy),np.arange(k)),"Population mismatch")
    names=None
    for seed in (42,211):
        ref=json.loads(e4.read(f"{d}-{seed}-IID-{key}/manifest.json"))
        check(ref["architecture"]==opt.MODELS[d] and ref["settings"]==list(opt.POLICIES[key])
              and len(ref["classes"])==k and names in (None,ref["classes"]),"E4 policy mismatch")
        names=ref["classes"]
        print(d,seed,owners(y,groups,seed,k,arr(b,f"{seed}-IID")),flush=True)
    return x,y,dx,dy,groups,names,list(PINS.values())[2]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--resume",action="store_true")
    args=p.parse_args()
    out=args.out.resolve()
    root=out.parent
    dest=Path(str(out)+".zip")
    check(not dest.exists() and out.exists()==args.resume,"Existing archive or incorrect resume")
    opt.configure_device("cuda")
    env=dict(device="cuda",rounds=192,host=platform.node(),python=platform.python_version(),
             numpy=np.__version__,torch=str(opt.torch.__version__),fedagghub=opt.fedagghub.__version__,
             gpu=opt.torch.cuda.get_device_name(0),inputs=PINS,
             commit=subprocess.check_output(["git","-C",str(Path(__file__).parent),"rev-parse","HEAD"],text=True).strip())
    check((env["python"],env["numpy"],env["torch"],env["fedagghub"])==
          ("3.14.6","2.3.5","2.14.1+cu130","0.1.0.dev8"),"PC02 E4 environment mismatch")
    verify(root)
    if args.resume:
        check(opt.read(out/"run.json")==env,"Resume context changed")
    else:
        out.mkdir()
        save(out/"run.json",env)
    rows=[]
    with ExitStack() as stack:
        zips=[stack.enter_context(ZipFile(root/n)) for n in PINS if n.endswith(".zip")]
        for d,spec in SPEC.items():
            data=dataset(zips,d)
            for seed in (42,211):
                print("Starting",len(rows)+1,"of 4",d,seed,flush=True)
                row=opt.run_one(out,data,d,seed,spec[-1],"IID",env,None)
                check(len(list((out/row["experiment"]).glob("round-*.npz")))==193,"Checkpoint count")
                rows.append(row)
                opt.write(out/"summary.csv",rows)
            del data
    opt.analyse(out,[r["experiment"] for r in rows],phase="training")
    verify(root)
    tmp=out.with_suffix(".partial")
    with ZipFile(tmp,"x",ZIP_DEFLATED) as z:
        for path in sorted(out.rglob("*")):
            if path.is_file():
                z.write(path,path.relative_to(out).as_posix())
    with ZipFile(tmp) as z:
        check(z.testzip() is None and sum(n.endswith(".npz") for n in z.namelist())==772,"Archive verification")
    tmp.rename(dest)
    sha=opt.digest(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        print(sha,dest.name,file=f)
    print("PASS 4 trajectories, 772 checkpoints",dest,sha)


if __name__=="__main__":
    main()
