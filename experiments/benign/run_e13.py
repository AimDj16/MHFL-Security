"""E1.3 paired benign controls. No updates from shadow fits enter aggregation."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np
from pilot import PIN, allocate
from diagnostics import Probe
from analyse import flags
from e12 import read, verify


def require(condition, message):
    if not condition:
        raise ValueError(message)


def experiment(x, y, dev, labels, clients, strata, seed, mode, reference, key, out,
               observer=None, *, attack=None, device="cpu", prediction_observer=None):
    from fedagghub.heterofl import HeteroFL
    from torch_device import LocalMLP, arrays
    from fedagghub.averaging import FedAvg
    from fedagghub.backends.numpy import NumPyBackend
    from fedagghub.core import (ArchitectureRelation, Assignment, Contribution,
                                ModelSpec, ModelState, RoundPlan, run_round)
    from fedagghub.fedrolex import FedRolex
    from fedagghub.heterofl import Layer

    mlp = LocalMLP(x, dev, labels, seed, device)
    backend = NumPyBackend()
    state = arrays(mlp.net(32))
    parent = ModelState(ModelSpec("P", "mlp", 0, tuple(backend.describe(state))), state)
    layers = (Layer("0.weight", ("0.bias",)), Layer("2.weight", ("2.bias",)))
    rates = {str(i): (.25, .5, 1.)[g] for i, g in enumerate(strata)}
    name = key + ("-FedAvg.jsonl" if mode == "H0" else "-FedRolex.jsonl")
    ref = read(reference/name)
    diag = read(reference/"diagnostics"/name)
    require(ref[0]["initial"] == hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest(),
            "Initial model mismatch")
    widths = (32,) if mode == "H0" else (8, 16, 32)
    members = {w: np.flatnonzero(strata == j).tolist() for j, w in enumerate(widths)}
    independent = {}
    train_y = y if attack is None else attack.training_labels(y, clients)
    history = []
    with (out/f"{key}-{mode}.jsonl").open("x") as log:
        for r, expected in enumerate(ref[1:]):
            assignments = tuple(Assignment(str(i), parent.spec) for i in range(30))
            plan = RoundPlan(str(r), r, ArchitectureRelation.STRUCTURALLY_RELATED, assignments)
            strategy = None if mode == "H0" else (FedRolex.prepare(plan, layers, rates, convention="paper")
                        if mode == "C0" else HeteroFL.prepare(plan, layers, rates))
            if mode == "C2" and not r:
                for w in widths:
                    init = strategy.extract(parent, str(members[w][0]), backend=backend)
                    spec = ModelSpec("P", "mlp", 0, tuple(backend.describe(init)))
                    independent[w] = ModelState(spec, init)
            updates = []
            separate = {w: [] for w in widths}
            probes = {w: Probe(independent[w].state if mode == "C2" else parent.state,
                               mlp.restore, mlp.evaluate, r if mode == "C0" else 0) for w in widths}
            records = []
            observed = []
            for i, a in enumerate(assignments):
                assigned = 32 if mode == "H0" else widths[strata[i]]
                ids = np.random.default_rng([seed, r, i]).permutation(np.flatnonzero(clients == i))
                features, targets = mlp.client_batch(ids, train_y)
                # Diagnostics always use clean labels, even if local training did not.
                clean_targets = targets if train_y is y else y[ids]
                for w in (widths if mode == "C0" and attack is None else (assigned,)):
                    if mode == "H0":
                        base = parent.state
                    elif mode == "C2":
                        base = independent[w].state
                    else:
                        donor = i if w == assigned else members[w][0]
                        base = strategy.extract(parent, str(donor), backend=backend)
                    model = mlp.fit(base, features, targets)
                    local = arrays(model)
                    if attack is not None:
                        submitted = attack.submission(base, local, i, r + 1)
                        if submitted is not local:
                            local = submitted
                            model = mlp.restore(local)
                    delta = np.concatenate([(v-base[k]).ravel() for k, v in local.items()])
                    norm = float(np.linalg.norm(delta))
                    probes[w].record(i, base, local, model, features, clean_targets)
                    d = probes[w].rows[-1]
                    if attack is None and w == assigned and (mode in ("C0", "H0") or r == 0):
                        require(norm == expected["clients"][i]["norm"], "Replay norm mismatch")
                        if mode in ("C0", "H0"):
                            require(d == diag[r]["clients"][i], "Diagnostic replay mismatch")
                    if mode == "C2":
                        del d["parent_loss"]
                    records.append(dict(**d, norm=norm, assigned=bool(w == assigned),
                                        dimension=len(delta)))
                    if w != assigned:
                        continue
                    if observer is not None:
                        observed.append({k: local[k]-base[k] for k in local})
                    if mode == "C2":
                        a2 = Assignment(str(i), independent[w].spec)
                        separate[w].append(Contribution(str(r), r, a2, len(ids), local))
                    else:
                        updates.append(Contribution(str(r), r, a, len(ids), local))
            if mode == "C2":
                for w, group in separate.items():
                    require(len(group) == 10, "Incomplete independent group")
                    aa = tuple(Assignment(str(i), independent[w].spec) for i in members[w])
                    sub = RoundPlan(str(r), r, ArchitectureRelation.STRUCTURALLY_RELATED, aa)
                    result = run_round(sub, {"P": independent[w]}, group,
                                       backend=backend, strategy=FedAvg(backend))
                    independent[w] = result.models[0]
                scores = {w: mlp.evaluate(p.state, observer=prediction_observer, round_id=r+1, width=w)
                          for w, p in independent.items()}
            else:
                require(len(updates) == 30, "Incomplete shared aggregation")
                if mode == "H0":
                    parent = run_round(plan, {"P": parent}, updates, backend=backend,
                                       strategy=FedAvg(backend)).models[0]
                else:
                    parent = strategy.aggregate(parent, updates, backend=backend).result.models[0]
                scores = {32: mlp.evaluate(parent.state, observer=prediction_observer,
                                           round_id=r+1, width=32)}
                if attack is None and (mode in ("C0", "H0") or r == 0):
                    require(scores[32] == expected["macro_f1"], "Parent F1 mismatch")
            info = {w: probes[w].widths[w] for w in widths}
            row = dict(round=r+1, widths=info, dev_f1_after=scores, clients=records)
            print(json.dumps(row, allow_nan=False), file=log, flush=True)
            if observer is not None:
                if mode == "H0":
                    row["placement_widths"] = np.array([8, 16, 32])[strata].tolist()
                observer(row, strategy.mapped if mode in ("C0", "C1") else None, observed)
            history.append(row)
    return history


def summarise(key, mode, history):
    rows = []
    for record in history:
        observed = [c for c in record["clients"] if c["assigned"]]
        require([c["client"] for c in observed] == list(range(30)), "Client mismatch")
        scores = flags(np.array([c["norm"] for c in observed]))
        for w in (8, 16, 32):
            subset = [c for c in observed if c["width"] == w]
            require(len(subset) == 10, "Width mismatch")
            gap = (None if mode == "C2" else np.median(
                [c["loss_before"]-c["parent_loss"] for c in subset]))
            rows.append(dict(setting=key, mode=mode, round=record["round"], width=w,
                             norm=np.median([c["norm"] for c in subset]),
                             loss_before=np.median([c["loss_before"] for c in subset]),
                             loss_drop=np.median([c["loss_before"]-c["loss_after"] for c in subset]),
                             extraction_gap=gap, dev_f1_before=record["widths"][w]["dev_f1_before"],
                             flag_rate=np.mean([scores[c["client"]] for c in subset])))
    return rows


def paired(key, history):
    for row in history:
        lookup = {(c["client"], c["width"]): c for c in row["clients"]}
        require(len(lookup) == 90, "Missing matched measurements")
        for i in range(30):
            full = lookup[i, 32]
            for w in (8, 16):
                sub = lookup[i, w]
                require(sub["parent_loss"] == full["parent_loss"], "Different parent loss")
                yield dict(setting=key, round=row["round"], client=i, width=w,
                           norm_difference=sub["norm"]-full["norm"],
                           loss_before_difference=sub["loss_before"]-full["loss_before"],
                           loss_after_difference=sub["loss_after"]-full["loss_after"])


def run(args):
    from torch_device import configure_device
    from contextlib import redirect_stdout
    import io
    configure_device(args.device)
    base, ref, out = (p.resolve() for p in (args.baseline, args.reference, args.output))
    archive = Path(str(out)+".zip")
    if out.exists() or archive.exists() or base in out.parents or ref in out.parents:
        raise FileExistsError("Choose a fresh output outside both reference directories")
    meta = json.loads((base/"allocation.json").read_text())
    require(meta["allocation_policy"] == "observation" and
            meta["source"] == ("synthetic" if args.synthetic else PIN), "Wrong input")
    require(set(meta["allocations"]) == {f"{s}-{k}" for s in (42,211) for k in ("iid","skew")},
            "Expected four plans")
    def fingerprints():
        return {tag+"/"+str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
                for tag, folder in (("pilot",base),("e12",ref))
                for p in folder.rglob("*.json*") if p.is_file()}
    before = fingerprints()
    with redirect_stdout(io.StringIO()):
        verify(base, ref)
    if args.synthetic:
        rng = np.random.default_rng(211)
        x = rng.normal(size=(1350, 909)).astype("f4")
        dev, x = x[1200:], x[:1200]
        y, labels = np.arange(1200)%10, np.arange(150)%10
        groups = np.arange(len(y))
        groups[:100] //= 2
    else:
        from datahub.adapters.tabular import ton_iot_n5 as n5
        if n5.MANIFEST_SHA256 != PIN:
            raise ValueError("Wrong DataHub adapter")
        pop = n5.load_ton_iot_n5(args.root, category="processed")
        t, d = (pop.get_partition(k).batch for k in ("train", "development"))
        x, dev, groups = t.observations, d.observations, t.group_ids
        y, labels = (np.asarray(b.labels).reshape(-1).astype("int64") for b in (t, d))
    require(np.isfinite(x).all() and np.isfinite(dev).all(), "Nonfinite data")
    out.mkdir(parents=True, exist_ok=False)
    summaries, pairs = [], []
    for key, report in meta["allocations"].items():
        seed, kind = key.split("-")
        seed = int(seed)
        clients, allocation = allocate(y, groups, seed, kind == "skew")
        strata = np.random.default_rng([seed, 90]).permutation(np.repeat(np.arange(3), 10))
        require(all(report[k] == allocation[k] for k in ("allocation","counts"))
                and strata.tolist() == report["strata"], "Training assignment mismatch")
        for mode in ("C0", "C1", "C2"):
            print("Running", key, mode, flush=True)
            history = experiment(x, y, dev, labels, clients, strata, seed, mode, ref, key, out,
                                 device=args.device)
            summaries.extend(summarise(key, mode, history))
            if mode == "C0":
                pairs.extend(paired(key, history))
    require(before == fingerprints(), "Reference changed")
    for name, rows in (("widths", summaries), ("C3-matched", pairs)):
        with (out/(name+".csv")).open("x", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    (out/"allocation.json").write_text(json.dumps(meta))
    (out/"reference-sha256.json").write_text(json.dumps(before, indent=2))
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as bundle:
        for p in out.iterdir():
            bundle.write(p, p.name)
    print("PASS: matched FedRolex replay and unchanged reference logs.", archive)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--root", type=Path)
    src.add_argument("--synthetic", action="store_true")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--baseline", type=Path, default=Path("outputs/benign-observation"))
    parser.add_argument("--reference", type=Path, default=Path("outputs/benign-e12"))
    parser.add_argument("--output", type=Path, default=Path("outputs/benign-e13"))
    run(parser.parse_args())
