"""RC-04C/D. Pinned archive reads and disposable CPU fixtures only."""
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'tools/rc04'))
import qualify as ab
sys.path.insert(0,str(ab.BENIGN))
import numpy as np
import e60q as q
import e60hi

PARENT='b9c82e067fb8677eb83b27eec97376b593ce6013'
IMAGE='Images192-v1-PC02.zip'
NEEDED={q.HI,q.K,IMAGE}
require=ab.require
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def integrity():
    git=lambda *a:ab.git(ROOT,*a)
    require(git('rev-list','--parents','-1','HEAD').split()[1:]==[PARENT],'Parent revision')
    require(not git('status','--porcelain'),'Dirty checkout')
    require(set(git('diff','--name-status',PARENT,'HEAD').splitlines())==
            {'A\ttools/rc04cd/'+f for f in ['audit.py','test_audit.py','README.md']},'Unexpected change')
    pins=json.loads((ROOT/'tools/rc02/sources.json').read_bytes())['decision_records_sha256_lf']
    require(len(pins)==24,'Policy count')
    for name,h in pins.items():
        require(q.digest((ROOT/name).read_bytes().replace(b'\r\n',b'\n'))==h,name)
    print('PASS | 24 decisions and additions-only diff',flush=True)

def guard(domain,policy):
    expected={'ids':(256,{'5g-nidd','ton-iot'}),'images':(192,{'cifar10','fashion-mnist'})}
    budget,datasets=expected[domain]
    require(policy['rounds']==budget and policy['clients']==30 and policy['seeds']==[42,211],
            domain+' schedule')
    values=policy.get('settings',policy.get('datasets',[]))
    require(len(values)==2 and set(values)==datasets,domain+' datasets')
    if domain=='images':
        require(policy['policy_id']=='IMG-192' and policy['execution_authorised_by_document'] is False
                and policy['ids_record']['rounds_unchanged']==256,'Image policy')
    else:
        require(policy['clean'] is True and policy['development_window']==[225,256],'IDS policy')

def separate(*paths):
    paths=[p.resolve() for p in paths]
    for i,p in enumerate(paths):
        for other in paths[:i]:
            require(not (p.is_relative_to(other) or other.is_relative_to(p)),'Overlapping roots')

def inventory(root,pins,verbose=True):
    out={}
    for rec in pins:
        name=rec['path']
        path=(root/name).resolve()
        require(path.is_relative_to(root.resolve()) and name not in out,'Evidence path')
        if not path.exists():
            out[name]=None
        else:
            out[name]=sha(path)
            if verbose: print('Verified' if out[name]==rec['sha256'] else 'MISMATCH',name,flush=True)
    return out

def archive_gate(before,pins):
    require(all(before[r['path']] in (None,r['sha256']) for r in pins),'Checksum mismatch')
    missing=sorted(n for n,h in before.items() if h is None)
    require(not NEEDED.intersection(missing),'Required evidence missing '+str(NEEDED.intersection(missing)))
    return missing

def sequence(names,prefix,budget):
    actual=[n for n in names if n.startswith(prefix+'round-') and n.endswith('.npz')]
    require(sorted(actual)==[prefix+f'round-{r:03}.npz' for r in range(budget+1)],prefix+' sequence')

def ids(root):
    with ZipFile(root/q.HI) as hi, ZipFile(root/q.K) as k:
        rows=q.index(k)
        for i,row in enumerate(rows,1):
            require(row['archive'] in (q.HI,'E60K'),'IDS source')
            z=k if row['archive']=='E60K' else hi
            key=row['experiment']
            pre='training/'+key+'/'
            sequence(z.namelist(),pre,256)
            mark=json.loads(z.read(pre+'manifest.json'))
            replay=json.loads(z.read(pre+'qualification.json'))['replay']
            widths=json.loads(z.read('evidence/'+key+'/population.json'))['widths']
            require(len(widths)==30 and mark['seed']==int(row['seed']) and
                    mark['allocation']==row['allocation'],'IDS identity '+key)
            context=q.digest(q.encode([mark,replay]))
            for r in range(257):
                q.checkpoint(z.read(pre+f'round-{r:03}.npz'),r,widths,row['dataset'],
                             row['method'] in q.MULTI,context)
            if i%8==0:
                print('IDS histories',i,'/64',flush=True)
    return dict(histories=64,decoded=64*257)

