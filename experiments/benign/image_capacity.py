"""E5.11 | matched independent ResNet-20 width qualification."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import resnet_pilot as p
from resnet_pilot import f, check, digest, encode, save, read, write, SEEDS, KEEP, report
from unified_resnet import key
from e510_checks import DATASETS, SCOPES, PIN58, images, compare, passed, verify, sidecar
from capacity_checks import WIDTHS, COUNTS, source_hash, structural, inspect_round, summary, import_large

BASE = "b8f9afdfe667f8507856280687cd668c0045d86e"


def audit_models():
    states = {}
    for width in WIDTHS:
        net = p.network(42, "cpu", width)
        states[width] = p.parameters(net)
        check(sum(v.size for v in states[width].values())==COUNTS[width], "Capacity")
        check(sum(isinstance(m,torch.nn.Conv2d) for m in net.modules())==19, "Depth")
        with torch.no_grad():
            logits = net.eval()(torch.zeros(2,3,32,32))
        check(logits.shape==(2,1,10) and torch.isfinite(logits).all().item(), "Logits")
        for child in states.values():
            structural(states[width],child)
        print("PASS",WIDTHS[width],width,COUNTS[width],flush=True)


def prepare(z, out, name, folder, doc, root):
    train, dev, spec = f.dataset(folder,doc,root,name)
    adapter = name+"-adapter.json"
    check(spec==json.loads(z.read(adapter)), "Adapter changed")
    save(out/adapter,spec)
    marks = {}
    for seed in SEEDS:
        mark = json.loads(z.read(key(name,seed)+"/allocation.json"))
        owner = f.assignment(train[1],seed,False,.5)[0]
        check(np.array_equal(mark["owner"],owner) and
              mark["allocation"]==hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest(),
              "Changed allocation")
        check(mark["calibration_positions"]==np.random.default_rng(
            [seed,817]).permutation(len(owner))[:1024].tolist(), "Changed BN sample")
        marks[seed] = mark
    def tensor(x):
        return torch.tensor(images(x,name,spec["normalisation"]),device="cuda")
    return (tensor(train[0]), torch.tensor(train[1],device="cuda"),
            tensor(dev[0]),dev[1],dev[3]),marks


def study(args, env, z, folder, doc):
    out = args.out
    proof = {}
    replay = out/"verification"
    replay.mkdir(exist_ok=True)
    save(out/"E510-run.json",json.loads(z.read("run.json")))
    # Complete all matched prefix comparisons before spending time on smaller models.
    for name in DATASETS:
        data,marks = prepare(z,out,name,folder,doc,args.root)
        for seed in SEEDS:
            k = key(name,seed)
            print("Verifying Large",k,flush=True)
            p.trajectory(replay,seed,data,marks[seed],env,dataset=name,limit=3)
            proof[k] = [compare((replay/k/file).read_bytes(), z.read(k+"/"+file))
                        for file in (f"round-{r:03}.npz" for r in range(4))]
            save(out/"replay.json",proof)
            check(passed(proof[k]),"Large prefix mismatch: "+k)
            import_large(z,out,k)
        del data
        torch.cuda.empty_cache()

    cases, rows = {}, []
    for name in DATASETS:
        data,marks = prepare(z,out,name,folder,doc,args.root)
        for seed in SEEDS:
            base = key(name,seed)
            for width in (16,4,8):
                k = base if width==16 else base+f"-w{width}"
                print("CASE",k,WIDTHS[width],flush=True)
                if width!=16:
                    mark = dict(marks[seed], widths=[4*width]*30,
                                stage_channels=[width,2*width,4*width],reference=base)
                    p.trajectory(out,seed,data,mark,env,dataset=name,width=width)
                h = [inspect_round((out/k/f"round-{r:03}.npz").read_bytes(),
                                   width,r,data[3],data[4],KEEP) for r in range(193)]
                cases[k] = h
                for scope in SCOPES:
                    rows.append(summary(name,seed,width,h,cases[base],scope))
                write(out/"capacity.csv",rows)
                report(out,cases)
                print("VALIDATED",len(cases),"/12",rows[-2],flush=True)
        del data
        torch.cuda.empty_cache()
    check(len(cases)==12 and len(list(out.glob("*/round-*.npz")))==2316,"Incomplete matrix")
    paired = []
    for name in DATASETS:
        for width,label in WIDTHS.items():
            for scope in SCOPES:
                pair = [r for r in rows if (r["dataset"],r["capacity"],r["scope"])==(name,label,scope)]
                check(len(pair)==2,"Seed coverage")
                paired.append(dict(dataset=name,capacity=label,scope=scope,
                    parameters=COUNTS[width],seed_range_pp=100*np.ptp([r["macro_f1_32"] for r in pair]),
                    **{metric:np.mean([r[metric] for r in pair]) for metric in
                       ("accuracy32","macro_f1_32","delta_vs_large_pp","worst_class_f1","compute_s")}))
    write(out/"paired.csv",paired)


def main():
    parser = argparse.ArgumentParser()
    for arg in ("out","root","repo","source"):
        parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    args = parser.parse_args()
    out = args.out
    archive = Path(str(out)+".zip")
    here = Path(__file__).resolve().parent
    for repo in (here,args.repo):
        check(not f.git(repo,"status","--porcelain","--untracked-files=no"),"Dirty checkout")
    check(f.git(args.repo,"rev-parse","HEAD")==f.DH,"DataHub revision")
    sha = source_hash(args.source)
    folder,doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1,"One visible GPU required")
    audit_models()
    with ZipFile(args.source) as z:
        verify(z)
        old = json.loads(z.read("run.json"))
        expected = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
            cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
            host=platform.node(),gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK,
            commit=BASE,source=p.PIN,e58=PIN58,datasets=list(DATASETS),clients=30,aggregation="FedAvg",
            architecture="CIFAR ResNet-20 option A",parameters=269722,rounds=192,batch=64,epochs=2,
            seeds=list(SEEDS),window=[161,192],reserved_test_accessed=False)
        for k,v in expected.items():
            check(old[k]==v,"Incompatible E5.10 "+k)
        check(sum(n.count("/")==1 and n.endswith(".npz") for n in z.namelist())==772,
              "E5.10 incomplete")
        env = dict(old,commit=f.git(here,"rev-parse","HEAD"),source=sha,
                   source_name=args.source.name,stage="E5.11",mode="HOMO",
                   parameters={WIDTHS[w]:COUNTS[w] for w in WIDTHS},
                   stages={WIDTHS[w]:[w,2*w,4*w] for w in WIDTHS})
        if args.resume:
            check(read(out/"run.json")==env,"Resume mismatch")
        else:
            check(not archive.exists(), "Archive exists")
            out.mkdir(exist_ok=False)
            save(out/"run.json",env)
        if not archive.exists():
            study(args,env,z,folder,doc)
    check(source_hash(args.source)==sha and f.handoff(args.root)[1]==doc,"Inputs changed")
    files = {v.relative_to(out).as_posix():digest(v) for v in out.rglob("*")
             if v.is_file() and v.suffix in (".csv",".json",".npz")}
    if not archive.exists():
        tmp = archive.with_suffix(".zip.partial")
        with ZipFile(tmp,"w",ZIP_DEFLATED,compresslevel=1) as z:
            for name in files:
                z.write(out/name,name)
            z.writestr("SHA256.json",encode(files))
        with ZipFile(tmp) as z:
            check(verify(z)==files,"Archive verification")
        tmp.rename(archive)
    with ZipFile(archive) as z:
        check(verify(z)==files, "Archive differs from output")
    print("PASS",archive,sidecar(archive))


if __name__ == "__main__":
    main()
