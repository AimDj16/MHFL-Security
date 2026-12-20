"""E6.0D.1 B: verify A, qualify client-only transforms and replay ownership."""
import argparse
import csv
import hashlib
import io
import json
import platform
import sys
import zipfile
from pathlib import Path

import numpy as np

import e60d1 as a
from e60d1 import require, digest, write

PIN = "011b5f48bbd376c2c2dd88d4fbe57eca03c1c9dffad3018e2bd8c48655e8862c"
SEEDS = (42, 211)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_source(z):
    names = {"run.json"} | {f"{d}/{p}" for d in a.PINS
                            for p in ["audit.json", *(r+".npy" for r in a.ROLES)]}
    manifest = json.loads(z.read("sha256.json"))
    require(set(manifest) == names and sorted(z.namelist()) == sorted(names | {"sha256.json"}),
            "Stage A inventory")
    for p in names:
        require(sha(z.read(p)) == manifest[p], "Stage A member " + p)
    run = json.loads(z.read("run.json"))
    require(run["datahub"] == a.HUB and run["handoff"] == a.HANDOFF and not run["review"]
            and run["split_key"] == a.KEY and run["reserved_test_accessed"] is False
            and run["training"] is False, "Stage A scope")
    return run


def membership(z, name, train, dev):
    audit = json.loads(z.read(name + "/audit.json"))
    x, y, ids, _, keys = train
    require(audit["pin"] == a.PINS[name] and audit["roles"] == list(a.ROLES)
            and audit["source_order_sha256"] == sha(ids.astype("<i8").tobytes()), "Source order")
    parts = []
    for j, role in enumerate(a.ROLES):
        idx = np.load(io.BytesIO(z.read(f"{name}/{role}.npy")), allow_pickle=False)
        require(idx.dtype == np.dtype("<i8") and idx.ndim == 1 and len(idx)
                and idx[0] >= 0 and idx[-1] < len(y) and np.all(np.diff(idx) > 0)
                and sha(idx.tobytes()) == audit["role_index_sha256"][j]
                and np.bincount(y[idx]).tolist() == audit["class_counts"][j], "Role mismatch")
        parts.append(idx)
    require(np.array_equal(np.sort(np.concatenate(parts)), np.arange(len(y))), "Coverage")
    require(np.unique(ids).size == len(y) and not np.intersect1d(ids, dev[2]).size, "ID overlap")
    ft = a.fingerprints(x)
    for key, other in zip([ft,*keys], [a.fingerprints(dev[0]),*dev[4]], strict=True):
        require(not np.intersect1d(key,other).size, "Development overlap")
    groups = a.components([ft,*keys])
    roles, _ = a.assign(name, y.astype('i8'), groups)
    require(all(np.all(roles[idx] == j) for j,idx in enumerate(parts)), "Group replay")
    return parts, groups


def fit_pixels(raw, idx):
    """Exact integer moments, population standard deviation, NCHW uint8."""
    require(raw.dtype == np.uint8 and raw.ndim == 4 and len(idx)>0, "Pixel input")
    total = np.zeros(raw.shape[1], dtype=np.int64)
    squares = total.copy()
    for start in range(0,len(idx),512):
        part = raw[idx[start:start+512]].astype(np.int64)
        total += part.sum((0,2,3))
        squares += (part*part).sum((0,2,3))
    n = len(idx)*raw.shape[2]*raw.shape[3]
    mean = total/n
    std = np.sqrt(squares/n-mean**2)
    require(np.isfinite(std).all() and (std>0).all(), "Invalid channel variance")
    return dict(mean=(mean/255).tolist(),std=(std/255).tolist(),training_rows=len(idx))


