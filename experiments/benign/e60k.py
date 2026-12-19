"""E6.0-K | Add Small and Medium clean, full-participation FedAvg references."""
from contextlib import ExitStack, nullcontext
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import csv
import hashlib
import io
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import uuid

import numpy as np
from fedagghub.averaging import FedAvg
from fedagghub.backends.numpy import NumPyBackend
from fedagghub.core import (ArchitectureRelation, Assignment, Contribution,
                            ModelSpec, ModelState, RoundPlan, run_round)
import e60g as g
from e60g import require, member
from e60hi import POLICY, coverage, validate

HI = 'E60HI-20261218-160613-747.zip'
J = 'E60J-20261219-142130-172.zip'
PINS = {HI:'c369178e9f8770c0b74a037b38a30c6e415b838ca46042be190844e4cb51536e',
        J:'ee3f9c144695c58ff9e80dac228cb639b07cfc614c768a396836a41052abe24d'}
CAPS = {'Small':4, 'Medium':2}
BACKEND = NumPyBackend()


def plan():
    for d in POLICY['settings']:
        for seed in POLICY['seeds']:
            for condition in ('HOMO','HS'):
                for cap in CAPS:
                    yield d,seed,condition,cap,f'{d}-{seed}-{condition}-FedAvg-{cap}'


def fedavg(state,r,widths):
    # The historical round_plan treats width < 32 as a rolling submodel.
    # Here every parameter belongs to the shared model, even at width 8.
    w = len(state['0.bias'])
    require(widths == [w]*30 and r >= 1,'Homogeneous width or round')
    spec = ModelSpec('P','mlp',r-1,tuple(BACKEND.describe(state)))
    parent = ModelState(spec,state)
    assignments = tuple(Assignment(str(i),spec) for i in range(30))
    rp = RoundPlan(str(r-1),r-1,ArchitectureRelation.IDENTICAL,assignments)

    def aggregate(rows,ids):
        require(len(ids)==30 and [x[0] for x in rows]==list(range(30)), 'Client order')
        updates = [Contribution(str(r-1),r-1,assignments[i],len(ids[i]),local)
                   for i,_,_,local,_ in rows]
        result = run_round(rp,{'P':parent},updates,backend=BACKEND,strategy=FedAvg(BACKEND))
        require(result.total_samples==sum(map(len,ids)) and len(result.models)==1,
                'FedAvg denominator')
        return result.models[0].state
    return {w:list(range(30))},{w:state},aggregate


