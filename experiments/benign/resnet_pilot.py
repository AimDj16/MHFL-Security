"""E5.8: CIFAR-10 ResNet-20 versus archived, matched E5.6 C7 HOMO."""
import argparse
import hashlib
import io
import json
import os
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
from torch import nn
import image_fl as f
from image_fl import check, digest, encode, read, save, write, monitor
from image_matrix import Clients as C7Clients, GRID
from image_homo import lr, checkpoint, report, KEEP, ROUNDS, SEEDS

PIN = "0c7cfe63120ea80a20d1f526456669f4f41a8b6ea18fcb6f33e252f551eeb568"
SETTING = "B64E2"
GRID[SETTING] = (64, 2)


class Block(nn.Module):
    def __init__(self, a, b):
        super().__init__()
        self.down = a != b
        self.branch = nn.Sequential(
            nn.Conv2d(a, b, 3, stride=2 if self.down else 1, padding=1, bias=False),
            nn.BatchNorm2d(b), nn.ReLU(),
            nn.Conv2d(b, b, 3, padding=1, bias=False), nn.BatchNorm2d(b))

    def forward(self, x):
        if self.down:
            sub = x[:, :, ::2, ::2]
            skip = torch.cat((sub, torch.zeros_like(sub)), 1)
        else:
            skip = x
        return torch.relu(self.branch(x) + skip)


def network(seed, device, width=16):
    check(width in (4,8,16), "Unsupported ResNet-20 base width")
    # Option A shortcuts, no projection or pretrained weights.
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        layers = [nn.Conv2d(3,width,3,padding=1,bias=False), nn.BatchNorm2d(width), nn.ReLU()]
        a = width
        for b in (width,2*width,4*width):
            for _ in range(3):
                layers.append(Block(a,b))
                a = b
        model = nn.Sequential(*layers, nn.AdaptiveAvgPool2d(1), nn.Flatten(),
                              nn.Linear(4*width,10), nn.Unflatten(1,(1,10)))
        for module in model.modules():
            if isinstance(module, nn.Conv2d):
                nn.init.kaiming_normal_(module.weight, mode="fan_out", nonlinearity="relu")
    return model.to(device)


def parameters(net):
    return {k:v.detach().cpu().numpy().copy() for k,v in net.named_parameters()}


class Clients(C7Clients):
    """Use the original client optimiser, batching, augmentation and CUDA streams."""
    def __init__(self,x,y,ids,seed,state,lanes,members):
        self.members = members
        self.x,self.y,self.seed = x,y,seed
        self.ids = [ids[i] for i in members]
        self.models = [nn.ModuleList([network(seed,x.device,len(state["0.weight"]))]) for _ in range(lanes)]
        self.streams = [torch.cuda.Stream() for _ in range(lanes)] if x.is_cuda else [None]
        self.buffers = {k:torch.empty((len(members),*v.shape),device=x.device,dtype=torch.float32)
                        for k,v in state.items()}


def aggregate(state, rows, sizes, r):
    spec = f.ModelSpec("resnet20","resnet20",r,tuple(f.BACKEND.describe(state)))
    assignments = tuple(f.Assignment(str(i),spec) for i in range(len(sizes)))
    plan = f.RoundPlan(str(r),r,f.ArchitectureRelation.IDENTICAL,assignments)
    updates = [f.Contribution(str(r),r,a,int(sizes[i]),rows[i][0]) for i,a in enumerate(assignments)]
    result = f.run_round(plan,{"resnet20":f.ModelState(spec,state)},updates,
                         backend=f.BACKEND,strategy=f.FedAvg(f.BACKEND))
    check(result.total_samples==sum(sizes),"Incorrect aggregation denominator")
    return result.models[0].state


def qualify(x,y,ids,seed,state,setting,members):
    serial = Clients(x,y,ids,seed,state,1,members)
    serial.train(state,0,setting)
    start = perf_counter()
    ref = serial.train(state,0,setting)
    options = [dict(lanes=1,seconds=perf_counter()-start,exact=True)]
    del serial
    for lanes in (2,4):
        engine = None
        try:
            engine = Clients(x,y,ids,seed,state,lanes,members)
            engine.train(state,0,setting)
            start = perf_counter()
            trial = engine.train(state,0,setting)
            elapsed = perf_counter()-start
            failed,err = f.compare(ref,trial)
            exact = not failed and err==0 and all(ref[i][1]==trial[i][1] for i in ref)
            options.append(dict(lanes=lanes,seconds=elapsed,max_abs=err,exact=exact))
            del trial
        except torch.cuda.OutOfMemoryError:
            options.append(dict(lanes=lanes,rejected="CUDA memory"))
        finally:
            del engine
            torch.cuda.empty_cache()
    winner = min((v for v in options if v.get("exact",False)),key=lambda v:v["seconds"])
    print("Execution benchmark",options,"selected",winner,flush=True)
    return dict(options=options,lanes=winner["lanes"])


