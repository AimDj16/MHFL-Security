"""E5.10 | paired HOMO development study on PC01."""
import argparse
import hashlib
import json
import math
import platform
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import resnet_pilot as p
from resnet_pilot import f, check, digest, encode, save, read, write, SEEDS, report
from e510_checks import import_case, records, DATASETS, SCOPES, PIN58, images, compare, passed, verify, sidecar


def key(name, seed):
    return f"{name}-{seed}-HOMO-ResNet20"


def prepare(name, folder, doc, root, source, prior, out):
    train, dev, spec = f.dataset(folder, doc, root, name)
    adapter = name + "-adapter.json"
    check(spec == json.loads(source.read(adapter)), "E56 adapter mismatch")
    if name == "cifar10":
        check(spec == json.loads(prior.read(adapter)), "E58 adapter mismatch")
    save(out/adapter, spec)
    marks = {}
    for seed in SEEDS:
        mark = json.loads(source.read(f"{name}-{seed}-HOMO-E2/allocation.json"))
        owner = f.assignment(train[1], seed, False, .5)[0]
        check(np.array_equal(mark["owner"], owner), "Client ownership changed")
        check(mark["allocation"] == hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest(),
              "Allocation mismatch")
        check(mark["calibration_positions"] == np.random.default_rng(
            [seed, 817]).permutation(len(owner))[:1024].tolist(), "Calibration changed")
        if name == "cifar10":
            check(mark == json.loads(prior.read(key(name, seed)+"/allocation.json")), "E58 split")
        marks[seed] = mark
    def tensor(x):
        return torch.tensor(images(x, name, spec["normalisation"]), device="cuda")
    return (tensor(train[0]), torch.tensor(train[1], device="cuda"),
            tensor(dev[0]), dev[1], dev[3]), marks


def replay(out, data, marks, env, prior):
    folder = out/"verification"
    folder.mkdir(exist_ok=True)
    checks = {}
    for seed in SEEDS:
        prefix = key("cifar10", seed)
        p.trajectory(folder, seed, data, marks[seed], env, limit=3)
        checks[str(seed)] = [compare((folder/prefix/file).read_bytes(), prior.read(prefix+"/"+file))
                             for file in (f"round-{r:03}.npz" for r in range(4))]
    reuse = all(passed(v) for v in checks.values())
    proof = dict(source=PIN58, checks=checks, reuse=reuse)
    if (out/"replay.json").exists():
        check(read(out/"replay.json") == proof, "Replay decision changed")
    save(out/"replay.json", proof)
    print("E5.8 exact prefix replay", proof, flush=True)
    return reuse


def study(args, env, source, prior, folder, doc):
    out = args.out
    cases, comparisons, provenance = {}, [], []
    save(out/"E58-run.json", json.loads(prior.read("run.json")))
    for name in DATASETS:
        data, marks = prepare(name, folder, doc, args.root, source, prior, out)
        reuse = name == "cifar10" and replay(out, data, marks, env, prior)
        for seed in SEEDS:
            prefix = key(name, seed)
            if reuse:
                h = import_case(out, prior, prefix)
            else:
                h = p.trajectory(out, seed, data, marks[seed], env, dataset=name)
            cases[prefix] = h
            provenance.append(dict(experiment=prefix, origin="E5.8" if reuse else "E5.10",
                                   samples_per_client=len(data[0])//30,
                                   local_steps=2*math.ceil(len(data[0])/30/64)))
            base = records(source, f"{name}-{seed}-HOMO-E2", 161)
            for scope in SCOPES:
                for metric in ("accuracy", "macro_f1"):
                    a = np.mean([v[scope][metric] for v in base])
                    b = np.mean([v[scope][metric] for v in h[-32:]])
                    comparisons.append(dict(dataset=name, seed=seed, scope=scope, metric=metric,
                        C7_batch=base[-1]["batch"], ResNet20_batch=64, C7=a, ResNet20=b,
                        delta_pp=100*(b-a)))
            report(out, cases)
            write(out/"comparison.csv", comparisons)
            write(out/"origins.csv", provenance)
            print(prefix, provenance[-1], comparisons[-3], flush=True)
        del data
        torch.cuda.empty_cache()
    check(len(cases)==4 and len(list(out.glob("*/round-*.npz")))==772, "Incomplete matrix")


def main():
    parser = argparse.ArgumentParser()
    for arg in ("out", "repo", "root", "source", "prior"):
        parser.add_argument("--"+arg, type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    out = args.out
    archive = Path(str(out)+".zip")
    here = Path(__file__).resolve().parent
    for repo in (here, args.repo):
        check(not f.git(repo, "status", "--porcelain", "--untracked-files=no"), "Dirty checkout")
    check(f.git(args.repo, "rev-parse", "HEAD")==f.DH, "DataHub revision")
    check(digest(args.source)==p.PIN and digest(args.prior)==PIN58, "Source checksum")
    folder, doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1, "One visible GPU required")
    env = dict(python=platform.python_version(), numpy=np.__version__, torch=str(torch.__version__),
               cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version(),
               fedagghub=f.fedagghub.__version__, host=platform.node(), gpu=torch.cuda.get_device_name(),
               datahub=f.DH, handoff=f.LOCK, source=p.PIN, rounds=192, seeds=list(SEEDS),
               architecture="CIFAR ResNet-20 option A", parameters=269722, batch=64, epochs=2,
               reserved_test_accessed=False)
    check(sum(v.numel() for v in p.network(42,"cpu").parameters())==269722, "Parameter count")
    with ZipFile(args.source) as source, ZipFile(args.prior) as prior:
        verify(prior)
        old = json.loads(prior.read("run.json"))
        for k,v in env.items():
            check(old[k]==v, "E58 environment mismatch: "+k)
        env.update(commit=f.git(here,"rev-parse","HEAD"), e58=PIN58, datasets=list(DATASETS),
                   clients=30, aggregation="FedAvg", fashion="black border 2px, repeat channels",
                   augmentation="32px DataHub crop and flip", window=[161,192])
        if args.resume:
            check(read(out/"run.json")==env, "Changed run configuration")
        else:
            check(not archive.exists(), "Archive exists")
            out.mkdir(exist_ok=False)
            save(out/"run.json", env)
        if not archive.exists():
            study(args, env, source, prior, folder, doc)
    check(digest(args.source)==p.PIN and digest(args.prior)==PIN58 and
          f.handoff(args.root)[1]==doc, "Inputs changed")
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
