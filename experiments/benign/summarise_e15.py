"""Summarise E1.5 flags before averaging across trajectories."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

KEYS = ["setting","control","detector","method"]
PAIR = KEYS+["client","width"]
ROUND = KEYS+["round"]


def summarise(out):
    data = pd.read_csv(out/"scores.csv")
    if len(data) != 230400 or data.duplicated(ROUND+["client"]).any():
        raise ValueError("Missing or duplicated observations")
    for k in (1,3,6):
        if not np.allclose(data.groupby(ROUND)[f"top{k}"].sum(),k):
            raise ValueError("Unequal global budgets")
    quota = data[data.method=="separate"].copy()
    quota["method"] = "quota"
    quota["top3"] = quota.quota
    if not np.allclose(quota.groupby(ROUND+["width"]).top3.sum(),1):
        raise ValueError("Invalid quota")
    windows = []
    for start, stop, k in [(1,16,3),(17,24,3),(25,32,3),(17,32,3),(17,32,1),(17,32,6)]:
        scores = pd.concat([data,quota]) if k == 3 else data
        sub = scores[scores["round"].between(start,stop)]
        field = f"top{k}"
        rates = sub.groupby(ROUND+["width"])[field].mean().unstack()
        a = rates.groupby(KEYS).mean().rename(columns={8:"small",16:"medium",32:"large"})
        a["gap"] = a.max(axis=1)-a.min(axis=1)
        a["mean_round_gap"] = (rates.max(axis=1)-rates.min(axis=1)).groupby(KEYS).mean()
        client = sub.groupby(PAIR)[field].sum()
        if (start,stop,k)==(17,32,3):
            client.rename("flags").to_csv(out/"clients.csv")
        n = stop-start+1
        a["half"] = (client>=n/2).groupby(KEYS).sum()
        a["all_rounds"] = (client==n).groupby(KEYS).sum()
        a["unique_clients"] = (client>0).groupby(KEYS).sum()
        a["max_flags"] = client.groupby(KEYS).max()
        windows.append(a.assign(start=start,stop=stop,k=k).reset_index())
    full = pd.concat(windows)
    full.to_csv(out/"windows.csv", index=False)
    late = full.query("start==17 and stop==32 and k==3")
    def report(d, groups):
        return d.groupby(groups).agg(gap=("gap","mean"),worst=("gap","max"),
            round_gap=("mean_round_gap","mean"),half=("half","sum"),always=("all_rounds","sum"),
            unique=("unique_clients","mean"))
    report(late,["detector","method"]).to_csv(out/"detectors.csv")
    report(late,["method"]).to_csv(out/"overview.csv")
    report(late.assign(distribution=late.setting.str.split("-").str[1]),
           ["method","control","distribution"]).to_csv(out/"controls.csv")
    pd.read_csv(out/"timing.csv").groupby(["detector","method"]).microseconds.median().to_csv(out/"median_us.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    summarise(p.parse_args().folder)