def hidden(d,cap):
    return tuple(v//CAPS[cap] for v in POLICY['hidden'][d])


def initial_hash(state):
    return hashlib.sha256(b''.join(v.tobytes() for v in state.values())).hexdigest()


def check_initial(state,block,d,cap):
    h = hidden(d,cap)
    require(tuple(len(state[f'{i*2}.bias']) for i in range(len(h)))==h
            and block['width']==h[0] and block['initial']==initial_hash(state),
            'E60J capacity initialisation mismatch')


def verify_owner(owner,ids,allocation):
    require(len(ids)==30 and owner.shape==(sum(map(len,ids)),)
            and hashlib.sha256(owner.astype('<i4').tobytes()).hexdigest()==allocation
            and all(np.array_equal(ix,np.flatnonzero(owner==i)) for i,ix in enumerate(ids)),
            'Client allocation drift')


def refs(clean,audit):
    require(json.loads(clean.read('policy.json'))==POLICY,'Frozen policy changed')
    original = list(csv.DictReader(io.StringIO(clean.read('summary.csv').decode())))
    for row in original:
        row['seed']=int(row['seed'])
    validate(original)
    base = {(v['dataset'],v['seed'],v['condition']):v for v in original if v['method']=='FedAvg'}
    run = json.loads(audit.read('run.json'))
    require(run['inputs'][HI]==PINS[HI] and run['policy']==POLICY and run['development_only'],
            'Audit provenance')
    blocks = {(v['dataset'],v['seed'],v['condition'],v['capacity']):v for v in run['blocks']}
    require(len(base)==8 and len(blocks)==len(run['blocks'])==24 and
            all(x[:4] in blocks for x in plan()), 'Missing reference')
    return original,base,blocks


def checkpoint_gate(folder,state,context):
    paths=sorted(folder.glob('round-*.npz'))
    require(len(paths)<=257 and [p.name for p in paths]==[member(r) for r in range(len(paths))],
            'Checkpoint gap')
    for r,p in enumerate(paths):
        with np.load(p,allow_pickle=False) as z:
            row=json.loads(str(z['record']))
            require(row['context']==context and row['round']==r and len(row['clients'])==(30 if r else 0),
                    'Checkpoint identity')
            for k,v in state.items():
                a=z[k]
                require(a.shape==v.shape and a.dtype==v.dtype and np.isfinite(a).all()
                        and (r!=0 or np.array_equal(a,v)), 'Checkpoint tensor mismatch')
            require(z['cpu'].size and z['gpu'].size,'Missing RNG state')
    return len(paths)


def verify_window(rounds,history,result):
    # Keep initial predictions for replay, but score only completed training rounds.
    window=min(rounds,32)
    require(rounds>0 and result['rounds']==rounds and result['window']==window
            and [row['round'] for row in history]==list(range(rounds+1)),
            'Development window mismatch')
    expected=np.mean([row['macro_f1'] for row in history[rounds-window+1:]])
    require(abs(result['common_macro_f1']-expected)<1e-12,'Development mean drift')


def export(out,key,mark,data,owner,history):
    import evidence as ev
    dest=out/'evidence'/key
    # Register this exact capacity only for the replay call. No change to existing presets.
    name=mark['architecture']
    require(name not in ev.m.ARCH,'Capacity name collision')
    ev.m.ARCH[name]=tuple(mark['hidden'])
    try:
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            result=ev.replay(Path(tmp),g.Disk(out/'training'),key,mark,
                             (data[1],data[2],data[3],None),owner,'cuda')
            fresh=Path(tmp)/key
            verify_window(mark['rounds'],history,result)
            if dest.exists():
                require(g.inventory(fresh)==g.inventory(dest),'Existing prediction evidence changed')
            else:
                fresh.rename(dest)
            return result
    finally:
        del ev.m.ARCH[name]


def one(out,job,data,clean,ref,block,env):
    import ids_matrix as m
    d,seed,condition,cap,key=job
    mode='HM' if condition=='HOMO' else 'HSM'
    model,full,ids,widths,source,audit=m.setup(data,d,seed,mode,env,None)
    require(source['initial']==ref['initial'] and source['allocation']==ref['allocation']==block['allocation']
            and source['settings']==POLICY['settings'][d],'Source mismatch')
    owner=np.load(io.BytesIO(clean.read('evidence/'+ref['experiment']+'/owner.npy')),allow_pickle=False)
    verify_owner(owner,ids,source['allocation'])
    # Slice only at initialisation. From here onward all clients own the full smaller model.
    h=hidden(d,cap)
    state=m.planner('HeteroFL')(full,1,widths)[1][h[0]]
    check_initial(state,block,d,cap)
    model.hidden=h
    widths=[h[0]]*30
    mark=dict(source,architecture='E60K-'+d+'-'+cap,capacity=cap,
              mode='IID' if condition=='HOMO' else 'HS',condition=condition,
              parent_initial=source['initial'],initial=initial_hash(state),hidden=list(h),
              widths=widths,method='FedAvg',reference=ref['experiment'],weighting='sample_count')
    folder=out/'training'/key
    folder.mkdir(exist_ok=True)
    g.fixed(folder/'manifest.json',json.loads(m.encode(mark)))
    audit.pop('tier_counts',None)
    g.fixed(folder/'allocation.json',json.loads(m.encode(audit)))
    q=folder/'qualification.json'
    if not q.exists():
        require(not list(folder.glob('round-*.npz')),'Missing qualification')
        with m.monitor(out,key+'-qualification',m.save):
            result=m.qualify(model,state,ids,data[1],seed,widths,fedavg)
            m.save(q,result)
    replay=json.loads(q.read_text())['replay']
    require(replay==sorted(set(replay)) and set(replay)<=set(range(30)),'Replay IDs')
    context=hashlib.sha256(m.encode([mark,replay]).encode()).hexdigest()
    n=checkpoint_gate(folder,state,context)
    print(key,'existing checkpoints',n,'sequential clients',replay,flush=True)
    with m.monitor(out,key+'-training',m.save) if n<257 else nullcontext():
        history=m.train(folder,model,state,ids,data[1],seed,widths,replay,context,256,planner=fedavg)
    coverage(folder)
    require(checkpoint_gate(folder,state,context)==257 and len(history)==257,'Incomplete trajectory')
    result=export(out,key,mark,data,owner,history)
    summary=m.summary(key,history)
    return dict(experiment=key,dataset=d,seed=seed,condition=condition,capacity=cap,method='FedAvg',
                rounds=256,window=32,mean256=float(result['common_macro_f1']),
                sd32=summary['sd32_macro_f1'],accuracy32=summary['mean32_accuracy'],
                weighted_f1=summary['mean32_weighted_f1'],loss=summary['mean32_loss'],
                local_accuracy=float(result['local_accuracy']),allocation=mark['allocation'],
                initial=mark['initial'],parameters=sum(v.size for v in state.values()),
                round_seconds=sum(v['round_s'] for v in history),
                communication_bytes=sum(v['upload_bytes']+v['download_bytes'] for v in history))


def csvfile(path,rows):
    tmp=path.with_suffix('.partial')
    with tmp.open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp,path)


