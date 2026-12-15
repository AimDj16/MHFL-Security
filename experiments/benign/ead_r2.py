"""Offline EAD-FL voting for E2.2. Scores never enter aggregation."""
import argparse
import json
import platform
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from joblib import Parallel, delayed, parallel_config
from threadpoolctl import threadpool_limits

from e15 import transform, score, top, WIDTHS
from e12 import read

ORDER=("LOF","IF","kNN","PCA","OCSVM")


def fit(x,seed,engine,gamma):
    if engine=="pyod":
        from pyod.models.lof import LOF
        from pyod.models.iforest import IForest
        from pyod.models.knn import KNN
        from pyod.models.pca import PCA
        from pyod.models.ocsvm import OCSVM
        models=[LOF(n_neighbors=5,contamination=gamma),
                IForest(n_estimators=64,n_jobs=1,random_state=seed,contamination=gamma),
                KNN(n_neighbors=5,contamination=gamma),
                PCA(n_components=2,random_state=seed,contamination=gamma),
                OCSVM(contamination=gamma)]
        return np.stack([m.fit(x).decision_scores_ for m in models])
    return np.stack([score(x,k,seed) for k in ORDER])


def classify(scores,gamma):
    if not np.isfinite(scores).all():
        raise ValueError("Nonfinite detector output")
    return scores>np.percentile(scores,100*(1-gamma),axis=1,keepdims=True)