def images(root):
    import night192 as n
    with ZipFile(root/IMAGE) as z:
        env=json.loads(z.read('run.json'))
        require(env['workstation']=='PC02' and env['method']=='FedRolex' and env['mode']=='HSM'
                and env['reserved_test_accessed'] is False,'Image identity')
        require(env['rounds']==192 and env['clients']==30 and env['seeds']==[42,211]
                and set(env['datasets'])=={'cifar10','fashion-mnist'},'Image schedule')
        count=0
        for d in env['datasets']:
            for seed in env['seeds']:
                key=f'{d}-{seed}-HSM-FedRolex-mixed'
                pre=key+'/'
                sequence(z.namelist(),pre,192)
                mark=json.loads(z.read(pre+'allocation.json'))
                ctx=q.digest(n.encode([env,key,seed,mark]).encode())
                for r in range(193):
                    arrays=n.load(io.BytesIO(z.read(pre+f'round-{r:03}.npz')))
                    row=json.loads(str(arrays['record']))
                    require(row['context']==ctx and row['round']==r and
                            len(row['clients'])==(30 if r else 0),key+' identity')
                    require(any(k.startswith('s16.') for k in arrays),key+' parent')
                    for w in ('4','8','16'):
                        pred=arrays['prediction'+w]
                        require(pred.ndim==1 and pred.dtype==np.uint8 and pred.size>0,key+' predictions')
                        require(('logits'+w in arrays)==(r%16==0),key+' cadence')
                        if r%16==0:
                            x=arrays['logits'+w]
                            require(x.dtype==np.float32 and x.shape==(pred.size,10) and
                                    np.isfinite(x).all() and np.array_equal(x.argmax(1),pred),key+' logits')
                    count+=1
                print('Image history',key,flush=True)
        require(count==772,'Image coverage')
    return dict(histories=4,decoded=count)

def replay_ids(tmp):
    import ids_matrix as m
    m.configure_device('cpu')
    args=(tmp,m.load('5g-nidd',None,True),'5g-nidd',211,'HSM','FedRolex',dict(device='cpu',rounds=2),None)
    first=m.run_one(*args)
    last=tmp/first['experiment']/'round-002.npz'
    saved=tmp/'uninterrupted.npz'
    last.rename(saved)
    second=m.run_one(*args)
    require(first['mean32_macro_f1']==second['mean32_macro_f1'],'IDS score drift')
    with np.load(saved,allow_pickle=False) as a,np.load(last,allow_pickle=False) as b:
        require(set(a.files)==set(b.files),'IDS schema')
        for key in a.files:
            if key!='record':
                require(a[key].dtype==b[key].dtype and a[key].shape==b[key].shape and
                        a[key].tobytes()==b[key].tobytes(),'IDS drift '+key)
    print('PASS IDS synthetic round 2 state and RNG',flush=True)

def worker(version,work,out,root):
    deps=work/version
    sys.path.insert(0,str(deps))
    import torch, fedagghub, threadpoolctl
    for mod,v in [(fedagghub,'0.1.0.dev'+version),(threadpoolctl,'3.6.0')]:
        require(mod.__version__==v and Path(mod.__file__).resolve().is_relative_to(deps),'Dependency leak')
    require(os.environ.get('CUDA_VISIBLE_DEVICES')=='-1' and not torch.cuda.is_available(),'CPU only')
    if version=='8':
        result=images(root)
        replay_ids(work/'ids')
        result['ids_synthetic']='FedRolex round 2 state and RNG'
    else:
        import smoke_kd192
        smoke_kd192.main()
        result={'image_synthetic':['FedDF','DCFL-S4']}
    require(not torch.cuda.is_initialized(),'CUDA initialised')
    result.update(torch=str(torch.__version__),fedagghub=fedagghub.__version__)
    with (out/('dev'+version+'.json')).open('x') as f:
        json.dump(result,f)

