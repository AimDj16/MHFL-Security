"""Clean full-width qualification. No existing trajectory is rewritten."""
import argparse
from contextlib import nullcontext
import hashlib
import io
import json
from pathlib import Path
import platform
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import torch
import ids_matrix as m
from ids_matrix import check, read, save, write, encode, digest, BACKEND
from clean_matrix import round_plan
from freeze_ids import INPUTS

SOURCE, PIN = INPUTS[0]
METHODS = m.METHODS
LIMIT = 1e-5


def sha(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def axes_for(state, offset):
    """Canonical indices in local order, including both axes of A4."""
    axes = {}
    previous = tuple(range(state['0.weight'].shape[1]))
    blocks = sorted(int(k.split('.')[0]) for k in state if k.endswith('.weight'))
    for j in blocks:
        n = len(state[f'{j}.bias'])
        out = tuple(range(n)) if j == blocks[-1] else tuple((i+offset) % n for i in range(n))
        axes[f'{j}.weight'] = (out, previous)
        axes[f'{j}.bias'] = (out,)
        previous = out
    return axes


def planner(method, folder=None):
    """Separate full-width path. The original three-tier assertion stays intact."""
    check(method in METHODS, 'Unknown sharing rule')

    def prepare(state, r, widths):
        full = len(state['0.bias'])
        check(widths == [full]*30, 'Expected full-width controls')
        spec = m.ModelSpec('P', 'mlp', r-1, tuple(BACKEND.describe(state)))
        parent = m.ModelState(spec, state)
        plan = m.RoundPlan(str(r-1), r-1, m.ArchitectureRelation.STRUCTURALLY_RELATED,
                           tuple(m.Assignment(str(i), spec) for i in range(30)))
        axes = axes_for(state, r-1 if method == 'FedRolex' else 0)
        layers = tuple(m.Layer(k, (k.replace('weight','bias'),)) for k in axes if k.endswith('weight'))
        rates = {str(i):1.0 for i in range(30)}
        op = (m.FedRolex.prepare(plan, layers, rates, convention='paper', step=1)
              if method == 'FedRolex' else m.HeteroFL.prepare(plan, layers, rates))
        check(len(op.mapped.clients)==30, 'Missing client maps')
        for client in op.mapped.clients:
            check({v.name:v.axes for v in client.fields} == axes, 'Invalid full-width map')
        base = op.extract(parent, '0', backend=BACKEND)
        inverse = {k:np.ix_(*(np.argsort(axis) for axis in a)) for k,a in axes.items()}
        for k in state:
            check(np.array_equal(base[k][inverse[k]],state[k]), 'Extraction mismatch')

        def aggregate(rows, ids):
            check([x[0] for x in rows]==list(range(30)), 'Client order')
            uploads = [m.Contribution(str(r-1),r-1,plan.assignments[i],len(ids[i]),v)
                       for i,_,_,v,_ in rows]
            if folder is not None:
                hashes = []
                for _,_,_,local,_ in rows:
                    h = hashlib.sha256()
                    for k in sorted(state):
                        delta = (local[k]-base[k])[inverse[k]]
                        check(np.isfinite(delta).all(), 'Nonfinite update')
                        h.update(delta.astype('<f4',copy=False).tobytes())
                    hashes.append(h.hexdigest())
                save(folder/f'deltas-{r:03}.json',dict(round=r,axes=sha(axes),clients=hashes))
            result = op.aggregate(parent,uploads,backend=BACKEND).result
            check(result.total_samples==sum(map(len,ids)), 'Sample count')
            return result.models[0].state
        return {full:list(range(30))},{full:base},aggregate
    return prepare


def synthetic():
    """Independent oracle with distinct contributions, including a negative control."""
    for dims in ((3,32,9),(3,128,64,10)):
        state = {}
        for i,(a,b) in enumerate(zip(dims,dims[1:])):
            state[f'{2*i}.weight'] = np.arange(a*b,dtype='f4').reshape(b,a)/(a*b)
            state[f'{2*i}.bias'] = np.arange(b,dtype='f4')/b
        for r in (1,2,dims[1],dims[1]+1,192):
            for rule in ('FedAvg',*METHODS):
                prepare = round_plan if rule=='FedAvg' else planner(rule)
                _,bases,agg = prepare(state,r,[dims[1]]*30)
                base = bases[dims[1]]
                rows = [(i,None,None,{k:v+i/32 for k,v in base.items()},0) for i in range(30)]
                for last in (1,2):
                    sizes = [1]*29+[last]
                    got = agg(rows,[range(n) for n in sizes])
                    expected = np.average(np.arange(30)/32,weights=sizes if rule=='FedAvg' else None)
                    for k in state:
                        np.testing.assert_allclose(got[k],state[k]+expected,rtol=0,atol=1e-6)
                    if rule=='FedAvg' and last==2:
                        check(abs(float(got['0.bias'][0])-14.5/32)>.001,'Weighting negative control')
    print('Synthetic full-width aggregation and unequal-size controls PASS',flush=True)


def timed(out, name, model):
    return m.monitor(out,name,save) if model.device.type=='cuda' else nullcontext()


def train_pair(out, key, model, state, ids, y, mark, rounds):
    widths = [model.hidden[0]]*30
    context = sha([mark,widths,rounds])
    qp = out/(key+'-policy.json')
    if not qp.exists():
        check(not any((out/(key+'-'+t)).exists() for t in METHODS),'Lost policy')
        with timed(out,key+'-qualification',model):
            audits = {t:m.qualify(model,state,ids,y,mark['seed'],widths,planner(t)) for t in METHODS}
            replay = sorted(set().union(*(a['replay'] for a in audits.values())))
            for t in METHODS:
                current = state
                for r in range(1,4):
                    plan = planner(t)(current,r,widths)
                    args = (model,ids,y,mark['seed'],r,plan)
                    ref = m.fit(*args,serial=True)
                    errors,diff = m.differences(ref,m.fit(*args,exceptions=replay))
                    check(not errors,'Shared replay mismatch')
                    audits[t]['audit'][r-1]['union_max_abs'] = diff
                    current = plan[2](ref,ids)
            save(qp,dict(context=context,replay=replay,audits=audits))
    q = read(qp)
    check(q['context']==context,'Changed pair context')
    folders = []
    for t in METHODS:
        folder = out/(key+'-'+t)
        folder.mkdir(exist_ok=True)
        folders.append(folder)
        manifest = dict(mark,widths=widths,method=t,step=int(t=='FedRolex'),replay=q['replay'])
        path = folder/'manifest.json'
        if path.exists():
            check(read(path)==json.loads(encode(manifest)),'Resume manifest')
        else:
            save(path,manifest)
        print('Training',folder.name,'replay',q['replay'],flush=True)
        active = not (folder/f'round-{rounds:03}.npz').exists()
        with timed(out,folder.name+'-training',model) if active else nullcontext():
            m.train(folder,model,state,ids,y,mark['seed'],widths,q['replay'],sha(manifest),
                    rounds,planner=planner(t,folder))
    return folders


@torch.no_grad()
def snapshot(model, template, source, r):
    with np.load(source,allow_pickle=False) as z:
        row = json.loads(str(z['record']))
        state = {k:z[k] for k in template}
    check(row['round']==r and len(row['clients'])==(30 if r else 0),'Incomplete round')
    for k,v in state.items():
        check(v.dtype==np.float32 and v.shape==template[k].shape and np.isfinite(v).all(),'Bad state')
        if r==0:
            check(v.tobytes()==template[k].tobytes(),'Initial state mismatch')
    logits = model.restore(state)(model.dev)
    check(torch.isfinite(logits).all().item(),'Invalid logits')
    pred = logits.argmax(1).cpu().numpy()
    cm = np.bincount(model.k*np.asarray(model.labels,dtype=np.int64)+pred,
                     minlength=model.k**2).reshape(model.k,model.k)
    check(np.array_equal(cm,row['confusion']),'Development predictions failed replay')
    metrics = {k:row[k] for k in ('loss','macro_f1','accuracy','weighted_f1','macro_precision',
                                  'macro_recall','mcc','confusion','per_class')}
    return state,pred,metrics


def verdict(exact,error,disagreements):
    if disagreements or error>LIMIT:
        return 'DIFFERENT'
    return 'EXACT' if exact and error==0 else 'NEAR'


def compare(model, template, folders, archive, tag, rounds):
    pairs = [(0,1),(0,2),(1,2)]
    names = ('FedAvg',*METHODS)
    rows = []
    for r in range(rounds+1):
        filename = f'round-{r:03}.npz'
        snaps = [snapshot(model,template,io.BytesIO(archive.read(tag+'/'+filename)),r)]
        snaps.extend(snapshot(model,template,p/filename,r) for p in folders)
        differing = 0
        if r:
            hashes = []
            for p,method in zip(folders,METHODS,strict=True):
                item = read(p/f'deltas-{r:03}.json')
                check(item['round']==r and len(item['clients'])==30 and
                      item['axes']==sha(axes_for(template,r-1 if method=='FedRolex' else 0)),
                      'Delta audit mismatch')
                hashes.append(item['clients'])
            differing = sum(x!=y for x,y in zip(*hashes,strict=True))
        for i,j in pairs:
            a,p,x = snaps[i]
            b,q,y = snaps[j]
            delta = max(float(np.max(np.abs(a[k].astype(float)-b[k]))) for k in a)
            same = all(a[k].tobytes()==b[k].tobytes() for k in a)
            disagree = int((p!=q).sum())
            exact = same and x==y and (i==0 or differing==0)
            rows.append(dict(reference=tag,left=names[i],right=names[j],round=r,
                             max_abs=delta,identical_state=same,identical_metrics=x==y,
                             prediction_changes=disagree,client_delta_changes=differing if i else None,
                             left_f1=x['macro_f1'],right_f1=y['macro_f1'],
                             status=verdict(exact,delta,disagree)))
    summaries = []
    for i,j in pairs:
        group = [v for v in rows if v['left']==names[i] and v['right']==names[j]]
        window = group[-min(32,rounds):]
        exact = all(v['status']=='EXACT' for v in group)
        changes = sum(v['prediction_changes'] for v in group)
        error = max(v['max_abs'] for v in group)
        summaries.append(dict(reference=tag,left=names[i],right=names[j],
            status=verdict(exact,error,changes),max_abs=error,prediction_changes=changes,
            first_difference=next((v['round'] for v in group if v['status']!='EXACT'),None),
            left_mean32=np.mean([v['left_f1'] for v in window]),
            right_mean32=np.mean([v['right_f1'] for v in window]),
            delta_pp=100*np.mean([v['right_f1']-v['left_f1'] for v in window]),
            decision='REVIEW_CLEAN_ONLY' if i and exact else 'KEEP_SEPARATE'))
    return rows,summaries


def seal(out):
    target = Path(str(out)+'.zip')
    temp = Path(str(target)+'.partial')
    check(not target.exists(),'Final ZIP exists')
    files = {p.relative_to(out).as_posix():digest(p) for p in out.rglob('*')
             if p.is_file() and p.suffix in ('.csv','.json','.npz')}
    with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=1) as z:
        for key in files:
            z.write(out/key,key)
        z.writestr('SHA256.json',encode(files))
    with ZipFile(temp) as z:
        check(json.loads(z.read('SHA256.json'))==files and
              all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),'ZIP verification')
    temp.rename(target)
    print('Archive verified',target,digest(target),flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--resume',action='store_true')
    args = parser.parse_args()
    out = args.out.resolve()
    root = Path(r'D:\ResearchData\DataHub')
    check(out.parent==Path.home()/'MHFL-results' and out.name.startswith('E60A-IDS-')
          and not Path(str(out)+'.zip').exists(),'Unsafe output')
    source = out.parent/SOURCE
    check(digest(source)==PIN,'E4 checksum')
    m.configure_device('cuda')
    check(torch.cuda.device_count()==1,'Expected one visible CUDA device')
    here = Path(__file__).resolve().parent
    env = dict(device='cuda',gpu=torch.cuda.get_device_name(0),host=platform.node(),
               python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
               fedagghub=m.fedagghub.__version__,rounds=192,smoke=False)
    with ZipFile(source) as archive:
        old = json.loads(archive.read('run.json'))
        for k,v in env.items():
            check(old[k]==v,'E4 environment mismatch '+k)
        env.update(source=PIN,root=str(root),reserved_test_accessed=False,limit=LIMIT,
                   commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=here,text=True).strip(),
                   criteria=digest(here/'E60A.md'),code=digest(Path(__file__)))
        print('Matched E4',env['gpu'],flush=True)
        if args.resume:
            check(read(out/'run.json')==env,'Resume settings changed')
        else:
            out.mkdir(exist_ok=False)
            save(out/'run.json',env)
        names,results,details = [],[],[]
        for d in ('5g-nidd','ton-iot'):
            data = m.load(d,root,False)
            for seed in m.SEEDS:
                for mode in ('HM','HSM'):
                    key = f"{d}-{seed}-{'IID' if mode=='HM' else 'HS'}"
                    model,state,ids,tiers,mark,audit = m.setup(data,d,seed,mode,env,archive)
                    tag = mark['reference']
                    check(tag==key+'-'+m.POLICY[d],'Unexpected parent')
                    mark.update(mode=key.split('-')[-1],virtual_tiers=tiers)
                    print('Pair',1+len(names)//2,'of 8',key,flush=True)
                    save(out/(key+'-allocation.json'),dict(owner_hash=mark['allocation'],
                         sizes=list(map(len,ids)),counts=audit['counts'],virtual_tiers=tiers))
                    folders = train_pair(out,key,model,state,ids,data[1],mark,192)
                    names.extend(p.name for p in folders)
                    rows,scores = compare(model,state,folders,archive,tag,192)
                    details.extend(rows)
                    results.extend(scores)
                    write(out/'comparison.csv',results)
                    write(out/'round_comparison.csv',details)
                    for v in scores:
                        print(v['left'],v['right'],v['status'],v['max_abs'],v['decision'],flush=True)
                    del model
            del data
    check(len(results)==24 and len(details)==24*193 and
          len(list(out.glob('*/round-*.npz')))==3088,'Incomplete grid')
    m.analyse(out,names,'training')
    check(digest(source)==PIN,'E4 changed')
    seal(out)


if __name__=='__main__':
    main()