def ensemble(values,refit):
    """One count-disagreement calibration per panel, reset for each independent round."""
    initial=classify(values,.2)
    rerun=None
    decisions={}
    for n in (3,5):
        changed=np.ptp(initial[:n].sum(axis=1))>0
        if changed:
            if rerun is None:
                rerun=classify(refit(.3),.3)
            panel=rerun[:n]
        else:
            panel=initial[:n]
        votes=panel.sum(0)
        for rule,limit in (("Maj",n//2+1),("Str",n)):
            decisions[f"{n}-{rule}"]=(votes,votes>=limit,.3 if changed else .2)
    return decisions


def screen(x,w,method,seed,engine):
    z=transform(x,w,method)
    scores=np.zeros((5,len(w)))
    votes={}
    groups=[np.flatnonzero(w==v) for v in WIDTHS] if method=="separate" else [np.arange(len(w))]
    for ids in groups:
        def train(gamma):
            return fit(z[ids],seed,engine,gamma)
        values=train(.2)
        scores[:,ids]=values
        for name,(count,flag,gamma) in ensemble(values,train).items():
            a=votes.setdefault(name,np.zeros((3,len(w))))
            a[:,ids]=np.stack([count,flag,np.full(len(ids),gamma)])
    return scores,votes


def methods_for(mode):
    if mode == "H0":
        return ("raw",)
    return ("separate",) if mode=="C2" else ("raw","z","mad","separate")


def trajectory(path,engine,field="features"):
    key,mode=path.stem.rsplit("-",1)
    seed=int(key.split("-")[0])
    rows=read(path)
    records=[]
    for r,entry in enumerate(rows,1):
        if entry["round"]!=r:
            raise ValueError("Round mismatch")
        w=np.array(entry["widths"])
        for condition,features in entry[field].items():
            case,pct=condition.split("-")
            mask=np.array(entry["ranks"])<=int(pct)//10
            methods=methods_for(mode)
            for method in methods:
                scores,votes=screen(np.array(features),w,method,100*seed+r,engine)
                df=pd.DataFrame(dict(setting=key,control=mode,round=r,condition=case,
                    percent=int(pct),method=method,client=np.arange(30),width=w,affected=mask.astype(int)))
                for name,v in zip(ORDER,scores):
                    df[name]=v
                    df[name+"_top3"]=top(v,3)
                for name,(v,b,g) in votes.items():
                    df[name+"_count"]=v.astype(int)
                    df[name]=b.astype(int)
                    df[name+"_gamma"]=g
                records.append(df)
    return pd.concat(records,ignore_index=True)


def summarise(data):
    keys=["setting","control","condition","percent","method","window"]
    frames=[]
    for rule in ("3-Maj","3-Str","5-Maj","5-Str"):
        f=data[keys+["width","client","affected",rule,rule+"_gamma"]].copy()
        f["tp"]=f[rule]*f.affected
        f["fp"]=f[rule]*(1-f.affected)
        f["adjusted"]=(f[rule+"_gamma"]>.2).astype(int)
        def rates(k):
            a=f.groupby(k).agg(n=("affected","size"),positive=("affected","sum"),
                flagged=(rule,"sum"),tp=("tp","sum"),fp=("fp","sum"),calibration=("adjusted","mean"))
            a["recall"]=a.tp/a.positive
            a["fpr"]=a.fp/(a.n-a.positive)
            a["precision"]=(a.tp/a.flagged).where(a.positive>0)
            a["flag_rate"]=a.flagged/a.n
            return a
        a=rates(keys)
        for field in ("recall","fpr"):
            b=rates(keys+["width"])[field].unstack().reindex(columns=WIDTHS)
            for w in WIDTHS:
                a[f"{field}_{w}"]=b[w]
            a[field+"_gap"]=(b.max(axis=1)-b.min(axis=1)).where(b.count(axis=1)>1)
        frames.append(a.assign(rule=rule).reset_index())
    result=pd.concat(frames,ignore_index=True)
    # Pair each designated set with its original clean decisions.
    idx=["setting","control","round","method","client"]
    rules=["3-Maj","3-Str","5-Maj","5-Str"]
    base=data.loc[data.condition=="clean",idx+rules]
    pairs=data.loc[data.affected==1,idx+["percent","condition","window"]].merge(
        base,on=idx,validate="many_to_one",how="left")
    if pairs[rules].isna().any().any():
        raise ValueError("Missing clean decision")
    matched=pairs.groupby(keys)[rules].mean().reset_index().melt(
        id_vars=keys,var_name="rule",value_name="clean_recall")
    result=result.merge(matched,on=keys+["rule"],how="left",validate="one_to_one")
    result["recall_lift"]=result.recall-result.clean_recall
    return result


def run(source,out,jobs,engine,field="features"):
    import sklearn
    meta=json.loads((source/"verified.json").read_text())
    if field == "magnitudes" and not meta.get("propagated"):
        raise ValueError("Magnitude scoring requires --attacks replay")
    if meta.get("propagated"):
        meta["scored_field"] = field
    if out.exists() or Path(str(out)+".zip").exists() or source.resolve() in out.resolve().parents:
        raise FileExistsError("Use a fresh output outside the verified replay")
    out.mkdir(parents=True)
    controls = meta.get("controls", ("C0","C1","C2"))
    paths=[source/f"{seed}-{dist}-{c}.jsonl" for seed in (42,211)
           for dist in ("iid","skew") for c in controls]
    with threadpool_limits(1),parallel_config(backend="loky",inner_max_num_threads=1):
        data=pd.concat(Parallel(n_jobs=jobs,verbose=10)(
            delayed(trajectory)(f,engine,field) for f in paths),ignore_index=True)
    n=2 if meta["source"]=="synthetic" else 32
    conditions = 1 + len(meta["attacks"])*len(meta["percentages"]) if meta.get("propagated") else 7
    if len(data)!=4*sum(len(methods_for(c)) for c in controls)*n*conditions*30:
        raise ValueError("Incomplete score grid")
    data["window"]=np.where(data["round"]<=n//2,"early","late")
    data.to_csv(out/"decisions.csv",index=False)
    a=summarise(data)
    a.to_csv(out/"trajectory.csv",index=False)
    a[a.window=="late"].groupby(["control","condition","percent","method","rule"])[
        ["recall","clean_recall","recall_lift","precision","fpr","recall_gap","fpr_gap","flag_rate","calibration"]].mean().to_csv(out/"summary.csv")
    meta.update(engine=engine,python=platform.python_version(),sklearn=sklearn.__version__,numpy=np.__version__)
    if engine=="pyod":
        from importlib.metadata import version
        meta["pyod"]=version("pyod")
    (out/"run.json").write_text(json.dumps(meta,indent=2))
    with ZipFile(str(out)+".zip","x",compression=8) as bundle:
        for p in out.iterdir():
            bundle.write(p,p.name)
        for p in paths:
            bundle.write(p,"features/"+p.name)
        bundle.write(source/"verified.json","features/verified.json")
    print("Verified score grid",len(data),str(out)+".zip")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--jobs",type=int,default=1)
    p.add_argument("--engine",choices=("sklearn","pyod"),default="sklearn")
    p.add_argument("--magnitudes", action="store_true", help="Score full submitted block norms")
    args=p.parse_args()
    run(args.source,args.output,args.jobs,args.engine,"magnitudes" if args.magnitudes else "features")