def runtime(out,root):
    with tempfile.TemporaryDirectory(prefix='rc04cd-') as folder:
        work=Path(folder).resolve()
        hub=work/'hub'
        separate(work,root,out,ROOT)
        for d in ['ids','images']:
            (work/d).mkdir()
        separate(work/'ids',work/'images',work/'8',work/'9')
        env=os.environ.copy()
        for key in ('PYTHONPATH','PYTHONHOME','E511_REFERENCE','PIP_TARGET','PIP_USER'):
            env.pop(key,None)
        env.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
                   OPENBLAS_NUM_THREADS='1',PYTHONNOUSERSITE='1',E58_HUB=str(hub))
        def call(*args):
            subprocess.run(list(map(str,args)),check=True,cwd=work,env=env)
        call('git','clone','--no-checkout','https://github.com/AimDj16/AI-Security-DataHub.git',hub)
        call('git','-C',hub,'checkout','--detach',ab.HUB)
        require(ab.git(hub,'rev-parse','HEAD')==ab.HUB,'DataHub pin')
        for v,pin in ab.FED.items():
            temp=str(work/('images' if v=='9' else 'ids'))
            env.update(TEMP=temp,TMP=temp,TMPDIR=temp)
            call(sys.executable,'-I','-B','-m','pip','--isolated','install','--no-deps','--target',work/v,
                 'git+https://github.com/AimDj16/FedAggHub.git@'+pin,'threadpoolctl==3.6.0')
            call(sys.executable,'-I','-B',__file__,'worker',v,work,out,root)
        require(not ab.git(hub,'status','--porcelain'),'DataHub checkout changed')

def main(out):
    require(platform.node().upper()=='STU-CZC623738D','PC02 only')
    root=(Path.home()/'MHFL-results').resolve(strict=True)
    require(out.parent==(Path.home()/'MHFL-audits').resolve(),'Audit destination')
    separate(out,root,ROOT)
    integrity()
    out.mkdir(exist_ok=False)
    pins=json.loads((ROOT/'tools/rc02/evidence_pins.json').read_bytes())['records']
    require(len(pins)==31,'Pin count')
    report=dict(status='HOLD',release_authorised=False,commit=ab.git(ROOT,'rev-parse','HEAD'),
                host=platform.node(),python=platform.python_version(),numpy=np.__version__,
                source_pins=ab.FED,datahub=ab.HUB)
    before=inventory(root,pins)
    report['before']=before
    try:
        report['missing']=archive_gate(before,pins)
        guard('ids',e60hi.POLICY)
        guard('images',json.loads((ROOT/'docs/methodology/IMAGE192_POLICY.json').read_bytes()))
        report['ids']=ids(root)
        runtime(out,root)
        for v in ab.FED:
            report['dev'+v]=json.loads((out/('dev'+v+'.json')).read_bytes())
    except BaseException as exc:
        report['error']=repr(exc)
        raise
    finally:
        try:
            report['after']=inventory(root,pins)
            require(report['after']==before,'Inventory drift')
            integrity()
            if 'error' not in report:
                report['status']='PASS_PC02'
        finally:
            path=out/'qualification.json'
            with path.open('x') as f:
                json.dump(report,f,indent=2)
            with (out/'qualification.sha256').open('x') as f:
                f.write(sha(path)+'\n')
            print(report['status'],path,flush=True)
    print('Missing locally:',report['missing'],flush=True)
    print('PASS PC02 | 16448 IDS and 772 image checkpoints | synthetic CPU replay | no release')

if __name__=='__main__':
    if len(sys.argv)==6 and sys.argv[1]=='worker':
        worker(sys.argv[2],*map(Path,sys.argv[3:]))
    else:
        require(len(sys.argv)==2,'Expected new audit directory')
        main(Path(sys.argv[1]).resolve())
