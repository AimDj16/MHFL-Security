"""E2 offline paired evidence evaluation, conditional on archived benign trajectories."""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import sklearn
from joblib import Parallel, delayed, parallel_config
from threadpoolctl import threadpool_limits

from e15 import DETECTORS, FEATURES, WIDTHS, evaluate, load, top
from pilot import PIN

METHODS = ("raw","z","mad","separate")
HEADER = "setting control round detector method condition percent client width affected score top1 top3 top6".split()


def measured_norms(x,w,rng):
    """Sample only the four observed norms, without generating or editing model updates."""
    dims = np.column_stack([909*w,w,10*w,np.full(len(w),10)])
    scale = np.linalg.norm(x,axis=1,keepdims=True)/np.sqrt(dims.sum(axis=1,keepdims=True))
    if np.any(scale<=0):
        raise ValueError("Zero norm")
    return scale*np.sqrt(rng.noncentral_chisquare(dims,(x/scale)**2))


def placement(w,seed):
    ranks = np.zeros(len(w),int)
    for width in WIDTHS:
        ranks[w==width] = np.random.default_rng([seed,202, width]).permutation(10)+1
    return ranks


def one(path,key,mode,plan,out):
    with ZipFile(path) as src:
        rows = [json.loads(l) for l in src.read(f"{key}-{mode}.jsonl").splitlines()]
    _, w = load(rows,plan)
    seed = int(key.split("-")[0])
    ranks = placement(w,seed)
    with (out/f"{key}-{mode}.csv").open("x",newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(HEADER)
        for r,row in enumerate(rows,1):
            clean = np.array([[c["delta_norms"][f] for f in FEATURES]
                              for c in row["clients"] if c["assigned"]])
            noisy = measured_norms(clean,w,np.random.default_rng([seed,203,r]))
            for level in range(4):
                affected = ranks<=level
                x = np.where(affected[:,None],noisy,clean)
                for det in DETECTORS:
                    for method in METHODS:
                        v,_ = evaluate(x,w,method,det,seed*100+r)
                        f = [top(v,k) for k in (1,3,6)]
                        writer.writerows((key,mode,r,det,method,"gaussian" if level else "clean",
                                          level*10,i,w[i],int(affected[i]),v[i],*(a[i] for a in f))
                                         for i in range(30))


def run(source,out,jobs):
    out.mkdir(parents=True,exist_ok=False)
    with ZipFile(source) as src:
        meta=json.loads(src.read("allocation.json"))
    if meta["source"]!=PIN or meta["allocation_policy"]!="observation":
        raise ValueError("Wrong archive")
    args=[(source,key,mode,meta["allocations"][key],out)
          for key in ("42-iid","211-iid","42-skew","211-skew") for mode in ("C0","C1","C2")]
    with threadpool_limits(1),parallel_config(backend="loky",inner_max_num_threads=1):
        Parallel(n_jobs=jobs,verbose=10)(delayed(one)(*a) for a in args)
    (out/"run.json").write_text(json.dumps(dict(sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        python=platform.python_version(),numpy=np.__version__,sklearn=sklearn.__version__,jobs=jobs,
        feature_order=FEATURES,noise_energy_ratio=1,placement_stream=202,noise_stream=203),indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--jobs",type=int,default=1)
    a=p.parse_args()
    run(a.source,a.output,a.jobs)
