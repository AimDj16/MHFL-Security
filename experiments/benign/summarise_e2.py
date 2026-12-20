"""Paired E2 metrics. Tied scores use half credit for AUROC and fractional top-k."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from e2 import METHODS, DETECTORS

KEY = ["setting","control","detector","method","round"]
ORDER = ["raw","z","mad","separate","quota"]


def require(test,why):
    if not test:
        raise ValueError(why)


def discrimination(v,labels):
    # Rows are independent ranking problems, one row per round and detector.
    diff = v[:,:,None]-v[:,None,:]
    wins = (diff>0)+.5*(diff==0)
    pos = labels.sum(axis=1)
    auc = (wins*labels[:,:,None]*(~labels[:,None,:])).sum((1,2))/(pos*(v.shape[1]-pos))
    at_least = diff<=0
    precision = (at_least*labels[:,None,:]).sum(2)/at_least.sum(2)
    ap = (precision*labels).sum(1)/pos
    return auc,ap


def quota(v,width):
    q=np.zeros_like(v)
    for w in (8,16,32):
        ix=width==w
        high=np.where(ix,v,-np.inf).max(1,keepdims=True)
        tied=ix & (v==high)
        q+=tied/tied.sum(axis=1,keepdims=True)
    return q


def compute(meta,level,v,clean,labels,width,weights,baseline):
    m=labels.sum(axis=1)
    a,ap=discrimination(v,labels)
    ac,apc=discrimination(clean,labels)
    # The raw reversing-sign control is algebraically identical to this matched clean ranking.
    results=[]
    for k in (1,3,6,"quota"):
        ix=(meta.method=="separate").to_numpy() if k=="quota" else np.ones(len(m),bool)
        if k=="quota":
            f,fc=quota(v,width),quota(clean,width)
            budget=3
        else:
            f,fc=weights[k],baseline[k]
            budget=k
        require(np.allclose(f.sum(axis=1),budget),"Bad flag budget")
        tp=(f*labels).sum(1)
        fp=(f*(~labels)).sum(1)
        r=meta.copy()
        r["percent"],r["budget"]=level,budget
        r["auc"],r["clean_auc"]=a,ac
        r["ap"],r["clean_ap"]=ap,apc
        r["recall"],r["clean_recall"]=tp/m,(fc*labels).sum(1)/m
        r["precision"],r["fpr"]=tp/budget,fp/(30-m)
        r["clean_fpr"]=(fc*(~labels)).sum(1)/(30-m)
        for w in (8,16,32):
            target=labels & (width==w)
            other=(~labels)&(width==w)
            r[f"recall_{w}"]=(f*target).sum(1)/target.sum(1)
            r[f"fpr_{w}"]=(f*other).sum(1)/other.sum(1)
        if k=="quota":
            r["method"]="quota"
        results.append(r[ix])
    return pd.concat(results,ignore_index=True)


def tables(df,reference=None):
    df=df.sort_values(KEY+["percent","client"])
    clean=df[df.percent==0]
    require(len(clean)==32*20*30 and len(df)==4*len(clean),"Incomplete trajectory")
    require(not df.duplicated(KEY+["percent","client"]).any(),"Repeated row")
    require(set(clean.detector)==set(DETECTORS) and set(clean.method)==set(METHODS),"Unexpected methods")
    if reference is not None:
        ref=reference.sort_values(KEY+["client"])
        for field in KEY+["client","width","score","top1","top3","top6"]:
            require(np.array_equal(clean[field].values,ref[field].values),f"E1.5 mismatch: {field}")
    def mat(part,col):
        return part[col].to_numpy().reshape(-1,30)
    meta=clean.iloc[::30][KEY].reset_index(drop=True)
    width=mat(clean,"width")
    benign=mat(clean,"score")
    baseline={k:mat(clean,f"top{k}") for k in (1,3,6)}
    parts=[]
    previous=np.zeros_like(width,bool)
    for level in (10,20,30):
        d=df[df.percent==level]
        for col in KEY+["client","width"]:
            require(np.array_equal(d[col].values,clean[col].values),"Unmatched replay")
        affected=mat(d,"affected").astype(bool)
        require((affected==affected[0]).all() and (affected>=previous).all(),"Inconsistent placement")
        for w in (8,16,32):
            require(((affected & (width==w)).sum(1)==level//10).all(),"Unbalanced placement")
        previous=affected
        weights={k:mat(d,f"top{k}") for k in (1,3,6)}
        parts.append(compute(meta,level,mat(d,"score"),benign,affected,width,weights,baseline))
    return pd.concat(parts,ignore_index=True)


def summarise(folder,ref=None):
    require((folder/"run.json").exists(),"Wait for scoring to finish")
    if ref is not None:
        require(json.loads((ref/"run.json").read_text())["sha256"]==
                json.loads((folder/"run.json").read_text())["sha256"],"Input hash mismatch")
        old=pd.read_csv(ref/"scores.csv",float_precision="round_trip")
    clips=[]
    for s in ("42-iid","211-iid","42-skew","211-skew"):
        for c in ("C0","C1","C2"):
            df=pd.read_csv(folder/f"{s}-{c}.csv",float_precision="round_trip")
            clips.append(tables(df,None if ref is None else old[(old.setting==s)&(old.control==c)]))
    data=pd.concat(clips,ignore_index=True)
    data["window"]=np.where(data["round"]<=16,"early","late")
    data["distribution"]=data.setting.str.split("-").str[1]
    data["auc_lift"]=data.auc-data.clean_auc
    data["recall_lift"]=data.recall-data.clean_recall
    data.to_csv(folder/"rounds.csv",index=False)
    keys=["window","budget","setting","control","detector","method","percent","distribution"]
    tr=data.drop(columns="round").groupby(keys,as_index=False).mean(numeric_only=True)
    for k in ("recall","fpr"):
        tr[k+"_gap"]=np.ptp(tr[[f"{k}_{w}" for w in (8,16,32)]].values,axis=1)
    tr.to_csv(folder/"trajectories.csv",index=False)
    late=tr[(tr.window=="late")&(tr.budget==3)]
    for filename,frame,extra in [("overview",late,[]),("prevalence",late,["percent"]),
                ("detectors",late,["detector"]),("controls",late,["control","distribution"]),
                ("sensitivity",tr,["window","budget","percent"])]:
        frame.groupby(extra+["method"]).mean(numeric_only=True).to_csv(folder/(filename+".csv"))
    print("Verified",len(data),"round-level evaluations. E1.5 score check:",ref is not None)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--e15",type=Path)
    args=p.parse_args()
    summarise(args.folder,args.e15)
