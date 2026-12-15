"""E1.5 offline benign scoring with one global budget and a quota sensitivity."""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
from time import perf_counter_ns
from zipfile import ZipFile

import numpy as np
import sklearn
from joblib import Parallel, delayed, parallel_config
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor, NearestNeighbors
from sklearn.svm import OneClassSVM
from threadpoolctl import threadpool_limits

from e14 import load, standard
from pilot import PIN

WIDTHS = (8, 16, 32)
FEATURES = ("0.weight", "0.bias", "2.weight", "2.bias")
DETECTORS = ("LOF", "kNN", "PCA", "OCSVM", "IF")


def transform(x, w, mode):
    if mode in ("raw", "separate"):
        return x
    z = np.empty_like(x)
    for width in WIDTHS:
        ix = w == width
        z[ix] = np.column_stack([standard(v, v, mode == "mad") for v in x[ix].T])
    return z


def score(x, detector, seed):
    if detector == "LOF":
        m = LocalOutlierFactor(n_neighbors=5, algorithm="brute").fit(x)
        return -m.negative_outlier_factor_
    if detector == "kNN":
        m = NearestNeighbors(n_neighbors=5, algorithm="brute").fit(x)
        return m.kneighbors()[0][:, -1]
    if detector == "PCA":
        m = PCA(n_components=2, svd_solver="full").fit(x)
        return np.linalg.norm(x-m.inverse_transform(m.transform(x)), axis=1)
    if detector == "OCSVM":
        m = OneClassSVM(nu=.1, kernel="rbf", gamma="scale").fit(x)
        return -m.score_samples(x)
    if detector != "IF":
        raise ValueError(detector)
    m = IsolationForest(n_estimators=64, random_state=seed, n_jobs=1).fit(x)
    return -m.score_samples(x)


def top(v, k):
    cut = np.sort(v)[-k]
    high, ties = v > cut, v == cut
    return high + ties*((k-high.sum())/ties.sum())


def evaluate(x, w, mode, detector, seed):
    start = perf_counter_ns()
    z = transform(x, w, mode)
    if mode == "separate":
        v = np.empty(len(w))
        for width in WIDTHS:
            v[w == width] = score(z[w == width], detector, seed)
    else:
        v = score(z, detector, seed)
    us = (perf_counter_ns()-start)/1000
    if not np.isfinite(v).all():
        raise ValueError("Invalid scores")
    return v, us


def trajectory(path, key, mode, plan):
    with ZipFile(path) as z:
        rows = [json.loads(l) for l in z.read(f"{key}-{mode}.jsonl").splitlines()]
    _, w = load(rows, plan)
    result, times = [], []
    for r, row in enumerate(rows, 1):
        x = np.array([[c["delta_norms"][f] for f in FEATURES]
                      for c in row["clients"] if c["assigned"]], dtype=float)
        if not np.isfinite(x).all() or np.any(x < 0):
            raise ValueError("Invalid features")
        seed = int(key.split("-")[0])*100 + r
        for det in DETECTORS:
            for method in ("raw", "z", "mad", "separate"):
                v, us = evaluate(x, w, method, det, seed)
                times.append([key, mode, r, det, method, us])
                q = np.zeros(30)
                if method == "separate":
                    for width in WIDTHS:
                        q[w == width] = top(v[w == width], 1)
                budgets = [top(v, k) for k in (1, 3, 6)]
                result.extend([key,mode,r,det,method,i,w[i],v[i],*(b[i] for b in budgets),
                               q[i] if method == "separate" else ""] for i in range(30))
    return result, times


def run(source, out, jobs):
    out.mkdir(parents=True, exist_ok=False)
    with ZipFile(source) as z:
        meta = json.loads(z.read("allocation.json"))
    if meta["source"] != PIN or meta["allocation_policy"] != "observation":
        raise ValueError("Wrong archive")
    tasks = [(source,key,m,meta["allocations"][key])
             for key in ("42-iid","211-iid","42-skew","211-skew") for m in ("C0","C1","C2")]
    with threadpool_limits(limits=1), parallel_config(backend="loky",inner_max_num_threads=1):
        data = Parallel(n_jobs=jobs, verbose=5)(delayed(trajectory)(*task) for task in tasks)
    for j, name, header in [(0,"scores","setting control round detector method client width score top1 top3 top6 quota"),
                            (1,"timing","setting control round detector method microseconds")]:
        with (out/(name+".csv")).open("x",newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header.split())
            for item in data:
                writer.writerows(item[j])
    (out/"run.json").write_text(json.dumps(dict(sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        python=platform.python_version(), numpy=np.__version__, sklearn=sklearn.__version__, jobs=jobs),indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--jobs",type=int,default=1)
    args = p.parse_args()
    run(args.source,args.output,args.jobs)
