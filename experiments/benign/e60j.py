"""E6.0-J. Read-only inputs, short homogeneous IDS equivalence probes."""
from contextlib import ExitStack
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import csv
import hashlib
import io
import json
import platform
import subprocess
import sys
import numpy as np
from fedagghub.averaging import FedAvg, ClusterFedAvg
from fedagghub.backends.numpy import NumPyBackend
from fedagghub.core import (Assignment, ArchitectureRelation as Relation, Contribution,
                            ModelSpec, ModelState, RoundPlan, run_round)
from fedagghub.dcfl import S4, verify_report
from fedagghub.heterofl import HeteroFL, Layer
from fedagghub.fedrolex import FedRolex

CLEAN = 'E60HI-20261218-160613-747.zip'
PIN = 'c369178e9f8770c0b74a037b38a30c6e415b838ca46042be190844e4cb51536e'
HUB = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
METHODS = ('HeteroFL', 'FedRolex', 'ClusterFedAvg', 'DCFL-S4')
CAPS = ('Small', 'Medium', 'Large')
N = 30
B = NumPyBackend()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def difference(a, b):
    check(a.keys() == b.keys() and a, 'State keys')
    errors = []
    for key, x in a.items():
        y = b[key]
        check(x.shape == y.shape and x.dtype == y.dtype, 'Shape or dtype')
        check(np.isfinite(x).all() and np.isfinite(y).all(), 'Nonfinite state')
        errors.append(float(np.max(np.abs(x.astype(float) - y))))
    return max(errors)


def context(state, backend, r, mapped=False):
    spec = ModelSpec('P', 'mlp', r-1, tuple(backend.describe(state)))
    t = r-1 if mapped else r
    relation = Relation.STRUCTURALLY_RELATED if mapped else Relation.IDENTICAL
    plan = RoundPlan(str(t), t, relation, tuple(Assignment(f'{i:02}', spec) for i in range(N)))
    return plan, ModelState(spec, state)


def uploads(plan, states, counts):
    check(len(states) == len(counts) == N and min(counts) > 0, 'Client population')
    return [Contribution(plan.plan_id, plan.round_id, a, int(n), s)
            for a, n, s in zip(plan.assignments, counts, states, strict=True)]


def average(state, states, counts, r):
    plan, parent = context(state, B, r)
    result = run_round(plan, {'P':parent}, uploads(plan, states, counts),
                       backend=B, strategy=FedAvg(B))
    return result.models[0].state


def dispatch(state, method, r):
    check(method in METHODS[:2], 'Unknown mapped method')
    plan, parent = context(state, B, r, True)
    keys = sorted([k.split('.')[0] for k in state if k.endswith('.weight')], key=int)
    layers = tuple(Layer(k+'.weight', (k+'.bias',)) for k in keys)
    rates = {a.client_id:1.0 for a in plan.assignments}
    strategy = (HeteroFL.prepare(plan, layers, rates) if method == 'HeteroFL'
                else FedRolex.prepare(plan, layers, rates, convention='paper', step=1))
    prev = tuple(range(state['0.weight'].shape[1]))
    axes = {}
    for k in keys:
        n = len(state[k+'.bias'])
        shift = r-1 if method == 'FedRolex' and k != keys[-1] else 0
        units = tuple((i+shift) % n for i in range(n))
        axes[k+'.weight'], axes[k+'.bias'] = (units, prev), (units,)
        prev = units
    check(len(strategy.mapped.clients) == N, 'Missing client map')
    for client in strategy.mapped.clients:
        check({f.name:f.axes for f in client.fields} == axes, 'Unexpected coordinate map')
    base = strategy.extract(parent, '00', backend=B)

    def canonical(local):
        return {k:v[np.ix_(*(np.argsort(a) for a in axes[k]))] for k,v in local.items()}

    check(difference(canonical(base), state) == 0, 'Dispatch round trip')

    def combine(states, counts):
        result = strategy.aggregate(parent, uploads(plan, states, counts), backend=B)
        check(all(np.all(result.contributor_counts[k] == N) and
                  np.all(result.sample_totals[k] == sum(counts)) for k in state), 'Coverage')
        out = result.result.models[0].state
        aligned = list(map(canonical, states))
        uniform = average(state, aligned, [1]*N, r)
        weighted = average(state, aligned, counts, r)
        check(difference(out, uniform) <= 1e-7, 'Mapped uniform reduction mismatch')
        return out, difference(out, weighted)
    return base, combine