def preprocess(name, root, parts, train, dev):
    idx = parts[0]
    record = dict(dataset=name, required_fit_rows=len(idx), original_train_rows=len(train[1]),
                  clients_sha256=sha(idx.tobytes()), inherited_client_only=False)
    if name in ("ton-iot","5g-nidd"):
        version, meta = (("hpa-v1-r0-n5-float32-v1","N5-parameters.json") if name=="ton-iot"
                         else ("balanced-1301-drop-seq-tcp-n5-float32-v1","preprocessing.json"))
        folder = root/"processed"/name/version
        record.update(status="REVIEW_N5", metadata={p:digest(folder/p) for p in
                      (meta,"provenance.json","schema.json","manifest.json")},
                      reason="Pinned N5 precedes the role split. No client-only fit established.",
                      required="Verify pre-imputation source and fit lineage, refit learned steps on client rows and recheck groups.")
        return record
    from scripts import image_adapter_v1 as adapter
    folder = root/"processed"/name/("dev-v1" if name=="fashion-mnist" else "hpa-dev-v1")
    manifest = root/"reports/image-classification/research_qualification/idqp-05ab-v1"/a.HUB/(name+"-adapter-v1.json")
    spec = json.loads(manifest.read_bytes())
    old = spec["normalisation"]
    raw = np.load(folder/"train.npy", mmap_mode="r", allow_pickle=False)
    require(old["training_rows"] == len(raw) == len(train[1]), "Inherited fit scope")
    stats = fit_pixels(raw,idx)
    require(stats == fit_pixels(raw,idx[::-1]), "Fit replay")
    # Independently recompute channel moments after applying the pinned adapter formula.
    hashes = {}
    for part, positions in zip((*a.ROLES,"development"), (*parts,np.arange(len(dev[1])))):
        pixels = raw if part!="development" else np.load(folder/"development.npy",mmap_mode="r",allow_pickle=False)
        h = hashlib.sha256()
        sums = np.zeros(raw.shape[1])
        squares = sums.copy()
        for start in range(0,len(positions),512):
            z = adapter.transform(pixels[positions[start:start+512]],stats)
            require(z.dtype==np.float32 and np.isfinite(z).all(),"Transform failure")
            h.update(np.ascontiguousarray(z).tobytes())
            if part=="clients":
                sums += z.sum((0,2,3),dtype=float)
                squares += np.square(z,dtype=float).sum((0,2,3))
        if part=="clients":
            n = len(idx)*raw.shape[2]*raw.shape[3]
            require(np.max(abs(sums/n))<1e-5 and np.max(abs(squares/n-1))<1e-5,"Moment check")
        hashes[part] = h.hexdigest()
    record.update(status="PASS_NEW_IMAGE_FIT",client_fit=stats,transformed_sha256=hashes,
                  inherited={k:old[k] for k in ("mean","std","training_rows")},
                  development_flags=int(dev[3].sum()))
    return record


def iid(y,seed,k):
    rng = np.random.default_rng(seed)
    order = rng.permutation(30)
    owner = np.full(len(y),-1)
    start = 0
    for c in rng.permutation(k):
        ids = rng.permutation(np.flatnonzero(y==c))
        owner[ids] = order[(start+np.arange(len(ids)))%30]
        start += len(ids)
    return owner,0.,0


