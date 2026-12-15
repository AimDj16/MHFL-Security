"""Replay the archived E1.3 settings with a passive R2 observer."""
import argparse
from contextlib import ExitStack
import hashlib
import json
import tempfile
from pathlib import Path
import numpy as np
from pilot import PIN, allocate
from run_e13 import experiment,require
from e12 import read
from r2 import observe
from attacks import Attack, KINDS, LEVELS
from e15 import FEATURES
from class_evidence import ClassEvidence
from torch_device import configure_device


def collect(entry, row, mapped, updates, seed, mode, name):
    measured = observe(row, mapped, updates, seed, mode, actual=name)
    if not entry:
        entry.update(measured, magnitudes={}, dev_f1_after={})
    else:
        for field in ("round", "shared_hidden", "widths", "ranks"):
            require(entry[field] == measured[field], "Unpaired attack trajectory")
        entry["features"].update(measured["features"])
    entry["magnitudes"][name] = [[c["delta_norms"][k] for k in FEATURES]
                                 for c in row["clients"] if c["assigned"]]
    entry["dev_f1_after"][name] = row["dev_f1_after"]


def run(args):
    out, ref, prior = [p.resolve() for p in (args.output,args.reference,args.prior)]
    if out.exists() or any(p in out.parents for p in (ref,prior,args.baseline.resolve())):
        raise FileExistsError("Choose a fresh destination outside previous results")
    controls = {"homogeneous": ("H0",), "heterogeneous": ("C0","C1","C2"),
                "all": ("H0","C0","C1","C2")}[args.controls]
    configure_device(args.device)
    meta=json.loads((prior/"allocation.json").read_text())
    require(meta["source"]==("synthetic" if args.synthetic else PIN) and
            meta["allocation_policy"]=="observation","Wrong allocation")
    require(set(meta["allocations"])=={f"{s}-{d}" for s in (42,211) for d in ("iid","skew")},"Incomplete plans")
    def hashes():
        return {name+"/"+str(f.relative_to(folder)):hashlib.sha256(f.read_bytes()).hexdigest()
                for name,folder in (("pilot",args.baseline),("e12",ref),("e13",prior))
                for f in folder.rglob("*") if f.is_file()}
    before=hashes()
    for name,digest in json.loads((prior/"reference-sha256.json").read_text()).items():
        normal = name.replace(chr(92),"/")
        require(any(k.replace(chr(92),"/")==normal and v==digest for k,v in before.items()),"Baseline changed")
    if args.synthetic:
        rng = np.random.default_rng(211)
        x = rng.normal(size=(1350, 909)).astype("f4")
        dev, x = x[1200:], x[:1200]
        y, labels = np.arange(1200)%10, np.arange(150)%10
        groups = np.arange(len(y))
        groups[:100] //= 2
        dev_groups = np.arange(len(labels))
        names = tuple(f"class_{i}" for i in range(10))
    else:
        from datahub.adapters.tabular import ton_iot_n5 as n5
        if n5.MANIFEST_SHA256 != PIN:
            raise ValueError("Wrong DataHub adapter")
        pop = n5.load_ton_iot_n5(args.root, category="processed")
        t, d = (pop.get_partition(k).batch for k in ("train", "development"))
        x, dev, groups = t.observations, d.observations, t.group_ids
        y, labels = (np.asarray(b.labels).reshape(-1).astype("int64") for b in (t, d))
        dev_groups, names = d.group_ids, pop.schema.class_names
    require(np.isfinite(x).all() and np.isfinite(dev).all(), "Nonfinite data")
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        outcomes = None
        if args.class_evidence:
            stream = stack.enter_context((out/"class-evidence.csv").open("x", newline=""))
            outcomes = ClassEvidence(stream, labels, dev_groups, names)
        for key,report in meta["allocations"].items():
            s,kind=key.split("-")
            seed=int(s)
            clients,check=allocate(y,groups,seed,kind=="skew")
            strata=np.array(report["strata"])
            require(check["allocation"]==report["allocation"],"Assignment mismatch")
            for mode in controls:
                print(key,mode,flush=True)
                evidence=[]
                def observer(row,mapped,updates):
                    if args.attacks:
                        evidence.append({})
                        collect(evidence[-1], row, mapped, updates, seed, mode, "clean-0")
                    else:
                        evidence.append(observe(row,mapped,updates,seed,mode))
                history=experiment(x,y,dev,labels,clients,strata,seed,mode,ref,key,Path(tmp),observer,
                                   device=args.device, prediction_observer=(
                                       outcomes.observe(key, mode, "clean-0") if outcomes else None))
                name=f"{key}-{mode}.jsonl"
                if mode != "H0":  # H0 is checked directly against E1.2 FedAvg in experiment.
                    require(json.loads(json.dumps(history))==read(prior/name),"E1.3 replay differs: "+name)
                require(len(history)==(2 if args.synthetic else 32),"Incomplete replay")
                if args.attacks:
                    for kind in KINDS:
                        for percent in LEVELS:
                            attack = Attack(kind, percent, seed, strata)
                            def record(row, mapped, updates):
                                collect(evidence[row["round"]-1], row, mapped, updates,
                                        seed, mode, attack.name)
                            folder = Path(tmp)/attack.name
                            folder.mkdir(exist_ok=True)
                            experiment(x,y,dev,labels,clients,strata,seed,mode,ref,key,
                                       folder,record,attack=attack,device=args.device,
                                       prediction_observer=(
                                           outcomes.observe(key, mode, attack.name) if outcomes else None))
                with (out/name).open("x") as f:
                    for entry in evidence:
                        print(json.dumps(entry,allow_nan=False),file=f)
    require(hashes()==before,"Prior results changed")
    manifest = dict(source=meta["source"], hashes=before, device=args.device, controls=controls)
    if args.class_evidence:
        manifest["class_evidence_sha256"] = hashlib.sha256((out/"class-evidence.csv").read_bytes()).hexdigest()
    if args.attacks:
        manifest.update(propagated=True, attacks=KINDS, percentages=LEVELS,
                        placement_stream=202, label_stream=301, gaussian_stream=302,
                        feature_order=FEATURES, noise_energy_ratio=1)
    (out/"verified.json").write_text(json.dumps(manifest,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    src=p.add_mutually_exclusive_group(required=True)
    src.add_argument("--root",type=Path)
    src.add_argument("--synthetic",action="store_true")
    p.add_argument("--baseline",type=Path,default=Path("outputs/benign-observation"))
    p.add_argument("--reference",type=Path,default=Path("outputs/benign-e12"))
    p.add_argument("--prior",type=Path,default=Path("outputs/benign-e13"))
    p.add_argument("--controls", choices=("homogeneous","heterogeneous","all"), default="heterogeneous")
    p.add_argument("--device", choices=("cpu","cuda"), default="cpu")
    p.add_argument("--class-evidence", action="store_true", help="Aggregate paired development recall by class")
    p.add_argument("--attacks", action="store_true", help="Train separate poisoned trajectories")
    p.add_argument("--output",type=Path)
    args = p.parse_args()
    if args.output is None:
        args.output = Path("outputs/attacks" if args.attacks else "outputs/e22-r2")
    run(args)