def single(state, states, counts, r, backend, method, names, seed):
    plan, parent = context(state, backend, r)
    items = uploads(plan, states, counts)
    models = {'P':parent}
    if method == 'ClusterFedAvg':
        result = run_round(plan, models, items, backend=backend, strategy=ClusterFedAvg(backend))
    else:
        check(method == 'DCFL-S4', 'Unknown single-source method')
        strategy = S4(backend, order=('P',), class_orders={'P':names}, seed=seed)
        result, report = strategy.run(plan, models, items)
        verify_report(report, order=('P',), samples={'P':sum(counts)})
        d, = report.decisions
        check(report.teacher == 'P' and d.action == 'teacher' and d.steps == 0, 'Unexpected KD')
    return result.models[0].state


def case(model, initial, ids, data, seed, servers, label):
    import torch
    import ids_matrix as m
    from homo_clean import scores
    from torch_device import arrays
    width = len(initial['0.bias'])
    counts = list(map(len, ids))
    states = {k:B.clone(initial) for k in ('FedAvg', *METHODS)}
    groups = {width:list(range(N))}
    records = []

    def train(base):
        rows = m.fit(model, ids, data[1], seed, r, (groups, {width:base}, None))
        check([row[0] for row in rows] == list(range(N)), 'Client order')
        return [row[3] for row in rows]

    @torch.no_grad()
    def evaluate(state):
        logits = model.restore(state).eval()(model.dev)
        check(torch.isfinite(logits).all().item(), 'Nonfinite development logits')
        pred = logits.argmax(1).cpu().numpy()
        cm = np.bincount(model.k*data[3]+pred, minlength=model.k**2).reshape(model.k, model.k)
        return pred, scores(cm)['macro_f1']

    for r in (1, 2, 3):
        ref = states['FedAvg']
        local = train(ref)
        ref = states['FedAvg'] = average(ref, local, counts, r)
        pred, f1 = evaluate(ref)
        for method in METHODS:
            state = states[method]
            if method in METHODS[:2]:
                base, combine = dispatch(state, method, r)
                out, reduction = combine(train(base), counts)
                delivered = dispatch(out, method, r+1)[0]
            else:
                batch = train(state)
                out = arrays(single(model.restore(state), list(map(model.restore, batch)),
                                    counts, r, servers[method], method, data[5], seed))
                reduction = difference(out, average(state, batch, counts, r))
                check(reduction <= 1e-7, 'Single-source reduction mismatch')
                delivered = out
            states[method] = out
            p, score = evaluate(delivered)
            records.append(dict(**label, method=method, round=r,
                                min_samples=min(counts), max_samples=max(counts),
                                upload_gap=reduction, state_gap=difference(ref, out),
                                changed=int(np.count_nonzero(p != pred)), examples=len(p),
                                fedavg_f1=f1, method_f1=score, delta_pp=100*(score-f1)))
    return records


def report(rows):
    expected = {(d, s, c, w, m, r) for d in ('5g-nidd', 'ton-iot') for s in (42,211)
                for c in ('HOMO','HS') for w in CAPS for m in METHODS for r in (1,2,3)}
    keys = [(x['dataset'], x['seed'], x['condition'], x['capacity'], x['method'], x['round'])
            for x in rows]
    check(len(keys) == len(expected) and set(keys) == expected, 'Incomplete audit')
    for method in METHODS:
        group = [x for x in rows if x['method'] == method]
        metrics = {k:max(x[k] for x in group) for k in ('upload_gap','state_gap','changed')}
        metrics['max_abs_pp'] = max(abs(x['delta_pp']) for x in group)
        check(all(np.isfinite(list(metrics.values()))), 'Nonfinite results')
        status = 'DIFFERENCE' if any(metrics.values()) else 'MATCH_ON_PROBE'
        yield dict(method=method, status=status, comparisons=len(group), **metrics)


