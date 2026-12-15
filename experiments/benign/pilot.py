"""Benign feasibility only. Default mode qualifies allocations without training."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

PIN = "e856e56036034a92c04acc504f1ef865a5f16b04e7df26aff6ce49e3c63c84f5"


def _greedy(y, groups, seed, skew):
    rng = np.random.default_rng(seed)
    groups = np.asarray(groups).reshape(-1)
    if len(y) != len(groups) or not np.array_equal(np.unique(y), np.arange(10)):
        raise ValueError("Expected ten classes and one group per example")
    _, inv, counts = np.unique(groups, return_inverse=True, return_counts=True)
    hist = np.bincount(10*inv + y, minlength=10*len(counts)).reshape(-1, 10)
    targets = np.ones((30, 10))
    if skew:
        targets = rng.dirichlet(np.full(30, .5), size=10).T
    # Iterative proportional fitting matches class totals and expected client sizes.
    for _ in range(100):
        targets *= hist.sum(0) / targets.sum(0)
        targets *= (len(y)/30) / targets.sum(1, keepdims=True)
    remaining = targets.copy()
    owner = np.full(len(hist), -1, dtype=int)
    capacity = np.full(30, len(y)//30)
    capacity[rng.permutation(30)[:len(y)%30]] += 1
    for i in np.flatnonzero(counts > 1)[np.argsort(-counts[counts > 1])]:
        score = remaining @ hist[i]
        score[capacity < counts[i]] = -np.inf
        if not np.isfinite(score).any():
            raise ValueError("Cannot fit intact group into balanced clients")
        j = score.argmax()
        capacity[j] -= counts[i]
        remaining[j] -= hist[i]
        owner[i] = j
    singles = np.flatnonzero(counts == 1)
    for c in rng.permutation(10):
        ids = rng.permutation(singles[hist[singles, c] == 1])
        for j in np.argsort(-remaining[:, c]):
            n = min(len(ids), capacity[j], max(0, round(remaining[j, c])))
            owner[ids[:n]] = j
            ids = ids[n:]
            capacity[j] -= n
    rest = np.flatnonzero(owner < 0)
    owner[rest] = rng.permutation(np.repeat(np.arange(30), capacity))
    clients = owner[inv]
    return clients


def _stratified(y, seed):
    rng = np.random.default_rng(seed)
    order = rng.permutation(30)
    clients = np.full(len(y), -1, dtype=int)
    offset = 0
    # Continue the cycle across classes so rounding cannot accumulate.
    for c in rng.permutation(10):
        rows = rng.permutation(np.flatnonzero(y == c))
        clients[rows] = order[(offset + np.arange(len(rows))) % 30]
        offset += len(rows)
    return clients


def allocate(y, groups, seed, skew, policy="observation"):
    y = np.asarray(y).reshape(-1)
    groups = np.asarray(groups).reshape(-1)
    if len(groups) != len(y) or not np.array_equal(np.unique(y), np.arange(10)):
        raise ValueError("Expected ten classes and one group per row")
    if policy == "group":
        clients = _greedy(y, groups, seed, skew)
    elif policy == "observation":
        clients = (_greedy(y, np.arange(len(y)), seed, True) if skew
                   else _stratified(y, seed))
    else:
        raise ValueError("Unknown allocation policy")

    # Each position in this vector represents exactly one training row.
    if clients.shape != y.shape or np.any((clients < 0) | (clients >= 30)):
        raise ValueError("Invalid row ownership")
    _, inv = np.unique(groups, return_inverse=True)
    owners = np.bincount(np.unique(inv * 30 + clients) // 30)
    shared = owners > 1
    if policy == "group" and shared.any():
        raise ValueError("Split feature group")
    observed = np.bincount(10*clients+y, minlength=300).reshape(30, 10)
    sizes = observed.sum(1)
    if sizes.min() < 1 or np.ptp(sizes) > 1:
        raise ValueError("Size imbalance")
    tv = .5*np.abs(observed/sizes[:, None] - observed.sum(0)/len(y)).sum(1)
    if not np.array_equal(observed.sum(0), np.bincount(y)):
        raise ValueError("Class totals differ")
    spread = np.ptp(observed, axis=0)
    if policy == "observation" and not skew and (
            tv.max() > .005 or spread.max() > 1 or observed.min() == 0):
        raise ValueError("Stratified IID qualification failed")
    return clients, dict(
        rows_assigned_once=len(clients),
        shared_feature_groups=int(shared.sum()),
        rows_in_shared_groups=int(shared[inv].sum()),
        total_feature_groups=len(owners),
        client_tv=tv.tolist(), median_tv=float(np.median(tv)),
        p95_tv=float(np.percentile(tv, 95)), max_tv=float(tv.max()),
        class_count_spread=spread.tolist(),
        missing_classes=[np.flatnonzero(row == 0).tolist() for row in observed],
        counts=observed.tolist(), mean_tv=float(tv.mean()),
        allocation=hashlib.sha256(clients.astype("<i4").tobytes()).hexdigest())


def run(x, y, dev, labels, clients, strata, seed, rolling, rounds, path, diagnostics=False, *, device="cpu"):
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
    from contextlib import ExitStack
    with ExitStack() as stack:
        log = stack.enter_context(path.open("x"))
        if diagnostics:
            from diagnostics import Probe
            side = stack.enter_context((path.parent/"diagnostics"/path.name).open("x"))
        print(json.dumps(dict(round=0, macro_f1=mlp.evaluate(state), allocation=hashlib.sha256(clients.astype("<i4").tobytes()).hexdigest(), initial=hashlib.sha256(b"".join(v.tobytes() for v in state.values())).hexdigest())), file=log)
        for r in range(rounds):
            assignments = tuple(Assignment(str(i), parent.spec) for i in range(30))
            plan = RoundPlan(str(r), r, ArchitectureRelation.STRUCTURALLY_RELATED, assignments)
            if rolling:
                strategy = FedRolex.prepare(plan, layers, rates, convention="paper")
            if diagnostics:
                probe = Probe(parent.state, mlp.restore, mlp.evaluate, r if rolling else 0)
            updates, records = [], []
            for i, a in enumerate(assignments):
                base = strategy.extract(parent, str(i), backend=backend) if rolling else parent.state
                ids = np.random.default_rng([seed, r, i]).permutation(np.flatnonzero(clients == i))
                features, targets = mlp.client_batch(ids, y)
                model = mlp.fit(base, features, targets)
                local = arrays(model)
                delta = np.concatenate([(v-base[k]).ravel() for k, v in local.items()])
                if not np.isfinite(delta).all():
                    raise ValueError("Nonfinite update")
                records.append(dict(client=i, width=len(local["0.bias"]), stratum=int(strata[i]),
                                    norm=float(np.linalg.norm(delta)), dimension=len(delta)))
                if diagnostics:
                    probe.record(i, base, local, model, features, targets)
                updates.append(Contribution(str(r), r, a, len(ids), local))
            if rolling:
                out = strategy.aggregate(parent, updates, backend=backend).result
            else:
                out = run_round(plan, {"P": parent}, updates, backend=backend, strategy=FedAvg(backend))
            if diagnostics:
                probe.write(side, r + 1)
            parent = out.models[0]
            print(json.dumps(dict(round=r+1, macro_f1=mlp.evaluate(parent.state), clients=records)),
                  file=log, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--root", type=Path)
    src.add_argument("--synthetic", action="store_true")
    p.add_argument("--train", action="store_true")
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--qualified", type=Path, help="Reviewed allocation.json for real training")
    p.add_argument("--allocation-policy", choices=("observation", "group"),
                   default="observation")
    p.add_argument("--diagnostics", action="store_true")
    args = p.parse_args()
    if args.diagnostics and not args.train:
        p.error("--diagnostics requires --train")
    if args.train and not args.synthetic and not args.qualified:
        p.error("Real training requires --qualified PATH_TO_ALLOCATION_JSON")
    if args.train:
        from torch_device import configure_device
        configure_device(args.device)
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
    if not all(np.isfinite(z).all() for z in (x, dev)):
        raise ValueError("Invalid input")
    args.output.mkdir(parents=True, exist_ok=False)
    jobs, reports = [], {}
    for seed in (42, 211):
        strata = np.random.default_rng([seed, 90]).permutation(np.repeat(np.arange(3), 10))
        for skew in (False, True):
            clients, report = allocate(y, groups, seed, skew, args.allocation_policy)
            counts = np.asarray(report["counts"])
            report["stratum_counts"] = [counts[strata == i].sum(0).tolist() for i in range(3)]
            key = f"{seed}-{'skew' if skew else 'iid'}"
            reports[key] = dict(report, strata=strata.tolist())
            for rolling in (False, True):
                name = key + ("-FedRolex" if rolling else "-FedAvg")
                jobs.append((clients, strata, seed, rolling, args.output/(name+".jsonl")))
    summary = dict(allocation_policy=args.allocation_policy, source="synthetic" if args.synthetic else PIN, allocations=reports)
    (args.output/"allocation.json").write_text(json.dumps(summary, indent=2))
    for key, report in reports.items():
        print(key, report["mean_tv"])
    for seed in (42, 211):
        low, high = (reports[f"{seed}-{k}"]["mean_tv"] for k in ("iid", "skew"))
        if low > .05 or high-low < .1:
            raise ValueError("Allocation failed realised heterogeneity checks")
    if args.train and not args.synthetic:
        if args.qualified.resolve() == (args.output/"allocation.json").resolve():
            raise ValueError("Provide a previous qualification report")
        if json.loads(args.qualified.read_text()) != summary:
            raise ValueError("Allocation differs from qualification")
    if args.train:
        if args.diagnostics:
            (args.output/"diagnostics").mkdir()
        for clients, strata, seed, rolling, path in jobs:
            run(x, y, dev, labels, clients, strata, seed, rolling, 2 if args.synthetic else 32, path, args.diagnostics,
                device=args.device)


if __name__ == "__main__":
    main()
