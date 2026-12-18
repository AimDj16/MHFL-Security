"""E6.0-G clean IDS round qualification. No reserved test access."""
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

E = 'E60E-Full-20261218-141226-003.zip'
PIN = '8ee8672cf4bdd1c654ba2e81bd9cd0a9b2d4f327850a3f77d1bd83782d4ba4e8'
BUDGETS = (192, 256, 384)
NOISE = {'fit_s','group_fit_s','round_s','aggregation_s','evaluation_s','peak_gpu_bytes'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def plan():
    for d, policy in [('5g-nidd','base'), ('ton-iot','epochs5')]:
        for seed in (42,211):
            tag = f'{d}-{seed}'
            yield d, seed, 0, 'IID', f'{tag}-IID-{policy}'
            for mode in ('HM','HSM'):
                yield d, seed, 1, mode, f'{tag}-{mode}-FedRolex'
            if d == 'ton-iot':
                yield d, seed, 2, 'HSM', f'{tag}-HSM-DCFL-S4'


def member(r):
    return f'round-{r:03}.npz'


def stable(x):
    if isinstance(x, dict):
        return {k:stable(v) for k,v in x.items() if k not in NOISE}
    if isinstance(x, list):
        return [stable(v) for v in x]
    return x


def compare(blob, path, r):
    with np.load(io.BytesIO(blob),allow_pickle=False) as old, np.load(path,allow_pickle=False) as new:
        require(set(old.files)==set(new.files) and 'record' in old.files, f'{path} keys')
        for k in old.files:
            a,b = old[k],new[k]
            if k=='record':
                x,y = json.loads(str(a)),json.loads(str(b))
                require(x['round']==r and stable(x)==stable(y),f'{path} record drift')
            else:
                require(a.dtype==b.dtype and a.shape==b.shape and a.tobytes()==b.tobytes(),
                        f'{path} replay drift in {k}')


def write(path, obj):
    tmp = path.with_suffix('.partial')
    tmp.write_text(json.dumps(obj,sort_keys=True,indent=2),encoding='utf8')
    os.replace(tmp,path)


def fixed(path,obj):
    if path.exists():
        require(json.loads(path.read_text())==obj, f'Changed {path}')
    else:
        write(path,obj)


def stage(z, folder, last):
    folder.mkdir(exist_ok=True)
    names = ['manifest.json','qualification.json']+[member(i) for i in range(last+1)]
    for name in names:
        raw = z.read(folder.name+'/'+name)
        dest = folder/name
        if dest.exists():
            require(dest.read_bytes()==raw,f'Prefix changed {dest}')
        else:
            tmp = dest.with_suffix('.copy')
            tmp.write_bytes(raw)
            tmp.rename(dest)


def execute(work, data, inputs, src, job, end):
    from client_matrix import m,opt
    d,seed,i,mode,key = job
    folder = work/key
    env = json.loads(src.read('run.json'))
    mark = json.loads(src.read(key+'/manifest.json'))
    for name,value in dict(python=platform.python_version(),numpy=np.__version__,
                           torch=str(m.torch.__version__),host=platform.node(),rounds=192,
                           fedagghub=m.fedagghub.__version__,gpu=m.torch.cuda.get_device_name(0)).items():
        require(env[name]==value, f'{key} environment mismatch {name} expected {env[name]} got {value}')
    if i==2:
        import tier_matrix as tier
        tier.one(work,data,d,seed,mode,'DCFL-S4',env,tier.server_inputs(inputs,d,'DCFL-S4'),
                 mark['allocation'],mark['initial'],stop_round=end)
        return
    model,state,ids,widths,fresh,audit = m.setup(data,d,seed,'HM' if i==0 else mode,env,None)
    for field in ['allocation','initial','settings','manifest','classes','architecture','policy','seed']:
        require(mark[field]==fresh[field],key+' changed '+field)
    kwargs = {}
    if i==0:
        widths = [model.hidden[0]]*30
    else:
        require(mark['widths']==widths and mark['step']==1,'FedRolex map')
        kwargs['planner'] = m.planner('FedRolex')
    replay = opt.read(folder/'qualification.json')['replay']
    context = hashlib.sha256(m.encode([mark,replay]).encode()).hexdigest()
    m.save(folder/'allocation.json',audit)
    if not (folder/member(end)).exists():
        with m.monitor(work,key+'-training',m.save):
            m.train(folder,model,state,ids,data[1],seed,widths,replay,context,end,**kwargs)
    else:
        m.train(folder,model,state,ids,data[1],seed,widths,replay,context,end,**kwargs)


class Disk:
    def __init__(self,root):
        self.root = root

    def read(self,name):
        return (self.root/name).read_bytes()


def windows(job, records):
    d,seed,i,mode,key = job
    require([v['round'] for v in records]==list(range(385)),key+' round gap')
    period = (32 if d=='5g-nidd' else 128) if i==1 else None
    if period:
        require(all(records[r]['axes']==records[r-period]['axes'] for r in range(period,385)),key+' map drift')
    x = np.array([v['common_macro_f1'] for v in records])
    require(np.isfinite(x).all(),key+' invalid score')
    rows = []
    for end in BUDGETS:
        tail = x[end-31:end+1]
        row = dict(experiment=key,dataset=d,seed=seed,condition='HOMO' if not i else mode,
                   method=['FedAvg','FedRolex','DCFL-S4'][i],rounds=end,mean32=float(tail.mean()),
                   sd32=float(tail.std()),gain_vs_192_pp=float(100*(tail.mean()-x[161:193].mean())),
                   period=period,cycle_mean=None,matched_gain_pp=None)
        if period:
            row.update(cycle_mean=float(x[end-period+1:end+1].mean()),
                       matched_gain_pp=float(100*(tail.mean()-x[end-period-31:end-period+1].mean())))
        for name in ['shared','small','medium','large','parent']:
            row[name] = (float(np.mean([v['metrics'][name]['macro_f1'] for v in records[end-31:end+1]]))
                         if name in records[end]['metrics'] else None)
        rows.append(row)
    return rows


def export(out, job, data, inputs, old, source):
    import evidence as ev
    d,seed,i,mode,key = job
    root = out/'training'
    mark = json.loads((root/key/'manifest.json').read_text())
    mark['rounds'] = 384
    owner = ev.readarray(inputs[1],f"{d}/{seed}-{'skew' if mode=='HSM' else 'IID'}")
    dest = out/'evidence'/key
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        temp = Path(tmp)
        ev.replay(temp,Disk(root),key,mark,(data[1],data[2],data[3],None),owner,'cuda')
        result = temp/key
        pred = np.load(result/'predictions.npy',mmap_mode='r',allow_pickle=False)
        ref = np.load(io.BytesIO(old.read(Path(source).stem+'/'+key+'/predictions.npy')),allow_pickle=False)
        require(np.array_equal(pred[:193],ref),key+' original predictions changed')
        del pred,ref
        rows = windows(job,list(map(json.loads,(result/'rounds.jsonl').read_text().splitlines())))
        write(result/'windows.json',rows)
        if dest.exists():
            require(inventory(result)==inventory(dest),key+' existing evidence drift')
        else:
            result.rename(dest)
    return rows


def inventory(folder):
    return {p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*')
            if p.is_file() and p.suffix not in ('.partial','.part','.copy')}


def pack(out):
    files = inventory(out)
    dest = out.with_suffix('.zip')
    tmp = out.with_suffix('.'+uuid.uuid4().hex+'.partial')
    with ZipFile(tmp,'x',ZIP_DEFLATED,compresslevel=1) as z:
        for n in files:
            z.write(out/n,n)
        z.writestr('SHA256.json',json.dumps(files,sort_keys=True))
    with ZipFile(tmp) as z:
        require(json.loads(z.read('SHA256.json'))==files,'Digest manifest')
        for n,v in files.items():
            require(hashlib.sha256(z.read(n)).hexdigest()==v,n)
    digest = sha(tmp)
    require(not dest.exists(),'Archive collision')
    tmp.rename(dest)
    with Path(str(dest)+'.sha256').open('x') as f:
        print(digest,dest.name,file=f)
    print('PASS 14 trajectories, 5390 checkpoints, 42 window rows',dest,digest)


def baseline(old, sources):
    summary = {r['experiment']:r for r in csv.DictReader(io.StringIO(old.read('summary.csv').decode()))}
    require(len(summary)==48,'E60E matrix size')
    for d,seed,i,mode,key in plan():
        row = summary[key]
        require(row['archive']==sources[i] and row['rounds']=='192' and row['window']=='32',key+' source')
        prefix = Path(sources[i]).stem+'/'+key+'/'
        data = list(map(json.loads,old.open(prefix+'rounds.jsonl')))
        require([r['round'] for r in data]==list(range(193)),key+' reference rounds')
        value = np.mean([r['common_macro_f1'] for r in data[-32:]])
        require(abs(value-float(row['common_macro_f1']))<1e-12,key+' reference score')
    print('PASS 14 reference windows',flush=True)


def main(out,phase,version):
    import client_matrix as a
    root = out.parent
    require(out.name.startswith('E60G-') and out.is_dir() and not out.is_symlink(),'Output directory')
    require(phase in ('gate','extend','export') and version in ('8','9'),'Mode')
    require(not out.with_suffix('.zip').exists(),'Archive exists')
    require(sha(root/E)==PIN,'E6.0-E archive changed')
    a.opt.configure_device('cuda')
    require(a.m.fedagghub.__version__=='0.1.0.dev'+version,'Dependency version')
    with ExitStack() as stack:
        openzip = lambda n: stack.enter_context(ZipFile(root/n))
        old = openzip(E)
        index = json.loads(old.read('index.json'))
        sources = sorted(index['sources'])
        if phase=='gate' and version=='8':
            baseline(old,sources)
        pins = {**index['inputs'],**{n:index['sources'][n]['sha256'] for n in sources}}
        def verify():
            for n,v in pins.items():
                require(sha(root/n)==v,'Source changed '+n)
        verify()
        commit = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        fixed(out/'run.json',dict(commit=commit,inputs=pins,evidence=PIN,budgets=list(BUDGETS),
                                  start=192,replayed=[190,191,192],jobs=list(map(list,plan()))))
        inputs = [openzip(n) for n in a.h.PINS if n.endswith('.zip')]
        archives = [openzip(n) for n in sources]
        work = out/'training'
        for p in [work,out/'gates',out/'evidence']:
            p.mkdir(exist_ok=True)
        def receipt(job):
            return dict(experiment=job[-1],source=pins[sources[job[2]]],commit=commit,
                        exact_rounds=[190,191,192])
        if phase!='gate':
            for job in plan():
                require(json.loads((out/'gates'/(job[-1]+'.json')).read_text())==receipt(job),'Replay incomplete')
        rows = []
        current = None
        for job in plan():
            d,seed,i,mode,key = job
            if phase!='export' and (i==2)!=(version=='9'):
                continue
            if current!=d:
                data = a.h.dataset(inputs,d)
                current = d
            print(phase,key,flush=True)
            src = archives[i]
            if phase=='gate':
                with tempfile.TemporaryDirectory(dir=root) as tmp:
                    stage(src,Path(tmp)/key,189)
                    execute(Path(tmp),data,inputs,src,job,192)
                    for r in range(190,193):
                        compare(src.read(key+'/'+member(r)),Path(tmp)/key/member(r),r)
                fixed(out/'gates'/(key+'.json'),receipt(job))
                print('REPLAY PASS',key,flush=True)
            elif phase=='extend':
                stage(src,work/key,192)
                execute(work,data,inputs,src,job,384)
                require(len(list((work/key).glob('round-*.npz')))==385,key+' count')
            else:
                require((work/key/member(384)).is_file(), key+' extension incomplete')
                stage(src,work/key,192)
                rows.extend(export(out,job,data,inputs,old,sources[i]))
                a.opt.write(out/'summary.csv',rows)
        if phase=='export':
            require(len(rows)==42 and len(list(work.glob('*/round-*.npz')))==5390,'Coverage')
            verify()
            require(sha(root/E)==PIN,'E6.0-E changed')
            pack(out)


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve(),*sys.argv[2:])
