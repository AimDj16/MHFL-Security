"""E6.0-H continuation and E6.0-I clean IDS reference verification."""
import csv
import hashlib
import io
import json
import os
import platform
import subprocess
import sys
import tempfile
import uuid
from contextlib import ExitStack
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import e60g as g
from e60g import require, member

G = 'E60G-20261218-142631-667.zip'
G_SHA = 'fd9eaa54474cfb2457f60d8d45d87ba442e76c16587a9e7fce6eec641486a1aa'
POLICY = dict(rounds=256, seeds=[42,211], clients=30, participation=1.0,
              tier_counts=[10,10,10], alpha_skew=0.1, client_kd_validation_percent=[90,5,5],
              settings={'5g-nidd':['SGD',0.05,1,128], 'ton-iot':['SGD',0.05,5,128]},
              hidden={'5g-nidd':[32], 'ton-iot':[128,64]},
              conditions=['HOMO','HS','HM','HSM'], defence=False, clean=True,
              shared='FedAvg', heterogeneous=['HeteroFL','FedRolex','ClusterFedAvg','FedDF','DCFL-S4'],
              development_window=[225,256], fedrolex_cycle={'5g-nidd':32,'ton-iot':128},
              metric='common_macro_f1', reserved_test=False)
REUSE = set(g.plan())


def plan():
    for d,policy in [('5g-nidd','base'),('ton-iot','epochs5')]:
        for seed in POLICY['seeds']:
            tag = f'{d}-{seed}'
            for mode in ('IID','HS'):
                yield d,seed,int(mode=='HS'),mode,f'{tag}-{mode}-{policy}'
            for mode in ('HM','HSM'):
                for method in POLICY['heterogeneous']:
                    yield d,seed,1 if method in ('HeteroFL','FedRolex') else 2,mode,f'{tag}-{mode}-{method}'


def method(job):
    return 'FedAvg' if job[3] in ('IID','HS') else job[-1].split(job[3]+'-')[1]


def reference(old,sources):
    rows=list(csv.DictReader(io.StringIO(old.read('summary.csv').decode())))
    by_key={r['experiment']:r for r in rows}
    require(len(rows)==48 and set(by_key)=={j[-1] for j in plan()},'Reference coverage')
    for job in plan():
        d,seed,i,mode,key=job
        r=by_key[key]
        require((r['archive'],r['dataset'],int(r['seed']),r['condition'],r['method'],r['rounds'],r['window'])==
                (sources[i],d,seed,'HOMO' if mode=='IID' else mode,method(job),'192','32'),key+' reference')
    return by_key


def train(work,data,inputs,src,job,end):
    from client_matrix import m,opt
    d,seed,i,mode,key=job
    folder=work/key
    env=json.loads(src.read('run.json'))
    mark=json.loads(src.read(key+'/manifest.json'))
    for k,v in dict(python=platform.python_version(),numpy=np.__version__,torch=str(m.torch.__version__),
                    host=platform.node(),rounds=192,fedagghub=m.fedagghub.__version__,
                    gpu=m.torch.cuda.get_device_name(0)).items():
        require(env[k]==v,key+' environment '+k)
    require(mark['settings']==POLICY['settings'][d] and mark['mode']==mode,key+' policy')
    if i==2:
        import tier_matrix as tier
        rule=method(job)
        tier.one(work,data,d,seed,mode,rule,env,tier.server_inputs(inputs,d,rule),
                 mark['allocation'],mark['initial'],stop_round=end)
        return
    model,state,ids,widths,fresh,audit=m.setup(data,d,seed,mode,env,None)
    for field in ('allocation','initial','settings','manifest','classes','architecture','policy','seed'):
        require(mark[field]==fresh[field],key+' mismatch '+field)
    kwargs={}
    if mode=='HS':
        widths=[model.hidden[0]]*30
        audit.pop('tier_counts',None)
    else:
        require(mark['widths']==widths and mark['method']=='HeteroFL' and mark['step']==0,key+' map')
        kwargs['planner']=m.planner('HeteroFL')
    replay=opt.read(folder/'qualification.json')['replay']
    context=hashlib.sha256(m.encode([mark,replay]).encode()).hexdigest()
    m.save(folder/'allocation.json',audit)
    args=(folder,model,state,ids,data[1],seed,widths,replay,context,end)
    if (folder/member(end)).exists():
        m.train(*args,**kwargs)
    else:
        with m.monitor(work,key+'-training',m.save):
            m.train(*args,**kwargs)


class Previous:
    def __init__(self,z):
        self.z=z

    def read(self,name):
        return self.z.read('training/'+name)


def coverage(folder):
    require({p.name for p in folder.glob('round-*.npz')}=={member(i) for i in range(257)},
            str(folder)+' checkpoint coverage')