def allocate_alpha(y,seed,k,alpha):
    """Match clean_matrix.skewed, including the 100 fitting sweeps and residual fill."""
    rng = np.random.default_rng(seed)
    totals = np.bincount(y,minlength=k)
    require(len(totals)==k and totals.min()>0,"Invalid class support")
    target = rng.dirichlet(np.full(30,alpha),size=k).T
    with np.errstate(divide="raise",invalid="raise",over="raise"):
        for _ in range(100):
            target *= totals/target.sum(0)
            target *= (len(y)/30)/target.sum(1,keepdims=True)
    err = float(np.abs(target.sum(0)-totals).max())
    cap = np.full(30,len(y)//30)
    cap[rng.permutation(30)[:len(y)%30]] += 1
    owner = np.full(len(y),-1)
    for c in rng.permutation(k):
        rows = rng.permutation(np.flatnonzero(y==c))
        for i in np.argsort(-target[:,c]):
            n = min(len(rows),cap[i],max(0,round(target[i,c])))
            owner[rows[:n]] = i
            rows = rows[n:]
            cap[i] -= n
    fill = int(cap.sum())
    owner[owner<0] = rng.permutation(np.repeat(np.arange(30),cap))
    require(owner.min()==0 and owner.max()==29,"Client ownership")
    return owner,err,fill


def stats(counts):
    p = counts/counts.sum(1,keepdims=True)
    q = counts.sum(0)/counts.sum()
    m = (p+q)/2
    def kl(a,b):
        return (a*np.log2(np.where(a>0,a/b,1))).sum(1)
    return dict(tv=abs(p-q).sum(1)/2,js_bits=(kl(p,m)+kl(q,m))/2,
                entropy_bits=-kl(p,1),missing=(counts==0).sum(1),dominant=p.max(1))


def allocate(y,seed,k,skew):
    owner,err,fill = allocate_alpha(y,seed,k,.1) if skew else iid(y,seed,k)
    require(np.all((owner>=0)&(owner<30)), "Owner range")
    counts = np.bincount(owner*k+y,minlength=30*k).reshape(30,k)
    require(np.ptp(counts.sum(1))<=1 and np.array_equal(counts.sum(0),np.bincount(y)),
            "Client sizes or class totals")
    tv = stats(counts)["tv"]
    ok = (err<=1 and tv.mean()>.1) if skew else (tv.max()<=.005 and np.ptp(counts,axis=0).max()<=1)
    return owner.astype("<i4"), counts, err, fill, bool(ok)


def allocation_files(folder,name,idx,groups,y):
    rows = []
    k = a.SIZES[name][3]
    labels = y[idx].astype("i8")
    group = np.unique(groups[idx],return_inverse=True)[1].reshape(-1)
    for seed in SEEDS:
        tier = np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))
        require(np.array_equal(np.bincount(tier),[10,10,10]),"Tier membership")
        for skew in (False,True):
            policy = "skew" if skew else "IID"
            owner,counts,err,fill,ok = allocate(labels,seed,k,skew)
            require(np.array_equal(owner,allocate(labels,seed,k,skew)[0]),"Ownership replay")
            path = folder/f"{seed}-{policy}.npy"
            np.save(path,owner,allow_pickle=False)
            require(np.array_equal(np.load(path,allow_pickle=False),owner),"Owner readback")
            shared = np.bincount(np.unique(group*30+owner)//30)>1
            s = stats(counts)
            row = dict(dataset=name,seed=seed,policy=policy,alpha=.1 if skew else None,
                       rows=len(idx),min_size=int(counts.sum(1).min()),max_size=int(counts.sum(1).max()),
                       mean_tv=float(s["tv"].mean()),max_tv=float(s["tv"].max()),
                       missing_clients=int((s["missing"]>0).sum()),shared_groups=int(shared.sum()),
                       rows_in_shared=int(shared[group].sum()),ipf_error=err,residual=fill,
                       allocation="PASS" if ok else "REVIEW",owner_sha256=sha(owner.tobytes()))
            write(path.with_suffix(".json"),dict(**row,client_index_sha256=sha(idx.tobytes()),
                  tiers=tier.tolist(),counts=counts.tolist(),
                  tier_counts=[counts[tier==j].sum(0).tolist() for j in range(3)],
                  **{key:v.tolist() for key,v in s.items()}))
            rows.append(row)
            print(name,seed,policy,row["allocation"],"TV",round(row["mean_tv"],6))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("repo","root","source","out"):
        parser.add_argument("--"+arg,type=Path,required=True)
    args=parser.parse_args()
    repo,root,source,out=[p.resolve() for p in (args.repo,args.root,args.source,args.out)]
    code=Path(__file__).resolve().parents[2]
    require(digest(source)==PIN,"Stage A checksum mismatch")
    require(a.git(repo,"rev-parse","HEAD")==a.HUB,"DataHub revision mismatch")
    for path in (code,repo):
        require(not a.git(path,"status","--porcelain","--untracked-files=no"),"Modified checkout")
    require(not any(out.is_relative_to(p) for p in (code,repo,root,source.with_suffix(""))),"Output location")
    require(not any(Path(str(out)+s).exists() for s in ("",".zip",".zip.sha256")),"Choose new output")
    sys.path[:0]=[str(repo/"src"),str(repo)]
    reports,rows=[],[]
    with zipfile.ZipFile(source) as z:
        prior=verify_source(z)
        require(prior["numpy"]==np.__version__ and prior["python"]==platform.python_version(),"Environment drift")
        out.mkdir(parents=True)
        for name in a.PINS:
            folder=out/name
            folder.mkdir()
            train,dev=a.load(name,root)
            parts,groups=membership(z,name,train,dev)
            record=preprocess(name,root,parts,train,dev)
            write(folder/"preprocessing.json",record)
            reports.append(record)
            print(name,record["status"])
            rows.extend(allocation_files(folder,name,parts[0],groups,train[1]))
            del train,dev,parts,groups
    require(len(rows)==16 and digest(source)==PIN,"Incomplete or changed source")
    with (out/"allocations.csv").open("x",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    review=[v["dataset"] for v in reports if v["status"].startswith("REVIEW")]
    allocation_ok=all(v["allocation"]=="PASS" for v in rows)
    write(out/"run.json",dict(source_sha256=PIN,python=platform.python_version(),numpy=np.__version__,
          datahub=a.HUB,host=platform.node(),commit=a.git(code,"rev-parse","HEAD"),
          preprocessing=reports,review=review,allocation_pass=allocation_ok,training=False,
          reserved_test_accessed=False,training_authorised=False))
    a.archive(out)
    print("Preprocessing review:",review)
    if not allocation_ok:
        raise SystemExit("Allocation REVIEW: inspect allocations.csv")
    print("16 allocation checks complete. No training authorised.")


if __name__=="__main__":
    main()
