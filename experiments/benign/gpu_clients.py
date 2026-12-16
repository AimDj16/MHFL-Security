"""Independent batched SGD for the clean two-layer HOMO benchmark."""
from time import perf_counter
import numpy as np
import torch
from torch_device import arrays


def clients(model, state, ids, y, seed, r, width, measure):
    def clock():
        if model.device.type == "cuda":
            torch.cuda.synchronize()
        return perf_counter()

    order = [np.random.default_rng([seed,r-1,i]).permutation(a) for i,a in enumerate(ids)]
    for start in range(0,len(ids),width):
        chunk = order[start:start+width]
        b = len(chunk)
        if width == 1:
            x,t = model.client_batch(chunk[0],y)
            before = measure(model.restore(state),x,t)
            tick = clock()
            net = model.fit(state,x,t)
            elapsed = clock()-tick
            yield start, before, measure(net,x,t), arrays(net), elapsed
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

        def forward(z):
            for layer in ("0","2"):
                z = torch.bmm(z,params[layer+".weight"].transpose(1,2))+params[layer+".bias"][:,None]
                if layer == "0":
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
        opt = torch.optim.SGD(params.values(),lr=.05,foreach=False)
        for j in range(0,n,128):
            s = slice(j,j+128)
            opt.zero_grad(set_to_none=True)
            # Sum independent means. Averaging across clients would rescale SGD.
            losses(forward(x[:,s]),t[:,s],valid[:,s]).sum().backward()
            opt.step()
        elapsed = clock()-tick
        after = stats()
        values = {k:p.detach().cpu().numpy() for k,p in params.items()}
        if not all(np.isfinite(v).all() for v in values.values()):
            raise FloatingPointError("Nonfinite local weights")
        for i in range(b):
            yield start+i,before[i],after[i],{k:v[i].copy() for k,v in values.items()},elapsed


def benchmark(model,state,ids,y,seed,measure):
    """Compare the same first local epoch, excluding FedAvg and logging."""
    def trial(width):
        tick = perf_counter()
        result = list(clients(model,state,ids,y,seed,1,width,measure))
        return result,perf_counter()-tick

    cpu = torch.get_rng_state()
    cuda = torch.cuda.get_rng_state() if model.device.type=="cuda" else None
    table = {}
    try:
        reference,_ = trial(1)
        for width in (1,5,10,15,30):
            try:
                if width != 1:
                    trial(width)
                times = []
                error = 0.
                for _ in range(2):
                    result,seconds = trial(width)
                    times.append(seconds)
                    for a,b in zip(reference,result,strict=True):
                        for k,v in a[3].items():
                            diff = np.abs(v-b[3][k])
                            error = max(error,float(diff.max()))
                            if not np.allclose(v,b[3][k],rtol=1e-4,atol=1e-5):
                                raise ValueError(f"client {a[0]} {k} max abs {error}")
                        for pos in (1,2):
                            for key in ("accuracy","loss"):
                                if not np.isclose(a[pos][key],b[pos][key],rtol=1e-4,atol=1e-4):
                                    raise ValueError(f"client {a[0]} {key} mismatch")
                table[str(width)] = dict(seconds=times,median_s=float(np.median(times)),max_abs=error)
            except (ValueError,torch.cuda.OutOfMemoryError,FloatingPointError) as exc:
                if width==1:
                    raise
                table[str(width)] = dict(rejected=str(exc))
            print("Group size",width,table[str(width)],flush=True)
    finally:
        torch.set_rng_state(cpu)
        if cuda is not None:
            torch.cuda.set_rng_state(cuda)
    winner = min(table,key=lambda k:table[k].get("median_s",float("inf")))
    print("Selected group size",winner,flush=True)
    return dict(group=int(winner),trials=table)
