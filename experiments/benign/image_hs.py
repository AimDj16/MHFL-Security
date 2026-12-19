"""PC01 E6.0-A manifest pins and matched E6.0-B label skew."""
import hashlib
import numpy as np
from severity import allocate_alpha, digest, stats, require

PC01_RUN = "E60A-Images-20261218-162642-870"
PC01_COMMIT = "c6c2ef17de9f62c67a3067e6ee71941a7c7a44b7"
PINS = {
    "cifar10": "211109293ee60a1b263a28b43fc849b49193a82c61d5ea5afde6d8161e585407",
    "fashion-mnist": "e2df51fc930c489fd79121aa4cdaf4b37fff8205413f233a5bf7d90939a55c99",
}
ALPHA = 0.1


def verify_partitions(out):
    actual = {name:digest(out/(name+"-partition.json")) for name in PINS}
    for name, expected in PINS.items():
        require(actual[name]==expected, f"{name} PC01 partition mismatch: {actual[name]} != {expected}")
    return dict(pc01_run=PC01_RUN,pc01_commit=PC01_COMMIT,expected=PINS,actual=actual)


def skew(name,seed,y,iid):
    """Change client membership only. The indices refer to the locked client pool."""
    require(iid["partition_sha256"]==PINS[name], "Unmatched client pool")
    size = {"cifar10":1350,"fashion-mnist":1620}[name]
    require(y.shape==(30*size,) and np.array_equal(np.bincount(y),np.full(10,3*size)),
            "Unexpected client labels")
    owner,err,left = allocate_alpha(y,seed,10,ALPHA)
    counts = np.bincount(10*owner+y,minlength=300).reshape(30,10)
    require(np.array_equal(counts.sum(0),np.bincount(y)) and np.all(counts.sum(1)==size),
            "Inexact HS allocation")
    dist = stats(counts)
    tv = dist["tv"]
    require(err<=1 and tv.mean()>.1 and not np.array_equal(owner,iid["owner"]),
            "Unqualified skew")
    strata = np.asarray(iid["matching_strata"])
    require(np.array_equal(np.bincount(strata),[10,10,10]),"Matching strata")
    pooled = np.stack([counts[strata==i].sum(0) for i in range(3)])
    allocation = hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
    mark = dict(iid,owner=owner,allocation=allocation,counts=counts,alpha=ALPHA,
                iid_allocation=iid["allocation"],ipf_error=err,residual_rows=left,
                stratum_counts=pooled,stratum_tv=stats(pooled)["tv"],**dist)
    audit = dict(dataset=name,seed=seed,alpha=ALPHA,rows_per_client=size,
                 tv_mean=float(tv.mean()),tv_p95=float(np.percentile(tv,95)),
                 tv_max=float(tv.max()),js_mean_bits=float(dist["js_bits"].mean()),
                 clients_missing_classes=int((dist["missing"]>0).sum()),
                 min_classes=int((counts>0).sum(1).min()),ipf_error=err,residual_rows=left,
                 allocation=allocation,partition_sha256=PINS[name])
    return mark,audit
