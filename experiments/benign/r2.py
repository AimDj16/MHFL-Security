"""Read-only directional evidence. Only the four scores leave the replay process."""
import numpy as np

from e2 import placement
from e15 import FEATURES, WIDTHS


def projection(mapped, updates):
    """Find per-axis intersection in parent order, then index each local tensor."""
    maps = {int(c.client_id): {f.name:f.axes for f in c.fields} for c in mapped.clients}
    if set(maps) != set(range(len(updates))):
        raise ValueError("Client map mismatch")
    axes, projected = {}, {}
    for k in FEATURES:
        local = [maps[i][k] for i in range(len(updates))]
        common = [sorted(set.intersection(*map(set, axis))) for axis in zip(*local)]
        if any(not axis for axis in common):
            raise ValueError("No shared coordinates")
        axes[k] = common
        blocks = []
        for u, fields in zip(updates, local):
            if u[k].shape != tuple(map(len, fields)):
                raise ValueError("Tensor map shape mismatch")
            take = []
            for ids, parent_ids in zip(fields, common):
                pos = {v:i for i,v in enumerate(ids)}
                take.append([pos[v] for v in parent_ids])
            blocks.append(u[k][np.ix_(*take)].ravel())
        projected[k] = np.array(blocks,dtype=float)
    return projected, axes


def distance(x):
    """Cosine distance from the mean of all other unit directions."""
    length = np.linalg.norm(x,axis=1,keepdims=True)
    if np.any(length<=1e-12):
        raise ValueError("Undefined zero direction")
    unit = x/length
    peer = unit.sum(0)-unit
    scale = np.linalg.norm(peer,axis=1)
    if np.any(scale<=1e-12):
        raise ValueError("Undefined peer direction")
    return 1-np.clip(np.sum(unit*peer,axis=1)/scale,-1,1)


def observe(row,mapped,updates,seed,mode, *, actual=None):
    cs = [c for c in row["clients"] if c["assigned"]]
    if [c["client"] for c in cs] != list(range(30)) or len(updates)!=30:
        raise ValueError("Invalid cohort")
    w = np.array([c["width"] for c in cs])
    sigma = np.array([c["norm"]/np.sqrt(c["dimension"]) for c in cs])
    ranks = placement(np.asarray(row.get("placement_widths", w)),seed)
    r = row["round"]
    if mode == "H0":
        if mapped is not None or not np.all(w == 32):
            raise ValueError("Expected full-width FedAvg")
        scopes = [(np.arange(30), None)]
        axis = list(range(32))
    elif mode == "C2":
        if mapped is not None:
            raise ValueError("Independent models cannot share coordinates")
        scopes = [(np.flatnonzero(w==v),None) for v in WIDTHS]
        axis = None
    else:
        if mapped.plan.round_id != r-1:
            raise ValueError("Stale map")
        shared,axes = projection(mapped,updates)
        axis = axes["0.weight"][0]
        if (axis != sorted(row["widths"][8]["hidden_indices"]) or
            axis != axes["0.bias"][0] or axis != axes["2.weight"][1] or
            [shared[k].shape[1] for k in FEATURES] != [7272,8,80,10]):
            raise ValueError("Unexpected common map")
        scopes = [(np.arange(30),shared)]
    rng = np.random.default_rng([seed,222,r])
    features = {}
    for ids,blocks in scopes:
        if blocks is None:
            blocks = {k:np.array([updates[i][k].ravel() for i in ids],float) for k in FEATURES}
        for j,k in enumerate(FEATURES):
            clean = blocks[k]
            if actual is not None:
                features.setdefault(actual,np.empty((30,4)))[ids,j] = distance(clean)
                continue
            noise = rng.standard_normal(clean.shape)*sigma[ids,None]
            for condition in ("clean","sign","gaussian"):
                for level in ([0] if condition=="clean" else [1,2,3]):
                    mask = (ranks[ids]<=level)[:,None]
                    # Offline feature-space counterfactuals only. Never alter contributions.
                    if condition=="sign":
                        values = np.where(mask,-clean,clean)
                    elif condition=="gaussian":
                        values = np.where(mask,clean+noise,clean)
                    else:
                        values = clean
                    name = f"{condition}-{level*10}"
                    features.setdefault(name,np.empty((30,4)))[ids,j] = distance(values)
    return dict(round=r,shared_hidden=axis,widths=w.tolist(),ranks=ranks.tolist(),
                features={k:v.tolist() for k,v in features.items()})