def combined(original,rows):
    require(len(rows)==16 and {r['experiment'] for r in rows}=={j[-1] for j in plan()},'New coverage')
    result=[]
    for group,archive in ((original,HI),(rows,'E60K')):
        for r in group:
            cap=r.get('capacity') or ('Large' if r['method']=='FedAvg' else 'Mixed')
            result.append(dict(archive=archive,capacity=cap,**{k:r[k] for k in
                ('experiment','dataset','seed','condition','method','mean256','allocation','initial')}))
    require(len(result)==len({v['experiment'] for v in result})==64,'Primary coverage')
    for r in rows:
        large,=[v for v in original if v['dataset']==r['dataset'] and v['seed']==r['seed']
                and v['condition']==r['condition'] and v['method']=='FedAvg']
        require(large['allocation']==r['allocation'],'Unpaired allocations')
    return result


def seal(out):
    files=g.inventory(out)
    expected={f'training/{job[-1]}/{member(r)}' for job in plan() for r in range(257)}
    require({n for n in files if n.startswith('training/') and n.endswith('.npz')}==expected,
            'Expected 4112 checkpoints')
    for *_,key in plan():
        for f in ('predictions.npy','owner.npy','population.json','rounds.jsonl','local.npy'):
            require('evidence/'+key+'/'+f in files,'Missing evidence '+key)
    dest=out.with_suffix('.zip')
    side=out.with_suffix('.zip.sha256')
    require(not dest.exists() and not side.exists(),'Already sealed')
    tmp=out.with_suffix('.'+uuid.uuid4().hex+'.partial')
    with ZipFile(tmp,'x',ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for n in files:
            z.write(out/n,n)
        z.writestr('SHA256.json',json.dumps(files,sort_keys=True))
    with ZipFile(tmp) as z:
        require(json.loads(z.read('SHA256.json'))==files and len(z.namelist())==len(files)+1,'Inventory')
        for name,digest in files.items():
            require(hashlib.sha256(z.read(name)).hexdigest()==digest,name)
    digest=g.sha(tmp)
    tmp.rename(dest)
    with side.open('x',encoding='ascii') as f:
        print(digest,dest.name,file=f)
    print('PASS 16 new trajectories, 4112 checkpoints, 64 indexed primary trajectories',dest,digest)


def main(out):
    import torch
    import client_homo as h
    import ids_matrix as m
    require(out.is_dir() and re.fullmatch(r'E60K-\d{8}-\d{6}-\d{3}',out.name)
            and not out.is_symlink() and not out.with_suffix('.zip').exists()
            and not out.with_suffix('.zip.sha256').exists(),'Invalid output')
    require(m.fedagghub.__version__=='0.1.0.dev8','Expected frozen dev8')
    m.configure_device('cuda')
    env=dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
             python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
             fedagghub=m.fedagghub.__version__,device='cuda',gpu=torch.cuda.get_device_name(0),rounds=256)
    pins={**PINS,**{n:v for n,v in h.PINS.items() if n.endswith('.zip')}}
    def verify():
        for n,digest in pins.items():
            require(g.sha(out.parent/n)==digest,'Wrong input '+n)
    verify()
    g.fixed(out/'run.json',dict(**env,inputs=pins,jobs=list(map(list,plan()))))
    g.fixed(out/'policy.json',dict(frozen=POLICY,method='FedAvg',capacities=list(CAPS),
                                   aggregation='sample_count',reserved_test=False))
    for name in ('training','evidence'):
        (out/name).mkdir(exist_ok=True)
    rows=[]
    with ExitStack() as stack:
        clean,audit,*inputs=[stack.enter_context(ZipFile(out.parent/n)) for n in pins]
        original,base,blocks=refs(clean,audit)
        current=None
        for i,job in enumerate(plan(),1):
            d=job[0]
            if current!=d:
                data=h.dataset(inputs,d)
                current=d
            print('START',i,'/ 16',job[-1],flush=True)
            row=one(out,job,data,clean,base[job[:3]],blocks[job[:4]],env)
            rows.append(row)
            csvfile(out/'summary.csv',rows)
            print('VERIFIED',job[-1],row['mean256'],flush=True)
    index=combined(original,rows)
    csvfile(out/'primary64.csv',index)
    means=[]
    for d in POLICY['settings']:
        for c in ('HOMO','HS'):
            for cap in ('Small','Medium','Large'):
                pair=[r for r in index if r['dataset']==d and r['condition']==c and r['capacity']==cap]
                require(sorted(r['seed'] for r in pair)==[42,211],'Seed coverage')
                means.append(dict(dataset=d,condition=c,capacity=cap,
                                  macro_f1_32=np.mean([float(r['mean256']) for r in pair])))
    csvfile(out/'means.csv',means)
    verify()
    g.fixed(out/'verification.json',dict(inputs=pins,trajectories=16,checkpoints=4112,
            indexed=64,window=[225,256],development_only=True,previous_inputs_verified=True))
    seal(out)


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
