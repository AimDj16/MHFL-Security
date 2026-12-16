"""PC02 E4.2 one-factor sensitivity and E4.3 exposure-matched central reference."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import os
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile,ZIP_DEFLATED
import numpy as np
import torch
import fedagghub
from capacity import ARCH,CapacityMLP
from clean_matrix import train,qualify,summary
from convergence import analyse,read,write
from gpu_meter import monitor
from homo_clean import check,encode,save,measure,load,partition
from severity import digest,allocate_alpha
from torch_device import configure_device,arrays,cross_entropy

PIN = "c2533787600efa96dfffa876839cb2c66e4742533f1a02d109566ff9b1c4f0a3"
MODELS = {"ton-iot":"A4","5g-nidd":"A0"}
POLICIES = dict(base=("SGD",.05,1,128),lr01=("SGD",.01,1,128),lr10=("SGD",.1,1,128),
                batch256=("SGD",.05,1,256),epochs2=("SGD",.05,2,128),epochs5=("SGD",.05,5,128),
                adam1=("Adam",.001,1,128),adam3=("Adam",.003,1,128))


class MLP(CapacityMLP):
    def set_policy(self,key):
        self.algorithm,self.lr,self.epochs,self.batch_size = POLICIES[key]

    def optimiser(self,parameters):
        return getattr(torch.optim,self.algorithm)(parameters,lr=self.lr,foreach=False)

    def fit_epochs(self,state,batches):
        net = self.restore(state)
        opt = self.optimiser(net.parameters())
        for x,y in batches:
            for j in range(0,len(y),self.batch_size):
                s = slice(j,j+self.batch_size)
                opt.zero_grad(set_to_none=True)
                cross_entropy(net(x[s]),y[s]).backward()
                opt.step()
        return net


def central(folder,m,state,y,seed,context,rounds):
    """A pooled optimisation block replaces each FL round, with the same optimiser reset."""
    history = []
    labels = torch.as_tensor(m.labels,device=m.device)
    cuda = m.device.type=="cuda"
    files = sorted(folder.glob("round-*.npz"))
    check([p.name for p in files]==[f"round-{i:03}.npz" for i in range(len(files))]
          and len(files)<=rounds+1,"Central checkpoint gap")
    for r in range(rounds+1):
        path = folder/f"round-{r:03}.npz"
        if path.exists():
            with np.load(path,allow_pickle=False) as z:
                row = json.loads(str(z["record"]))
                check(row["context"]==context and row["round"]==r,"Wrong central checkpoint")
                state = {k:z[k] for k in state}
                torch.set_rng_state(torch.from_numpy(z["cpu"]))
                if cuda:
                    torch.cuda.set_rng_state(torch.from_numpy(z["gpu"]))
        else:
            start = perf_counter()
            if cuda:
                torch.cuda.reset_peak_memory_stats()
            if r:
                batches = (m.client_batch(np.random.default_rng([seed,r-1,30,e]).permutation(len(y)),y)
                           for e in range(m.epochs))
                state = arrays(m.fit_epochs(state,batches))
            metrics = measure(m.restore(state),m.dev,labels,m.k)
            row = dict(**metrics,context=context,round=r,clients=[],round_s=perf_counter()-start,
                       upload_bytes=0,download_bytes=0,peak_gpu_bytes=torch.cuda.max_memory_allocated() if cuda else None)
            tmp = path.with_suffix(".part")
            with tmp.open("wb") as f:
                np.savez(f,**state,record=encode(row),cpu=torch.get_rng_state().numpy(),
                         gpu=torch.cuda.get_rng_state().numpy() if cuda else np.empty(0))
            os.replace(tmp,path)
            if r%16==0:
                print(folder.name,r,row["macro_f1"],flush=True)
        history.append(row)
    save(folder/"history.json",history)
    return history


def run_one(out,data,d,seed,key,mode,env,ref):
    x,y,dev,labels,groups,names,pin = data
    arch = MODELS[d]
    name = f"{d}-{seed}-{mode}-{key}"
    folder = out/name
    folder.mkdir(exist_ok=True)
    m = MLP(x,dev,labels,seed,env["device"])
    m.k,m.hidden = len(names),ARCH[arch]
    m.set_policy(key)
    state = arrays(m.net(m.hidden[0]))
    init = hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest()
    ids,audit = partition(y,groups,seed,len(names))
    if ref:
        check(ref["manifest"]==pin and ref["classes"]==names and ref["initial"]==init
              and ref["allocation"]==audit["allocation"],"E4.1 reference mismatch")
    if mode=="HS":
        owners,err,fill = allocate_alpha(y,seed,len(names),.1)
        check(err<=1,"Skew IPF requires review")
        ids = [np.flatnonzero(owners==i) for i in range(30)]
        audit = dict(alpha=.1,residual=fill,allocation=hashlib.sha256(owners.astype("<i4").tobytes()).hexdigest())
        if ref:
            check(ref["hs"]==audit["allocation"],"Exact E3.1 allocation mismatch")
    if mode=="central":
        ids = [np.arange(len(y))]
        audit = dict(allocation="pooled")
    rounds = env["rounds"]
    mark = dict(**env,mode=mode,classes=names,manifest=pin,initial=init,seed=seed,architecture=arch,
                policy=key,settings=list(POLICIES[key]),allocation=audit["allocation"],train=len(y),development=len(labels))
    path = folder/"manifest.json"
    if path.exists():
        check(read(path)==mark,"Resume context changed")
    else:
        save(path,mark)
    save(folder/"allocation.json",audit)
    widths = [m.hidden[0]]*30
    report = folder/"qualification.json"
    if mode!="central" and not report.exists():
        check(not list(folder.glob("round-*.npz")),"Lost qualification")
        with monitor(out,name+"-qualification",save) if m.device.type=="cuda" else nullcontext():
            save(report,qualify(m,state,ids,y,seed,widths))
    exceptions = [] if mode=="central" else read(report)["replay"]
    context = hashlib.sha256(encode([mark,exceptions]).encode()).hexdigest()
    track = m.device.type=="cuda" and not (folder/f"round-{rounds:03}.npz").exists()
    with monitor(out,name+"-training",save) if track else nullcontext():
        if mode=="central":
            h = central(folder,m,state,y,seed,context,rounds)
        else:
            h = train(folder,m,state,ids,y,seed,widths,exceptions,context,rounds)
    last = h[-32:]
    f = np.mean([v["per_class"]["f1"] for v in last],axis=0)
    rec = np.mean([v["per_class"]["recall"] for v in last],axis=0)
    return dict(**summary(name,h),dataset=d,seed=seed,architecture=arch,mode=mode,policy=key,
                optimiser=m.algorithm,lr=m.lr,epochs=m.epochs,batch=m.batch_size,
                exposure=len(y)*m.epochs*rounds,steps=sum((len(a)+m.batch_size-1)//m.batch_size for a in ids)*m.epochs*rounds,
                worst_class=names[int(f.argmin())],worst_f1=float(f.min()),worst_recall=float(rec.min()),
                replayed=len(exceptions),round_seconds=sum(r["round_s"] for r in h),
                payload_MiB=sum(r["upload_bytes"]+r["download_bytes"] for r in h)/2**20,
                baseline_drift_pp=100*(summary(name,h)["mean32_macro_f1"]-ref["score"])
                    if ref and key=="base" and mode=="IID" else None)


def select(rows,d):
    candidates = []
    for key in POLICIES:
        pair = [x for x in rows if x["dataset"]==d and x["mode"]=="IID" and x["policy"]==key]
        check(sorted(r["seed"] for r in pair)==[42,211],"Incomplete pair")
        candidates.append(dict(dataset=d,policy=key,**{k:float(np.mean([r[k] for r in pair]))
            for k in ("mean32_macro_f1","mean32_accuracy","sd32_macro_f1","worst_f1","worst_recall","round_seconds","steps")}))
    best = max(candidates,key=lambda x:(x["mean32_macro_f1"],x["worst_f1"],-x["steps"]))
    for c in candidates:
        c["selected"] = c is best
    return best["policy"],candidates


def main():
    import io
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--root",type=Path)
    p.add_argument("--capacity",type=Path)
    p.add_argument("--device",choices=("cpu","cuda"),default="cuda")
    p.add_argument("--resume",action="store_true")
    p.add_argument("--smoke",action="store_true")
    args = p.parse_args()
    configure_device(args.device)
    if args.device=="cuda":
        check(torch.cuda.device_count()==1 and os.environ.get("CUDA_VISIBLE_DEVICES","0")=="0","Use GPU 0")
    out = args.output.resolve()
    archive = Path(str(out)+".zip")
    check(not archive.exists(),"Completed archive exists")
    env = dict(device=args.device,host=platform.node(),python=platform.python_version(),torch=str(torch.__version__),
               gpu=torch.cuda.get_device_name(0) if args.device=="cuda" else None,numpy=np.__version__,
               fedagghub=fedagghub.__version__,rounds=2 if args.smoke else 192,smoke=args.smoke,
               reset="Optimiser recreated each FL round or central block. No reset between local epochs.",
               selection="Highest paired IID mean final-window macro-F1; ties by worst F1 then fewer steps.",
               code={n:digest(Path(__file__).with_name(n+".py")) for n in
                     ("optimise","gpu_clients","clean_matrix","capacity","homo_clean","torch_device","severity","convergence","gpu_meter")})
    refs = {}
    if not args.smoke:
        check(args.device=="cuda" and args.root and args.capacity,"Real execution requires CUDA, DataHub and E4.1 ZIP")
        check(fedagghub.__version__=="0.1.0.dev8" and digest(args.capacity)==PIN,"Wrong dev8 or E4.1 archive")
        env["capacity"] = PIN
        with ZipFile(args.capacity) as z, ZipFile(io.BytesIO(z.read("severity.zip"))) as alloc:
            for d,arch in MODELS.items():
                for seed in (42,211):
                    tag = f"{d}-{seed}-{arch}/"
                    ref = json.loads(z.read(tag+"manifest.json"))
                    ref["score"] = summary(tag,json.loads(z.read(tag+"history.json")))["mean32_macro_f1"]
                    owner = np.load(io.BytesIO(alloc.read(f"{d}-{seed}-0.1.npy")),allow_pickle=False)
                    ref["hs"] = hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
                    refs[d,seed] = ref
    if args.resume:
        check(read(out/"run.json")==env,"Wrong run context")
    else:
        out.mkdir(parents=True,exist_ok=False)
        save(out/"run.json",env)
    rows,choices,gaps = [],[],[]
    for d in MODELS:
        data = load(d,args.root,args.smoke)
        def pair(key,mode):
            for seed in (42,211):
                print("Starting",len(rows)+1,"of 40",d,seed,key,mode,flush=True)
                rows.append(run_one(out,data,d,seed,key,mode,env,refs.get((d,seed))))
                write(out/"comparison.csv",rows)
        for key in POLICIES:
            pair(key,"IID")
        winner,table = select(rows,d)
        choices.extend(table)
        write(out/"selection.csv",choices)
        print(d,"pilot winner",winner,flush=True)
        pair(winner,"HS")
        pair(winner,"central")
        for seed in (42,211):
            matches = {r["mode"]:r for r in rows if r["dataset"]==d and r["seed"]==seed and r["policy"]==winner}
            check(len({r["exposure"] for r in matches.values()})==1,"Exposure mismatch")
            a,b,c = [matches[k]["mean32_macro_f1"] for k in ("IID","HS","central")]
            gaps.append(dict(dataset=d,seed=seed,policy=winner,iid=a,hs=b,central=c,
                             central_minus_iid_pp=100*(c-a),iid_minus_hs_pp=100*(a-b)))
        write(out/"gaps.csv",gaps)
        del data
    if not args.smoke:
        analyse(out,[r["experiment"] for r in rows],"training")
    files = {p.relative_to(out).as_posix():digest(p) for p in out.rglob("*")
             if p.is_file() and p.suffix in (".npz",".csv",".json")}
    temp = Path(str(archive)+".partial")
    with ZipFile(temp,"w",ZIP_DEFLATED) as z:
        for key in files:
            z.write(out/key,key)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(temp) as z:
        check(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),"Bad ZIP")
    os.replace(temp,archive)
    print("PASS",len(rows),archive,digest(archive))


if __name__=="__main__":
    main()
