"""Independent batched SGD for the clean sequential ReLU MLP benchmark."""
from time import perf_counter
import numpy as np
import torch
from torch_device import arrays


def clients(model, state, ids, y, seed, r, width, measure, fallback=(), *, client_ids=None):
    def clock():
        if model.device.type == "cuda":
            torch.cuda.synchronize()
        return perf_counter()

    keys = range(len(ids)) if client_ids is None else client_ids
    order = [np.random.default_rng([seed,r-1,int(keys[i])]).permutation(a) for i,a in enumerate(ids)]
    epochs = getattr(model,"epochs",1)
    batch = getattr(model,"batch_size",128)
    def indices(i,e):
        if e==0:
            return order[i]
        return np.random.default_rng([seed,r-1,int(keys[i]),e]).permutation(ids[i])

    def sequential(i):
        x,t = model.client_batch(order[i],y)
        before = measure(model.restore(state),x,t)
        tick = clock()
        if hasattr(model,"fit_epochs"):
            net = model.fit_epochs(state,((x,t) if e==0 else model.client_batch(indices(i,e),y)
                                          for e in range(epochs)))
        else:
            net = model.fit(state,x,t)
        elapsed = clock()-tick
        return i,before,measure(net,x,t),arrays(net),elapsed

    for start in range(0,len(ids),width):
        chunk = order[start:start+width]
        b = len(chunk)
        if width == 1:
            yield sequential(start)
            continue

        # Padding never participates in a client's loss or accuracy.
        lengths = np.array(list(map(len,chunk)))
        n = int(lengths.max())
        index = np.stack([np.pad(a,(0,n-len(a))) for a in chunk])
        x,t = model.client_batch(index.ravel(),y)
        x,t = x.reshape(b,n,-1),t.reshape(b,n)
        valid = torch.as_tensor(np.arange(n)<lengths[:,None],device=x.device)
        params = {k:torch.as_tensor(v,device=x.device).unsqueeze(0).repeat(
            b,*([1]*v.ndim)).requires_grad_() for k,v in state.items()}

        layers = sorted((k.split(".")[0] for k in params if k.endswith(".weight")),key=int)

        def forward(z):
            for layer in layers:
                z = torch.bmm(z,params[layer+".weight"].transpose(1,2))+params[layer+".bias"][:,None]
                if layer != layers[-1]:
                    z = z.relu()
            return z

        def losses(z,labels,mask):
            ce = -z.log_softmax(-1).gather(2,labels.unsqueeze(-1)).squeeze(-1)
            return (ce*mask).sum(1)/mask.sum(1).clamp_min(1)

        @torch.no_grad()
        def stats():
            z = forward(x)
            acc = ((z.argmax(-1)==t)&valid).sum(1)/valid.sum(1)
            return [dict(loss=l,accuracy=a) for l,a in torch.stack(
                [losses(z,t,valid),acc],1).tolist()]

        before = stats()
        tick = clock()
        opt = (model.optimiser(params.values()) if hasattr(model,"optimiser")
               else torch.optim.SGD(params.values(),lr=.05,foreach=False))
        original = x,t
        for e in range(epochs):
            if e:
                extra = np.stack([np.pad(indices(i,e),(0,n-len(ids[i]))) for i in range(start,start+b)])
                x,t = model.client_batch(extra.ravel(),y)
                x,t = x.reshape(b,n,-1),t.reshape(b,n)
            for j in range(0,n,batch):
                s = slice(j,j+batch)
                opt.zero_grad(set_to_none=True)
                # Each client contributes its own mean, independent of group size.
                losses(forward(x[:,s]),t[:,s],valid[:,s]).sum().backward()
                opt.step()
        x,t = original
        elapsed = clock()-tick
        after = stats()
        values = {k:p.detach().cpu().numpy() for k,p in params.items()}
        if not all(np.isfinite(v).all() for v in values.values()):
            raise FloatingPointError("Nonfinite local weights")
        for i in range(b):
            # Keep batch dimensions and IDs stable. Only the replay is submitted.
            if start+i in fallback:
                yield sequential(start+i)
                continue
            yield start+i,before[i],after[i],{k:v[i].copy() for k,v in values.items()},elapsed


def differences(reference,result):
    """Check every client, including every parameter and both local evaluations."""
    failures = {}
    error = 0.
    for a,b in zip(reference,result,strict=True):
        i = a[0]
        if i!=b[0] or a[3].keys()!=b[3].keys():
            raise ValueError("Contribution identity mismatch")
        faults = {}
        for k,v in a[3].items():
            w = b[3][k]
            if v.shape!=w.shape or v.dtype!=w.dtype or not np.isfinite(w).all():
                raise ValueError(f"Invalid parameter {i} {k}")
            diff = float(np.abs(v-w).max())
            error = max(error,diff)
            if not np.allclose(v,w,rtol=1e-4,atol=1e-5):
                faults[k] = diff
        for pos in (1,2):
            for key in ("accuracy","loss"):
                u,v = a[pos][key],b[pos][key]
                if not np.isfinite(v):
                    raise ValueError("Nonfinite metrics")
                if not np.isclose(u,v,rtol=1e-4,atol=1e-4):
                    faults[f"{pos}.{key}"] = abs(u-v)
        if faults:
            failures[i] = faults
    return failures,error


def benchmark(model,state,ids,y,seed,measure,aggregate):
    """Freeze a fallback set using three sequential reference states before timing."""
    def trial(base,r,width,fallback=()):
        tick = perf_counter()
        result = list(clients(model,base,ids,y,seed,r,width,measure,fallback))
        return result,perf_counter()-tick

    cpu = torch.get_rng_state()
    cuda = torch.cuda.get_rng_state() if model.device.type=="cuda" else None
    table = {}
    try:
        refs = []
        base = state
        for r in (1,2,3):
            ref,_ = trial(base,r,1)
            refs.append((base,r,ref))
            base = aggregate(base,r,ref)
        for width in (1,5,10,15,30):
            try:
                diagnostics = []
                fallback = set()
                if width!=1:
                    for base,r,ref in refs:
                        raw,_ = trial(base,r,width)
                        failed,err = differences(ref,raw)
                        fallback.update(failed)
                        diagnostics.append(dict(round=r,failures=failed,max_abs=err))
                fallback = sorted(fallback)
                error = 0.
                times = []
                for base,r,ref in refs:
                    result,elapsed = trial(base,r,width,fallback)
                    failed,err = differences(ref,result)
                    if failed:
                        raise ValueError(f"Recheck failed at round {r}: {failed}")
                    error = max(error,err)
                    times.append(elapsed)
                table[str(width)] = dict(seconds=times,median_s=float(np.median(times)),
                    max_abs=error,sequential_clients=fallback,raw=diagnostics)
            except (ValueError,torch.cuda.OutOfMemoryError,FloatingPointError) as exc:
                if width==1:
                    raise
                table[str(width)] = dict(rejected=str(exc))
            print("Group size",width,{k:v for k,v in table[str(width)].items() if k!="raw"},flush=True)
    finally:
        torch.set_rng_state(cpu)
        if cuda is not None:
            torch.cuda.set_rng_state(cuda)
    winner = min(table,key=lambda k:table[k].get("median_s",float("inf")))
    fallback = table[winner]["sequential_clients"]
    print("Selected group size",winner,"sequential exceptions",fallback,flush=True)
    return dict(group=int(winner),sequential_clients=fallback,trials=table)