def check_predictions(pred,old,extended=None):
    require(len(pred)==257 and len(old)==193 and np.array_equal(pred[:193],old),'E60E prediction drift')
    if extended is not None:
        require(len(extended)==385 and np.array_equal(pred,extended[:257]),'E60G prediction drift')


def summarise(job,records,ref):
    d,seed,i,mode,key=job
    require([r['round'] for r in records]==list(range(257)),key+' rounds')
    x=np.asarray([r['common_macro_f1'] for r in records])
    require(np.isfinite(x).all() and abs(x[161:193].mean()-float(ref['common_macro_f1']))<1e-12,
            key+' reference mean')
    tail=x[225:257]
    row=dict(experiment=key,dataset=d,seed=seed,condition=ref['condition'],method=method(job),
             origin='E60G' if job in REUSE else 'E60H',rounds=256,window=32,
             mean192=x[161:193].mean(),mean256=tail.mean(),sd32=tail.std(),
             gain_pp=100*(tail.mean()-x[161:193].mean()),cycle=None,cycle_mean=None)
    if method(job)=='FedRolex':
        p=POLICY['fedrolex_cycle'][d]
        require(all(records[t]['axes']==records[t-p]['axes'] for t in range(p,257)),key+' cycle')
        row.update(cycle=p,cycle_mean=x[-p:].mean())
    for label in ('shared','small','medium','large','parent'):
        row[label]=np.mean([r['metrics'][label]['macro_f1'] for r in records[-32:]]) if label in records[-1]['metrics'] else None
    return row


def export(out,job,data,inputs,old,extended,ref):
    import evidence as ev
    d,seed,i,mode,key=job
    work=out/'training'
    folder=work/key
    coverage(folder)
    mark=json.loads((folder/'manifest.json').read_text())
    require(mark['settings']==POLICY['settings'][d] and list(ev.m.ARCH[mark['architecture']])==POLICY['hidden'][d]
            and mark['mode']==mode and mark.get('method','FedAvg')==method(job),key+' policy drift')
    mark['rounds']=256
    owner=ev.readarray(inputs[1],f"{d}/{seed}-{'skew' if mode in ('HS','HSM') else 'IID'}")
    dest=out/'evidence'/key
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root=Path(tmp)
        result=ev.replay(root,g.Disk(work),key,mark,(data[1],data[2],data[3],None),owner,'cuda')
        folder=root/key
        def load(z,prefix):
            return np.load(io.BytesIO(z.read(prefix+'/'+key+'/predictions.npy')),allow_pickle=False)
        check_predictions(np.load(folder/'predictions.npy',allow_pickle=False),
                          load(old,Path(ref['archive']).stem),load(extended,'evidence') if job in REUSE else None)
        with (folder/'rounds.jsonl').open() as f:
            row=summarise(job,list(map(json.loads,f)),ref)
        require(abs(row['mean256']-result['common_macro_f1'])<1e-12,key+' mean')
        row.update(local_accuracy=result['local_accuracy'],model_order=result['model_order'],
                   allocation=mark['allocation'],initial=mark['initial'])
        if dest.exists():
            require(g.inventory(folder)==g.inventory(dest),key+' existing export drift')
        else:
            folder.rename(dest)
    return row


def validate(rows):
    require(len(rows)==48 and {r['experiment'] for r in rows}=={j[-1] for j in plan()},'Coverage')
    for d in POLICY['settings']:
        for seed in POLICY['seeds']:
            group=[r for r in rows if r['dataset']==d and r['seed']==seed]
            require(len(group)==12 and len({r['initial'] for r in group})==1,'Initialisation mismatch')
            for modes in [('HOMO','HM'),('HS','HSM')]:
                matched=[r for r in group if r['condition'] in modes]
                require(len(matched)==6 and len({r['allocation'] for r in matched})==1,'Allocation mismatch')


