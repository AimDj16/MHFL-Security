"""E6.0D.3A. Fixed E6 client populations, paired clean development runs."""
import argparse
import hashlib
import io
import json
import platform
import subprocess
from contextlib import ExitStack
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import client_homo as h
import ids_matrix as m
from client_homo import opt, check, save

HOMO = "E60D2-HOMO-20261217-183012-832.zip"
PIN = "26636216951172eb85a9e67073ad62e4c5016a5041ab6fa25555de29a382c190"
MODES = [("HS","FedAvg")] + [(mode,rule) for mode in ("HM","HSM") for rule in m.METHODS]


def verify(root):
    h.verify(root)
    check(opt.digest(root/HOMO)==PIN,"HOMO checksum mismatch")


def validate_skew(y,k,seed,expected):
    owner,err,_=m.allocate_alpha(y,seed,k,.1)
    check(err<=1 and np.array_equal(owner,expected) and
          np.ptp(np.bincount(owner,minlength=30))<=1,"Stage B skew allocation mismatch")
    return hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()


def preflight(data,d,seed,env,baseline,stage):
    tag=f"{d}-{seed}-IID-{m.POLICY[d]}"
    mark=json.loads(baseline.read(tag+"/manifest.json"))
    history=json.loads(baseline.read(tag+"/history.json"))
    check([r["round"] for r in history]==list(range(env["rounds"]+1)),"HOMO history")
    # Repeat the E4.4 initialisation with the B.2 feature dimensions.
    model,state,_,_,fresh,_=m.setup(data,d,seed,"HM",env,None)
    for key in ("classes","manifest","initial","architecture","policy","settings","allocation",
                "seed","train","development","python","numpy","torch","gpu","fedagghub","rounds","inputs"):
        check(mark[key]==fresh[key],"HOMO mismatch "+key)
    actual=m.measure(model.restore(state),model.dev,m.torch.tensor(data[3],device=model.device),model.k)
    check(np.array_equal(actual["confusion"],history[0]["confusion"]),"HOMO round zero")
    expected=np.load(io.BytesIO(stage.read(f"{d}/{seed}-skew.npy")),allow_pickle=False)
    skew=validate_skew(data[1],model.k,seed,expected)
    return mark,history[0]["confusion"],skew,m.summary(tag,history)["mean32_macro_f1"]


def paired(out,data,d,seed,env,baseline,stage,rows):
    base,initial,skew,homo=preflight(data,d,seed,env,baseline,stage)
    scores={}
    for mode,method in MODES:
        print("Starting",len(rows)+1,"of 20",d,seed,mode,method,flush=True)
        if mode=="HS":
            row=opt.run_one(out,data,d,seed,m.POLICY[d],mode,env,None)
        else:
            row=m.run_one(out,data,d,seed,mode,method,env,None)
        folder=out/row["experiment"]
        mark=opt.read(folder/"manifest.json")
        history=opt.read(folder/"history.json")
        check(mark["initial"]==base["initial"] and np.array_equal(initial,history[0]["confusion"]),
              "Unmatched initialisation")
        check(mark["allocation"]==(base["allocation"] if mode=="HM" else skew),"Owner drift")
        check([v["round"] for v in history]==list(range(env["rounds"]+1)) and
              all(len(v["clients"])==30 for v in history[1:]) and
              len(list(folder.glob("round-*.npz")))==len(history),"Incomplete trajectory")
        score=row["mean32_macro_f1"]
        scores[mode,method]=score
        ref=scores["HS","FedAvg"] if mode=="HSM" else homo
        item={k:row[k] for k in ("experiment","dataset","seed","mode","architecture","policy",
              "mean32_accuracy","mean32_macro_f1","sd32_macro_f1","mean32_weighted_f1","mean32_loss",
              "worst_class","worst_f1","replayed","round_seconds","payload_MiB")}
        rows.append(dict(item,method=method,reference="HS" if mode=="HSM" else "HOMO",
                         reference_f1=ref,delta_pp=100*(score-ref),homo_f1=homo,
                         allocation=mark["allocation"]))
        opt.write(out/"summary.csv",rows)
    return [dict(dataset=d,seed=seed,method=rule,HOMO=homo,HS=scores["HS","FedAvg"],
                 HM=scores["HM",rule],HSM=scores["HSM",rule],
                 interaction_pp=100*((scores["HSM",rule]-scores["HS","FedAvg"])-(scores["HM",rule]-homo)))
            for rule in m.METHODS]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--resume",action="store_true")
    args=p.parse_args()
    out=args.out.resolve()
    root=out.parent
    dest=Path(str(out)+".zip")
    check(not dest.exists() and out.exists()==args.resume,"Existing archive or incorrect resume")
    opt.configure_device("cuda")
    env=dict(device="cuda",rounds=192,host=platform.node(),python=platform.python_version(),
             numpy=np.__version__,torch=str(opt.torch.__version__),fedagghub=opt.fedagghub.__version__,
             gpu=opt.torch.cuda.get_device_name(0),inputs=h.PINS,homo_sha256=PIN,
             commit=subprocess.check_output(["git","-C",str(Path(__file__).parent),"rev-parse","HEAD"],text=True).strip())
    check((env["python"],env["numpy"],env["torch"],env["fedagghub"])==
          ("3.14.6","2.3.5","2.14.1+cu130","0.1.0.dev8"),"PC02 E4 environment mismatch")
    verify(root)
    if args.resume:
        check(opt.read(out/"run.json")==env,"Resume context changed")
    else:
        out.mkdir()
        save(out/"run.json",env)
    rows,contrasts=[],[]
    with ExitStack() as stack:
        zips=[stack.enter_context(ZipFile(root/n)) for n in h.PINS if n.endswith(".zip")]
        baseline=stack.enter_context(ZipFile(root/HOMO))
        for d in h.SPEC:
            data=h.dataset(zips,d)
            for seed in m.SEEDS:
                contrasts.extend(paired(out,data,d,seed,env,baseline,zips[1],rows))
                opt.write(out/"paired.csv",contrasts)
            del data
    check(len(rows)==20 and len(contrasts)==8,"Queue incomplete")
    opt.analyse(out,[r["experiment"] for r in rows],phase="training")
    verify(root)
    import uuid
    tmp=out.with_suffix("."+uuid.uuid4().hex+".partial")
    with ZipFile(tmp,"x",ZIP_DEFLATED) as z:
        for path in sorted(out.rglob("*")):
            if path.is_file():
                z.write(path,path.relative_to(out).as_posix())
    with ZipFile(tmp) as z:
        check(z.testzip() is None and sum(n.endswith(".npz") for n in z.namelist())==3860,"Archive verification")
    tmp.rename(dest)
    sha=opt.digest(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        print(sha,dest.name,file=f)
    print("PASS 20 trajectories, 3860 checkpoints",dest,sha)


if __name__=="__main__":
    main()
