"""E5.11 capacity contracts and reporting, independent of the CUDA runtime."""
import hashlib
import io
import json
import re
from pathlib import Path
import numpy as np

WIDTHS = {4: "Small", 8: "Medium", 16: "Large"}
COUNTS = {4: 17326, 8: 68050, 16: 269722}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def channels(parent, child, offset=0):
    """Option A copies the first half, then appends zeros. Preserve that layout."""
    require(parent in WIDTHS and child in WIDTHS and child <= parent, "Width mismatch")
    idx = (np.arange(child) + offset) % parent
    stages = [idx]
    for full in (parent, 2*parent):
        idx = np.r_[idx, idx+full]
        stages.append(idx)
    return stages


def select(state, child, offset=0):
    parent = len(state["0.weight"])
    stages = channels(parent, child, offset)
    def axis(n):
        if n in (3, 10):
            return np.arange(n)
        return stages[[parent, 2*parent, 4*parent].index(n)]
    result = {}
    for k,v in state.items():
        index = tuple(axis(n) for n in v.shape[:2])
        result[k] = np.ix_(*index)
    return result


def structural(state, child):
    require(state.keys()==child.keys(), "Parameter names differ")
    width = len(child["0.weight"])
    for offset in (0, 1, len(state["0.weight"])-1):
        for k, ix in select(state, width, offset).items():
            selected = state[k][ix]
            require(selected.shape==child[k].shape, "Incompatible shape "+k)
            full = np.zeros_like(state[k])
            full[ix] = selected
            require(np.array_equal(full[ix], selected), "Scatter failed "+k)


def inspect_round(blob, width, r, truth, flags, keep, *, client_size=None):
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        row = json.loads(str(z["record"]))
        pred = z["prediction"]
        require(row["round"]==r and row["batch"]==64 and row["epochs"]==2, "Round settings")
        require(pred.shape==truth.shape and np.issubdtype(pred.dtype,np.integer) and
                np.all((pred>=0)&(pred<10)), "Invalid prediction")
        if r in keep:
            weights = [z[k] for k in z.files if k not in ("record","prediction")]
            require(sum(v.size for v in weights)==COUNTS[width] and
                    all(np.isfinite(v).all() for v in weights), "Invalid weights")
        if r:
            require(sorted(c["client"] for c in row["clients"])==list(range(30)) and
                    all(c["n"]==(client_size if client_size is not None else len(truth)*9//30) and np.isfinite(c["loss"])
                        for c in row["clients"]), "Client coverage")
        for scope, mask in (("primary",np.ones(len(truth),bool)),("without_flags",~flags)):
            y = truth[mask].astype(np.int64)
            cm = np.bincount(10*y+pred[mask],minlength=100).reshape(10,10)
            expected = row[scope]
            f1 = 2*cm.diagonal()/np.maximum(1,cm.sum(0)+cm.sum(1))
            require(np.array_equal(cm,expected["confusion"]) and
                    np.allclose(f1,expected["per_class"]["f1"],atol=1e-12,rtol=0) and
                    abs(f1.mean()-expected["macro_f1"])<1e-12 and
                    abs(cm.trace()/cm.sum()-expected["accuracy"])<1e-12 and
                    np.isfinite(expected["loss"]), "Invalid metrics "+scope)
    return row


def summary(name, seed, width, history, reference, scope):
    require([v["round"] for v in history]==list(range(193)), "Incomplete history")
    def series(h,k):
        return np.asarray([row[scope][k] for row in h])
    m = series(history,"macro_f1")
    cls = np.mean([row[scope]["per_class"]["f1"] for row in history[-32:]],axis=0)
    return dict(dataset=name, seed=seed, capacity=WIDTHS[width], width=width/16,
                parameters=COUNTS[width], scope=scope,
                origin="E5.10" if width==16 else "E5.11",
                accuracy32=series(history,"accuracy")[-32:].mean(), macro_f1_32=m[-32:].mean(),
                sd32_pp=m[-32:].std()*100, change32_pp=100*(m[-32:].mean()-m[-64:-32].mean()),
                delta_vs_large_pp=100*(m[-32:].mean()-series(reference,"macro_f1")[-32:].mean()),
                worst_class_id=int(cls.argmin()), worst_class_f1=cls.min(),
                compute_s=sum(v["compute_s"] for v in history),
                payload_bytes_per_client=COUNTS[width]*4)


def source_hash(path):
    expected = Path(str(path)+".sha256").read_text(encoding="ascii").strip().lower()
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream,"sha256").hexdigest()
    require(expected==actual, "E5.10 sidecar mismatch")
    return actual


def import_large(z, out, key):
    dest = out/key
    dest.mkdir(exist_ok=True)
    for name in z.namelist():
        if not name.startswith(key+"/"):
            continue
        leaf = name[len(key)+1:]
        require(re.fullmatch(r"(round-\d{3}\.npz|allocation\.json|execution\.json|gpu-[\w.-]+\.json)",leaf),
                "Unexpected reference file "+name)
        path = dest/leaf
        data = z.read(name)
        if path.exists():
            require(path.read_bytes()==data, "Conflicting imported evidence")
        else:
            tmp = path.with_suffix(".import")
            tmp.write_bytes(data)
            tmp.rename(path)