def trajectory(out,seed,data,mark,env,*,dataset="cifar10",limit=ROUNDS,width=16,client_rows=None,mode="HOMO"):
    x,y,dev,truth,flags = data
    check(mode in ("HOMO","HS"),"Unexpected homogeneous model mode")
    key = f"{dataset}-{seed}-{mode}-ResNet20"
    if width != 16:
        key += f"-w{width}"
    folder = out/key
    folder.mkdir(exist_ok=True)
    ids = [np.flatnonzero(np.asarray(mark["owner"])==i) for i in range(30)]
    expected = f.SPEC[dataset][0] if client_rows is None else client_rows
    check(len(x)==len(y)==len(mark["owner"])==expected and expected%30==0 and
          all(len(v)==expected//30 for v in ids),"Wrong client size")
    cal = torch.as_tensor(mark["calibration_positions"],device=x.device)
    master = network(seed,x.device,width)
    state = parameters(master)
    save(folder/"allocation.json",mark)
    path = folder/"execution.json"
    members = list(range(30))
    if not path.exists():
        check(not list(folder.glob("round-*")),"Missing execution policy")
        with monitor(folder,"qualification",save):
            policy = qualify(x,y,ids,seed,state,SETTING,members)
        save(path,policy)
    policy = read(path)
    context = hashlib.sha256(encode([env,key,mark,policy]).encode()).hexdigest()
    history = []
    files = sorted(folder.glob("round-*.npz"))
    check(len(files)<=limit+1,"Unexpected checkpoint")
    for r,p in enumerate(files):
        check(p.name==f"round-{r:03}.npz","Missing round")
        with np.load(p,allow_pickle=False) as z:
            row = json.loads(str(z["record"]))
            check(row["context"]==context and row["round"]==r,"Changed context")
            if r in KEEP or r==len(files)-1:
                state = {k:z[k] for k in state}
            check(z["prediction"].shape==truth.shape,"Prediction mismatch")
        history.append(row)
    if len(files)==limit+1:
        return history
    engine = Clients(x,y,ids,seed,state,policy["lanes"],members)
    with monitor(folder,"training",save):
        for r in range(len(files),limit+1):
            start = perf_counter()
            torch.cuda.reset_peak_memory_stats()
            clients,payload,agg,train = [],0,0.,0.
            if r:
                rows = engine.train(state,r-1,SETTING)
                train = perf_counter()-start
                check(sorted(rows)==members,"Missing client")
                for i,(v,loss) in rows.items():
                    clients.append(dict(client=i,n=len(ids[i]),loss=loss))
                    payload += sum(a.nbytes for a in v.values())
                tick = perf_counter()
                state = aggregate(state,rows,list(map(len,ids)),r-1)
                agg = perf_counter()-tick
                del rows
            primary,alt,pred = f.evaluate(master,state,x,cal,dev,truth,flags)
            row = dict(context=context,round=r,primary=primary,without_flags=alt,clients=clients,
                       setting=SETTING,batch=64,epochs=2,lr=lr(r-1) if r else None,
                       upload_bytes=payload,download_bytes=payload,aggregation_s=agg,
                       local_s=train,compute_s=perf_counter()-start,
                       peak_gpu_bytes=torch.cuda.max_memory_allocated())
            checkpoint(folder,r,state,row,pred)
            history.append(row)
            if r in KEEP or r%10==0:
                print(key,r,"accuracy",primary["accuracy"],"macro-F1",primary["macro_f1"],flush=True)
    return history


def main():
    parser=argparse.ArgumentParser()
    for k in ("out","repo","root","source"):
        parser.add_argument("--"+k,type=Path,required=True)
    parser.add_argument("--resume", action="store_true")
    args=parser.parse_args()
    out=args.out.resolve()
    archive=Path(str(out)+".zip")
    check(not archive.exists() and digest(args.source)==PIN,"Archive exists or incorrect E5.6")
    check(f.git(args.repo,"rev-parse","HEAD")==f.DH and not f.git(args.repo,"status","--porcelain","--untracked-files=no"),"DataHub checkout")
    folder,doc=f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1,"GPU 0 required")
    here=Path(__file__).resolve().parent
    check(not f.git(here,"status","--porcelain","--untracked-files=no"),"Modified checkout")
    train,dev,spec=f.dataset(folder,doc,args.root,"cifar10")
    data=(torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
          torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
    cases,comparisons={},[]
    with ZipFile(args.source) as src:
        prior=json.loads(src.read("run.json"))
        env=dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
                 cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),
                 fedagghub=f.fedagghub.__version__,host=platform.node(),
                 gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK)
        pc01=env["host"]=="STU-CZC6237384"
        for k,v in env.items():
            if pc01 and k=="host":
                check(prior[k]=="STU-CZC623738D","Unexpected E56 source")
                continue
            check(prior[k]==v,"Changed E56 environment: "+k)
        if pc01:
            path=args.source.parent/"E57-Images-20261217-134224-343.zip"
            with ZipFile(path) as z:
                files=json.loads(z.read("SHA256.json"))
                check(sum(n.count("/")==1 and n.endswith(".npz") for n in files)==3860,"Incomplete E57")
                check(all(hashlib.sha256(z.read(n)).hexdigest()==v for n,v in files.items()),"E57 integrity")
                key="verification/replay.json"
                check(key in files,"Replay missing")
                proof=json.loads(z.read(key))
                check(proof["reference_sha256"]==PIN and proof["execution_host"]==env["host"] and
                      proof["source_host"]==prior["host"],"Replay provenance")
                rows=proof["checks"]
                check(len(rows)==4 and {v["reference"] for v in rows}==
                      {f"{d}-{seed}-HOMO-E2" for seed in SEEDS for d in ("fashion-mnist","cifar10")}
                      and all(v["rounds"]==[0,1,2,3] and v["parameters_exact"] and v["predictions_exact"]
                              and v["confusions_exact"] for v in rows),"Replay failed")
                env.update(replay_sha256=files[key],reference_host=prior["host"])
            print("E57 archive and PC01 replay verified",flush=True)
        env.update(commit=f.git(here,"rev-parse","HEAD"),source=PIN,rounds=192,
                   architecture="CIFAR ResNet-20 option A",parameters=sum(p.numel() for p in network(42,"cpu").parameters()),
                   batch=64,epochs=2,seeds=list(SEEDS),reserved_test_accessed=False)
        if args.resume:
            check(read(out/"run.json")==env,"Changed run")
        else:
            out.mkdir(parents=True,exist_ok=False)
            save(out/"run.json",env)
        print(env,flush=True)
        check(spec==json.loads(src.read("cifar10-adapter.json")),"Adapter mismatch")
        save(out/"cifar10-adapter.json",spec)
        for seed in SEEDS:
            ref=f"cifar10-{seed}-HOMO-E2"
            mark=json.loads(src.read(ref+"/allocation.json"))
            owner=f.assignment(train[1],seed,False,.5)[0]
            check(np.array_equal(mark["owner"],owner),"E56 ownership mismatch")
            check(mark["calibration_positions"]==np.random.default_rng([seed,817]).permutation(len(owner))[:1024].tolist(),"BN calibration")
            control=[]
            for r in range(161,193):
                with np.load(io.BytesIO(src.read(f"{ref}/round-{r:03}.npz")),allow_pickle=False) as z:
                    control.append(json.loads(str(z["record"])))
            key=f"cifar10-{seed}-HOMO-ResNet20"
            h=trajectory(out,seed,data,mark,env)
            cases[key]=h
            report(out,cases)
            for scope in ("primary","without_flags"):
                for metric in ("accuracy","macro_f1"):
                    base=np.mean([v[scope][metric] for v in control])
                    value=np.mean([v[scope][metric] for v in h[-32:]])
                    row=dict(seed=seed,scope=scope,metric=metric,C7=base,ResNet20=value,delta_pp=100*(value-base))
                    comparisons.append(row)
                    print(row,flush=True)
            write(out/"comparison.csv",comparisons)
    check(len(list(out.glob("*/round-*.npz")))==386,"Incomplete")
    check(digest(args.source)==PIN and f.handoff(args.root)[1]==doc,"Reference changed")
    files = {p.relative_to(out).as_posix():digest(p) for p in out.rglob("*")
             if p.is_file() and p.suffix in (".csv",".json",".npz")}
    tmp = archive.with_suffix(".zip.partial")
    with ZipFile(tmp,"w",ZIP_DEFLATED,compresslevel=1) as z:
        for name in files:
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(tmp) as z:
        check(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),"ZIP verification")
    os.replace(tmp,archive)
    print("PASS",archive,digest(archive))


if __name__=="__main__":
    main()
