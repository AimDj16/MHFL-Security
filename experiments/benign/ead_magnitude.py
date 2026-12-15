"""Matched EAD-FL voting reference for archived E2.1 scikit-learn scores."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from ead_r2 import ORDER, ensemble, summarise


def magnitude(path):
    scores=pd.read_csv(path,float_precision="round_trip")
    keys=["setting","control","round","condition","percent","method"]
    index=keys+["client","width","affected"]
    a=scores.pivot(index=index,columns="detector",values="score")[list(ORDER)].reset_index()
    if len(a)!=32*4*4*30:
        raise ValueError("Incomplete E2.1 scores")
    groups=[]
    for fields,g in a.groupby(keys):
        if fields[1]=="C2" and fields[-1]!="separate":
            continue
        for _,block in (g.groupby("width") if fields[-1]=="separate" else [(None,g)]):
            block=block.copy()
            v=block[list(ORDER)].to_numpy().T
            # E1.5 score estimators do not depend on the voting threshold.
            for name,(_,b,gamma) in ensemble(v,lambda _:v).items():
                block[name]=b.astype(int)
                block[name+"_gamma"]=gamma
            groups.append(block)
    df=pd.concat(groups,ignore_index=True)
    df["window"]=np.where(df["round"]<=16,"early","late")
    return summarise(df)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    if args.out.resolve().is_relative_to(args.source.resolve()):
        raise ValueError("Use a separate output")
    args.out.mkdir(parents=True,exist_ok=False)
    data=pd.concat([magnitude(args.source/f"{s}-{d}-{c}.csv") for s in (42,211)
                    for d in ("iid","skew") for c in ("C0","C1","C2")],ignore_index=True)
    data.to_csv(args.out/"trajectory.csv",index=False)
    data[data.window=="late"].groupby(["control","condition","percent","method","rule"])[
        ["recall","clean_recall","recall_lift","precision","fpr","recall_gap","fpr_gap","flag_rate","calibration"]].mean().to_csv(args.out/"summary.csv")
    (args.out/"source.json").write_text(json.dumps(json.loads((args.source/"run.json").read_text()),indent=2))