def write_csv(path, rows):
    with path.open('x', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def seal(out):
    path = out.with_suffix('.zip')
    side = out.with_suffix('.zip.sha256')
    check(not path.exists() and not side.exists(), 'Existing audit archive')
    files = {n:sha(out/n) for n in ('run.json','rounds.csv','summary.csv')}
    with ZipFile(path, 'x', ZIP_DEFLATED) as z:
        for n in files:
            z.write(out/n,n)
        z.writestr('SHA256.json',json.dumps(files,sort_keys=True))
    with ZipFile(path) as z:
        check(json.loads(z.read('SHA256.json')) == files and
              all(hashlib.sha256(z.read(n)).hexdigest() == v for n,v in files.items()), 'Seal')
    digest = sha(path)
    with side.open('x', encoding='ascii') as f:
        f.write(digest+'  '+path.name+'\n')
    print('VERIFIED',path,digest,flush=True)


def main(out):
    import torch
    import fedagghub
    import client_homo as h
    import ids_matrix as m
    import tier_matrix as tm
    from tier_server import server
    from e60hi import POLICY
    check(out.name.startswith('E60J-') and out.parent.is_dir(), 'Result path')
    out.mkdir()
    pins = {CLEAN:PIN, **{n:v for n,v in h.PINS.items() if n.endswith('.zip')}}

    def verify():
        for n, v in pins.items():
            check(sha(out.parent/n) == v, 'Missing or changed input '+n)

    check(fedagghub.__version__ == '0.1.0.dev9' and tm.HUB == HUB, 'FedAggHub')
    verify()
    rows, blocks = [], []
    with ExitStack() as stack:
        clean, *inputs = [stack.enter_context(ZipFile(out.parent/n)) for n in pins]
        check(json.loads(clean.read('policy.json')) == POLICY, 'Clean policy drift')
        refs = list(csv.DictReader(io.StringIO(clean.read('summary.csv').decode())))
        check(len(refs) == 48, 'Clean coverage')
        for d in POLICY['settings']:
            data = h.dataset(inputs, d)
            servers = {'ClusterFedAvg':server('ClusterFedAvg','cuda'),
                       'DCFL-S4':server('DCFL-S4','cuda',*tm.server_inputs(inputs,d,'DCFL-S4'))}
            for seed in POLICY['seeds']:
                for condition, mode in [('HOMO','HM'),('HS','HSM')]:
                    label = dict(dataset=d, seed=seed, condition=condition)
                    model, full, ids, widths, mark, _ = m.setup(data,d,seed,mode,{'device':'cuda'},None)
                    ref, = [x for x in refs if x['dataset']==d and int(x['seed'])==seed
                            and x['condition']==condition and x['method']=='FedAvg']
                    check(all(ref[k]==mark[k] for k in ('allocation','initial'))
                          and mark['settings']==POLICY['settings'][d], 'Unmatched clean block')
                    owner = np.load(io.BytesIO(clean.read('evidence/'+ref['experiment']+'/owner.npy')),
                                    allow_pickle=False)
                    check(all(np.array_equal(ix, np.flatnonzero(owner==i))
                              for i,ix in enumerate(ids)), 'Client identity drift')
                    bases = m.planner('HeteroFL')(full,1,widths)[1]
                    check(len(bases)==3 and difference(bases[max(bases)],full)==0, 'Initial tiers')
                    for cap, w in zip(CAPS,sorted(bases),strict=True):
                        print('BLOCK',len(blocks)+1,'/ 24',d,seed,condition,cap,flush=True)
                        key = dict(**label, capacity=cap)
                        blocks.append(dict(**key,width=w,allocation=mark['allocation'],
                            initial=hashlib.sha256(b''.join(v.tobytes() for v in bases[w].values())).hexdigest()))
                        rows.extend(case(model,bases[w],ids,data,seed,servers,key))
                    del model
            del data, servers
    verify()
    summary = list(report(rows))
    write_csv(out/'rounds.csv', rows)
    write_csv(out/'summary.csv', summary)
    meta = dict(inputs=pins, blocks=blocks, rounds=3, hub=HUB, python=platform.python_version(),
                torch=str(torch.__version__), numpy=np.__version__, gpu=torch.cuda.get_device_name(0),
                commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                policy=POLICY, development_only=True, automatic_reuse=False)
    (out/'run.json').write_text(json.dumps(meta,indent=2,allow_nan=False),encoding='utf-8')
    seal(out)
    print('AUDIT COMPLETE. See summary.csv for differences. No automatic reuse.')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
