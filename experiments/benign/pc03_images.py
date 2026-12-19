"""Independent E6.0-A image worker with a PC01 E5.8 cross-machine check."""
import argparse
import hashlib
import platform
import subprocess
import tempfile
from pathlib import Path
import numpy as np
import torch

import resnet_pilot as p
from resnet_pilot import f, check, digest, save, read
from image_e60a import study, publish, key, SEEDS, DATASETS, SPLIT_SEED, immutable
from pc03_contract import fingerprint, PIN58


def qualify(args,folder,doc,ref,env):
    train,dev,_ = f.dataset(folder,doc,args.root,"cifar10")
    data = (torch.tensor(train[0],device="cuda"),torch.tensor(train[1],device="cuda"),
            torch.tensor(dev[0],device="cuda"),dev[1],dev[3])
    results = {}
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        for seed in SEEDS:
            target = ref["checks"][str(seed)]
            owner,audit = f.assignment(train[1],seed,False,.5)
            cal = np.random.default_rng([seed,817]).permutation(len(owner))[:1024]
            check(audit["allocation"]==target["allocation"] and
                  hashlib.sha256(cal.astype("<i8").tobytes()).hexdigest()==target["calibration"],
                  "E5.8 ownership or calibration mismatch")
            base = Path(temp)/key("cifar10",seed)
            base.mkdir()
            save(base/"execution.json",dict(lanes=1))
            mark = dict(owner=owner,calibration_positions=cal)
            p.trajectory(Path(temp),seed,data,mark,env,limit=3)
            got = [fingerprint((base/f"round-{i:03}.npz").read_bytes()) for i in range(4)]
            for i,row in enumerate(got):
                diff = [k for k in row if target["rounds"][i][k]!=row[k]]
                check(not diff, f"PC01 mismatch seed {seed}, round {i}: {diff}")
            results[str(seed)] = got
            print("PASS PC01 CIFAR-10 E5.8 rounds 0-3",seed,flush=True)
    return results


def main(*,hs=False):
    parser = argparse.ArgumentParser()
    for k in ("repo","root","out"):
        parser.add_argument("--"+k,type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    for repo in (here,args.repo):
        check(not f.git(repo,"status","--porcelain","--untracked-files=no"),"Dirty repository")
    check(f.git(args.repo,"rev-parse","HEAD")==f.DH,"DataHub revision")
    folder,doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(platform.node()=="STU-CZC623738S" and torch.cuda.device_count()==1,"PC03 GPU required")
    proof = here/"pc01_e58_reference.json"
    ref = read(proof)
    check(ref["archive"]==PIN58,"Wrong reference")
    runtime = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
             cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
             gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK)
    for k,v in runtime.items():
        check(ref["runtime"][k]==v,"Runtime mismatch "+k)
    driver = subprocess.check_output(["nvidia-smi","--query-gpu=driver_version",
                                      "--format=csv,noheader"],text=True).strip()
    env = dict(runtime,host=platform.node(),driver=driver,commit=f.git(here,"rev-parse","HEAD"),
            source=f.LOCK,reference=PIN58,reference_sha256=digest(proof),
            stage="E6.0-A-images",datasets=list(DATASETS),mode="HOMO",aggregation="FedAvg",
            architecture="ResNet-20 Option A",parameters=269722,stages=[16,32,64],batch=64,
            epochs=2,rounds=192,seeds=list(SEEDS),clients=30,split_seed=SPLIT_SEED,
            split=[90,5,5],window=[161,192],reserved_test_accessed=False,
            bn="1024 client-only images for evaluator recalibration",full_participation=True)
    if hs:
        from image_hs import ALPHA, PINS, PC01_RUN, PC01_COMMIT
        env.update(stage="E6.0-B-images",mode="HS",alpha=ALPHA,
                   partition_sha256=PINS,pc01_run=PC01_RUN,pc01_commit=PC01_COMMIT)
    out = args.out
    archive = Path(str(out)+".zip")
    if args.resume:
        check(read(out/"run.json")==env,"Changed resume configuration")
    else:
        check(not out.exists() and not archive.exists(),"Use -Resume for existing evidence")
    if hs:
        run_hs(args,folder,doc,ref,env,archive)
    else:
        f.dataset(folder,doc,args.root,"fashion-mnist")
        results = qualify(args,folder,doc,ref,env)
        torch.cuda.empty_cache()
        print("PASS both adapters and PC01 prefix. Only continue if E6.0-A is unassigned on PC01.",flush=True)
        if input("Enter PC03 to train, or press Enter to finish checks only: ").strip()!="PC03":
            print("Qualification only. No E6 training started.")
            return
        if not args.resume:
            out.mkdir(exist_ok=False)
            save(out/"run.json",env)
        immutable(out/"pc01_replay.json",results)
        if not archive.exists():
            study(args,folder,doc,None,env)
    check(f.handoff(args.root)[1]==doc,"DataHub changed")
    publish(out,archive)


def run_hs(args,folder,doc,ref,env,archive):
    from image_e60a import prepare
    from image_hs import verify_partitions, skew
    out = args.out
    if not args.resume:
        out.mkdir(exist_ok=False)
        save(out/"run.json",env)
    if archive.exists():
        verify_partitions(out)
        return
    prepared = {d:prepare(args,folder,doc,d,None) for d in DATASETS}
    proof = verify_partitions(out)
    immutable(out/"partition_verification.json",proof)
    for name,value in proof["actual"].items():
        print("PASS PC01 partition",name,value,flush=True)
    rows = []
    for name in DATASETS:
        cpu,marks = prepared[name]
        for seed in SEEDS:
            mark,audit = skew(name,seed,cpu[1],marks[seed])
            marks[seed] = mark
            rows.append(audit)
            print("HS allocation",audit,flush=True)
    immutable(out/"ownership.json",rows)
    f.write(out/"severity.csv",rows)
    replay = qualify(args,folder,doc,ref,env)
    immutable(out/"pc01_replay.json",replay)
    torch.cuda.empty_cache()
    print("PASS PC03 qualification. Starting four HS trajectories.",flush=True)
    study(args,folder,doc,None,env,prepared=prepared)
    verify_partitions(out)


if __name__=="__main__":
    main()