def seal(out):
    files=g.inventory(out)
    require(sum(n.startswith('training/') and '/round-' in n and n.endswith('.npz') for n in files)==12336,
            'Final checkpoint inventory')
    dest=out.with_suffix('.zip')
    side=out.with_suffix('.zip.sha256')
    tmp=out.with_suffix('.'+uuid.uuid4().hex+'.partial')
    require(not dest.exists() and not side.exists(),'Existing archive')
    with ZipFile(tmp,'x',ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for name in files:
            z.write(out/name,name)
        z.writestr('SHA256.json',json.dumps(files,sort_keys=True))
    with ZipFile(tmp) as z:
        require(json.loads(z.read('SHA256.json'))==files and len(z.namelist())==len(files)+1,'Inventory')
        for name,digest in files.items():
            require(hashlib.sha256(z.read(name)).hexdigest()==digest,name)
    digest=g.sha(tmp)
    tmp.rename(dest)
    with side.open('x') as f:
        print(digest,dest.name,file=f)
    print('PASS 48 clean trajectories, 12336 checkpoints, 256 rounds',dest,digest)


def main(out,phase,version):
    import client_matrix as a
    require(out.name.startswith('E60HI-') and out.is_dir() and not out.is_symlink(),'Output path')
    require(phase+version in ('gate8','gate9','extend8','extend9','export9'),'Unknown stage')
    require(not out.with_suffix('.zip').exists(),'Already sealed')
    root=out.parent
    a.opt.configure_device('cuda')
    require(a.m.fedagghub.__version__=='0.1.0.dev'+version,'FedAggHub mismatch')
    with ExitStack() as stack:
        openzip=lambda name:stack.enter_context(ZipFile(root/name))
        require(g.sha(root/g.E)==g.PIN and g.sha(root/G)==G_SHA,'E or G archive changed')
        old,extended=openzip(g.E),openzip(G)
        index=json.loads(old.read('index.json'))
        sources=sorted(index['sources'])
        refs=reference(old,sources)
        pins={**index['inputs'],**{n:index['sources'][n]['sha256'] for n in sources}}
        def verify():
            for name,digest in pins.items():
                require(g.sha(root/name)==digest,'Changed '+name)
        verify()
        commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        g.fixed(out/'policy.json',POLICY)
        g.fixed(out/'run.json',dict(commit=commit,inputs=pins,evidence=g.PIN,extended=G_SHA,
                                    rounds=256,jobs=list(map(list,plan())),reuse=sorted(j[-1] for j in REUSE)))
        inputs=[openzip(n) for n in a.h.PINS if n.endswith('.zip')]
        archives=[openzip(n) for n in sources]
        work=out/'training'
        for folder in (work,out/'gates',out/'evidence'):
            folder.mkdir(exist_ok=True)
        def receipt(job):
            return dict(experiment=job[-1],source=pins[sources[job[2]]],commit=commit,rounds=[190,191,192])
        if phase!='gate':
            for j in plan():
                if j not in REUSE:
                    require(json.loads((out/'gates'/(j[-1]+'.json')).read_text())==receipt(j),'Incomplete replay')
        current=None
        rows=[]
        for job in plan():
            d,seed,i,mode,key=job
            if phase!='export' and (job in REUSE or (i==2)!=(version=='9')):
                continue
            if d!=current:
                data=a.h.dataset(inputs,d)
                current=d
                if phase=='export':
                    prefix=out/'evidence'/(d+'.npz')
                    payload=old.read(d+'.npz')
                    if prefix.exists():
                        require(prefix.read_bytes()==payload,'Development rows changed')
                    else:
                        prefix.write_bytes(payload)
            src=archives[i]
            print(phase,key,flush=True)
            if phase=='gate':
                with tempfile.TemporaryDirectory(dir=root) as tmp:
                    g.stage(src,Path(tmp)/key,189)
                    train(Path(tmp),data,inputs,src,job,192)
                    for r in (190,191,192):
                        g.compare(src.read(key+'/'+member(r)),Path(tmp)/key/member(r),r)
                g.fixed(out/'gates'/(key+'.json'),receipt(job))
                print('REPLAY PASS',key,flush=True)
            elif phase=='extend':
                g.stage(src,work/key,192)
                train(work,data,inputs,src,job,256)
                coverage(work/key)
            else:
                if job in REUSE:
                    g.stage(Previous(extended),work/key,256)
                coverage(work/key)
                g.stage(src,work/key,192)
                rows.append(export(out,job,data,inputs,old,extended,refs[key]))
                a.opt.write(out/'summary.csv',rows)
        if phase=='export':
            validate(rows)
            verify()
            require(g.sha(root/g.E)==g.PIN and g.sha(root/G)==G_SHA,'Source changed')
            means=[]
            for d in POLICY['settings']:
                for m in ['FedAvg']+POLICY['heterogeneous']:
                    for mode in POLICY['conditions']:
                        pair=[r for r in rows if (r['dataset'],r['method'],r['condition'])==(d,m,mode)]
                        if pair:
                            require(sorted(r['seed'] for r in pair)==[42,211],'Seed pair')
                            means.append(dict(dataset=d,method=m,condition=mode,**{
                                k:np.mean([r[k] for r in pair]) for k in ('mean192','mean256','gain_pp')}))
            require(len(means)==24,'Condition coverage')
            a.opt.write(out/'means.csv',means)
            g.fixed(out/'verification.json',dict(policy_sha256=g.sha(out/'policy.json'),commit=commit,
                    reused=14,extended=34,replay_rounds=[190,191,192],trajectories=48,
                    checkpoints=12336,reference_window=[225,256],development_only=True))
            seal(out)


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve(),*sys.argv[2:])
