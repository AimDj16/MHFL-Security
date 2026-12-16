"""PC02 clean allocation qualification. No training or reserved evaluation data."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
from convergence import write

SOURCE = "960aa9d9850e6ff011979afddfb923be815e2e9e928f936ca31d9d99c0e1b631"
GRID = (.5,.3,.1,.05,.01)


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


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


def training(root,dataset,manifest):
    if dataset=="ton-iot":
        from datahub.adapters.tabular import ton_iot_n5 as adapter
        loader = adapter.load_ton_iot_n5
    else:
        from datahub.adapters.tabular import five_g_nidd_n5 as adapter
        loader = adapter.load_5g_nidd_n5
    require(adapter.MANIFEST_SHA256==manifest["manifest"],"Manifest mismatch")
    pop = loader(root,category="processed")
    require(list(pop.schema.class_names)==manifest["classes"],"Class order mismatch")
    batch = pop.get_partition("train").batch
    return np.asarray(batch.labels).reshape(-1).astype("int64"),np.asarray(batch.group_ids).reshape(-1).copy()


def study(z,out,root):
    summary,clients,architectures,coverage = [],[],[],[]
    def get(key,file):
        return json.loads(z.read(key+"/"+file+".json"))
    for dataset in ("ton-iot","5g-nidd"):
        first = dataset+"-42-HM"
        manifest = get(first,"manifest")
        labels = manifest["classes"]
        k = len(labels)
        totals = np.array(get(first,"allocation")["counts"]).sum(0)
        if root:
            y,groups = training(root,dataset,manifest)
            require(np.array_equal(np.bincount(y),totals) and len(groups)==len(y),"Training support mismatch")
            _,inv = np.unique(groups,return_inverse=True)
            from homo_clean import partition
        else:
            # Class-major surrogate ordering only. No claims of real row membership.
            y = np.repeat(np.arange(k),totals)
        for seed in (42,211):
            key = f"{dataset}-{seed}-"
            iid,hs,hsm = [get(key+c,"allocation") for c in ("HM","HS","HSM")]
            require(hs["allocation"]==hsm["allocation"] and hs["counts"]==hsm["counts"],"Unpaired skew")
            strata = np.array(iid["strata"])
            require(iid["strata"]==hsm["strata"] and np.array_equal(
                strata,np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))),"Width mismatch")
            for alpha in (None,*GRID):
                tag = "IID" if alpha is None else str(alpha)
                ref = iid if alpha is None else hs if alpha==.5 else None
                err,fill = None,None
                if alpha is not None:
                    owner,err,fill = allocate_alpha(y,seed,k,alpha)
                elif root:
                    ids,_ = partition(y,groups,seed,k)
                    owner = np.full(len(y),-1)
                    for i,index in enumerate(ids):
                        owner[index] = i
                shared = shared_rows = sha = None
                if root or ref is None:
                    counts = np.bincount(owner*k+y,minlength=30*k).reshape(30,k)
                else:
                    counts = np.array(ref["counts"])
                if root:
                    sha = hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
                    if ref:
                        require(sha==ref["allocation"] and counts.tolist()==ref["counts"],"Historical mismatch "+key+tag)
                    split = np.bincount(np.unique(inv*30+owner)//30)>1
                    shared,shared_rows = int(split.sum()),int(split[inv].sum())
                    np.save(out/(key+tag+".npy"),owner.astype("<i4"),allow_pickle=False)
                    status = "replayed" if ref else "exact"
                elif ref:
                    status = "archived"
                    sha,shared,shared_rows = (ref[x] for x in ("allocation","shared_feature_groups","rows_in_shared_groups"))
                else:
                    status = "proxy"
                sizes = counts.sum(1)
                require(np.array_equal(counts.sum(0),totals) and sizes.min()>0 and np.ptp(sizes)<=1,"Invalid totals")
                s = stats(counts)
                info = dict(dataset=dataset,seed=seed,alpha=tag,status=status)
                tv = s["tv"]
                row = dict(**info,mean_tv=tv.mean(),median_tv=np.median(tv),p95_tv=np.percentile(tv,95),
                    max_tv=tv.max(),mean_js_bits=s["js_bits"].mean(),mean_entropy=s["entropy_bits"].mean(),
                    missing_clients=int((s["missing"]>0).sum()),mean_missing=s["missing"].mean(),
                    mean_dominant=s["dominant"].mean(),min_size=sizes.min(),max_size=sizes.max(),
                    shared_groups=shared,rows_shared=shared_rows,ipf_max_error_rows=err,residual_rows=fill,
                    review="IPF" if err is not None and err>1 else "",allocation_sha256=sha)
                summary.append(row)
                print(dataset,seed,tag,status,"TV",round(tv.mean(),6),"missing clients",row["missing_clients"],
                      "residual",fill,row["review"],flush=True)
                for i in range(30):
                    clients.append(dict(**info,client=i,width=8*2**int(strata[i]),size=sizes[i],
                                        **{key:v[i] for key,v in s.items()}))
                ac = np.stack([counts[strata==i].sum(0) for i in range(3)])
                for i in range(3):
                    architectures.append(dict(**info,width=8*2**i,size=ac[i].sum(),tv=stats(ac)["tv"][i],
                                              missing=int((ac[i]==0).sum())))
                for i in range(30):
                    for j,label in enumerate(labels):
                        coverage.append(dict(**info,client=i,width=8*2**int(strata[i]),label=label,
                                             count=counts[i,j],proportion=counts[i,j]/sizes[i]))
    require(len(summary)==24,"Incomplete grid")
    for name,rows in [("summary",summary),("clients",clients),("architectures",architectures),("class_counts",coverage)]:
        write(out/(name+".csv"),rows)
    means = []
    for d in ("ton-iot","5g-nidd"):
        last = None
        for a in ["IID",*map(str,GRID)]:
            pair = [r for r in summary if r["dataset"]==d and r["alpha"]==a]
            avg = {f:float(np.mean([r[f] for r in pair])) for f in
                   ("mean_tv","mean_js_bits","mean_entropy","missing_clients","mean_dominant")}
            means.append(dict(dataset=d,alpha=a,status=pair[0]["status"],**avg,
                tv_change=None if last is None else avg["mean_tv"]-last,
                review="IPF" if any(r["review"] for r in pair) else ""))
            last = avg["mean_tv"]
    write(out/"means.csv",means)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("output",type=Path)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--root",type=Path)
    mode.add_argument("--preview",action="store_true")
    args = p.parse_args()
    require(digest(args.archive)==SOURCE,"Unexpected clean matrix SHA256")
    out = args.output
    archive = Path(str(out)+".zip")
    require(not archive.exists(),"Existing archive")
    out.mkdir(parents=True,exist_ok=False)
    with ZipFile(args.archive) as z:
        study(z,out,args.root)
    label = "PREVIEW ONLY" if args.preview else "EXACT ALLOCATIONS"
    (out/"protocol.json").write_text(json.dumps(dict(mode=label,numpy=np.__version__,python=platform.python_version(),
        source=SOURCE,runner=digest(Path(__file__)),grid=GRID,seeds=[42,211],clients=30,ipf_iterations=100,
        review="IPF flags pre-rounding class total deviations above one row. Inspect residual fill.",
        preview="Proxy uses class-major ordering. Actual residual placement and missing classes may differ.",
        ownership="Exact NPY files are int32 client IDs in adapter training order. Widths apply to HM/HSM.",
        scope="Allocation only. No model training."),indent=2),encoding="utf8")
    hashes = {f.name:digest(f) for f in out.iterdir() if f.is_file()}
    tmp = Path(str(archive)+".partial")
    with ZipFile(tmp,"x",ZIP_DEFLATED) as z:
        for key in hashes:
            z.write(out/key,key)
        z.writestr("SHA256.json",json.dumps(hashes))
    with ZipFile(tmp) as z:
        require(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in hashes.items()),"ZIP verification")
    tmp.rename(archive)
    print(label,archive,digest(archive))


if __name__=="__main__":
    main()
