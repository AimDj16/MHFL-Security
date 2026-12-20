"""E6.0-A image split and predecessor checks. No CUDA dependency."""
from collections import defaultdict
import csv
import hashlib
import json
import numpy as np

from capacity_checks import require, WIDTHS, COUNTS
from e510_checks import DATASETS, SCOPES, passed, verify

PRODUCER = "8058d873f6563e366870d69d7358204512a1382e"
SEEDS = (42, 211)
ROLES = ("client_training", "server_kd", "server_validation")
SPLIT_SEED = 6001


def gate(z):
    files = verify(z)
    run = json.loads(z.read("run.json"))
    expected = dict(commit=PRODUCER, stage="E5.11", mode="HOMO", datasets=list(DATASETS),
                    seeds=list(SEEDS), rounds=192, clients=30, batch=64, epochs=2,
                    aggregation="FedAvg", window=[161,192], reserved_test_accessed=False,
                    parameters={WIDTHS[w]:COUNTS[w] for w in WIDTHS})
    for k,v in expected.items():
        require(run[k]==v,"Wrong E5.11 "+k)
    roots = {f"{d}-{s}-HOMO-ResNet20" for d in DATASETS for s in SEEDS}
    proof = json.loads(z.read("replay.json"))
    require(set(proof)==roots and all(passed(v) for v in proof.values()), "E5.11 replay")
    cases = {k+suffix for k in roots for suffix in ("","-w4","-w8")}
    rounds = {f"{k}/round-{i:03}.npz" for k in cases for i in range(193)}
    require({n for n in files if n.count("/")==1 and n.endswith(".npz")}==rounds,
            "Incomplete E5.11 checkpoints")
    for filename, seeds in [("capacity.csv",SEEDS),("paired.csv",(None,))]:
        rows = list(csv.DictReader(z.read(filename).decode("utf8").splitlines()))
        want = {(d,str(s),w,scope) for d in DATASETS for s in seeds
                for w in WIDTHS.values() for scope in SCOPES}
        got = {(v["dataset"],v.get("seed","None"),v["capacity"],v["scope"]) for v in rows}
        require(got==want and len(rows)==len(want),"E5.11 summary coverage")
        require(all(0<=float(v[k])<=1 for v in rows for k in ("macro_f1_32","accuracy32")),
                "Invalid E5.11 summary")
    return run


def partition(x,y,ids):
    n = len(ids)
    require(n%200==0 and len(x)==len(y)==n and len(np.unique(ids))==n and
            np.array_equal(np.bincount(y),np.full(10,n//10)), "Input membership")
    groups = defaultdict(list)
    for i in np.argsort(ids):
        groups[hashlib.sha256(x[i].tobytes()).digest()].append(int(i))
    rng = np.random.default_rng(SPLIT_SEED)
    left = np.array([18,1,1])[:,None]*np.full((1,10),n//200)
    role = np.full(n,-1,dtype=int)
    singles = [[] for _ in range(10)]
    # Place repeated pixels as units before filling the exact per-class quotas.
    for g in sorted(groups.values(),key=len,reverse=True):
        if len(g)==1:
            singles[y[g[0]]].append(g[0])
            continue
        counts = np.bincount(y[g],minlength=10)
        weights = np.where(np.all(left>=counts,axis=1),left.sum(1),0)
        require(weights.sum()>0,"Infeasible duplicate group")
        j = rng.choice(3,p=weights/weights.sum())
        role[g] = j
        left[j] -= counts
    for c,rows in enumerate(singles):
        role[rng.permutation(np.asarray(rows,dtype=int))] = np.repeat(np.arange(3),left[:,c])
    require((role>=0).all() and all(np.all(role[g]==role[g[0]]) for g in groups.values()
            if len(g)>1),"Role overlap")
    parts = {}
    for j,name in enumerate(ROLES):
        ix = np.flatnonzero(role==j)
        require(np.array_equal(np.bincount(y[ix]),np.full(10,(18,1,1)[j]*n//200)),
                "Class quota")
        parts[name] = ix
    return parts, n-len(groups)


def fit(x,ix):
    # Integer channel sums avoid float32 variance cancellation.
    sums = np.zeros(x.shape[1],dtype=np.int64)
    squares = sums.copy()
    for start in range(0,len(ix),512):
        batch = x[ix[start:start+512]].astype(np.int32)
        sums += batch.sum((0,2,3),dtype=np.int64)
        squares += (batch*batch).sum((0,2,3),dtype=np.int64)
    n = len(ix)*x.shape[2]*x.shape[3]
    mean = sums/n
    std = np.sqrt(squares/n-mean**2)
    require(np.all(std>0),"Degenerate client channel")
    return dict(mean=(mean/255).tolist(),std=(std/255).tolist(),training_rows=len(ix),
                fit_partition=ROLES[0])
