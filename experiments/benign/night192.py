"""Clean overnight image matrix. All source archives remain read-only."""
import argparse
import hashlib
import json
import math
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import torch

import pc03_images as replay
from image_e60a import prepare, immutable, DATASETS, SEEDS
from image_hs import skew, verify_partitions, PINS
from e510_checks import sidecar, verify
from night_maps import p, f, check, WIDTHS, COUNTS, SHARED, dispatch, combine, coverage
from resnet_pilot import save, read, digest, encode, write, monitor

# Host suffix, experiment, allocation, aggregator, reference widths (zero = all)
JOBS = {
    'PC01': ('84','A2','HOMO','FedAvg',(4,8)),
    'PC02': ('8D','D','HSM','FedRolex',(0,)),
    'PC03': ('8S','B2','HS','FedAvg',(4,8)),
    'PC04': ('8T','C','HM','FedRolex',(0,)),
    'PC05': ('7Z','E','HM','HeteroFL',(0,)),
    'PC06': ('88','F','HSM','HeteroFL',(0,)),
    'PC07': ('8R','G','HM','ClusterFedAvg',(0,)),
    'PC08': ('8L','H','HSM','ClusterFedAvg',(0,)),
}
HOSTS = {'STU-CZC62373'+job[0]:pc for pc,job in JOBS.items()}
HS = {
    ('cifar10',42):'6996b99ec35f54c004644a5048da8d462241f9936bd3790454c2e35a16490105',
    ('cifar10',211):'787f97d21f50b5d5a44403489a31733100e8e29062cc18798f67fb7784b84d49',
    ('fashion-mnist',42):'0cff8197dc28ec1720e8f2d8b80bded8d04bded1b3d28d1739395abeaba2e1d4',
    ('fashion-mnist',211):'7d676f9a0db2b3bb60f1a93a981f9238e9c9008401307d4b5b247edca6f91a16',
}
PREVIOUS = {
    'PC01':('E60A-Images-20261218-162642-870.zip','2a672eca777f131623147c58827c2502a3b74343030c4a030f5f58d29541f13a'),
    'PC03':('E60B-Images-HS-PC03-6001.zip','780a6d09a2cca4e57fb9af870b9adff72cd3b9c685d24641da66f28029e1f2f8'),
}
SCOPES = ('primary','without_flags')


def identity():
    node = platform.node().upper()
    check(node in HOSTS,'Unregistered image host '+node)
    return HOSTS[node]


def previous(pc,root):
    if pc in PREVIOUS:
        name,pin = PREVIOUS[pc]
        check(digest(root/name)==pin and (root/(name+'.sha256')).read_text().strip().lower()==pin,
              'Previous reference changed: '+name)
        print('PASS prior reference',name,pin,flush=True)


def ownership(name,seed,mode,y,mark,w):
    if mode in ('HS','HSM'):
        mark,_ = skew(name,seed,y,mark)
        check(mark['allocation']==HS[name,seed],'PC03 HS ownership mismatch')
    widths = [w]*30 if w else [WIDTHS[int(i)] for i in mark['matching_strata']]
    groups = {u:[i for i,v in enumerate(widths) if v==u] for u in sorted(set(widths))}
    check(all(len(v)==(30 if w else 10) for v in groups.values()),'Capacity balance')
    mark = dict(mark,widths=widths,stage_channels=[[u,2*u,4*u] for u in widths])
    return mark,widths,groups


def evaluate(net,state,x,cal,dev,truth,flags):
    # Tap only development batches after the original BN calibration.
    blocks = []
    def hook(m,inputs,output):
        if not m.training:
            blocks.append(output[:,0].detach())
    handle = net.register_forward_hook(hook)
    try:
        a,b,pred = f.evaluate(net,state,x,cal,dev,truth,flags)
    finally:
        handle.remove()
    z = torch.cat(blocks).cpu().numpy()
    check(z.dtype==np.float32 and z.shape==(len(truth),10) and
          np.array_equal(z.argmax(1),pred),'FP32 prediction mismatch')
    for row in (a,b):
        c = row['confusion']
        row['per_class']['zero_prediction'] = c.sum(0)==0
    return dict(primary=a,without_flags=b),pred,z


def signature(arrays):
    h = hashlib.sha256()
    for k in sorted(arrays):
        a = np.asarray(arrays[k])
        h.update(encode([k,a.dtype.str,a.shape]).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def store(path,arrays):
    tmp = path.with_suffix('.partial')
    check(not path.exists(),'Existing checkpoint')
    with tmp.open('wb') as stream:
        np.savez(stream,checksum=signature(arrays),**arrays)
    tmp.rename(path)


def load(path):
    with np.load(path,allow_pickle=False) as z:
        data = {k:z[k] for k in z.files}
    check(str(data.pop('checksum'))==signature(data),'Corrupt checkpoint '+str(path))
    return data


def diagnostic(i,w,local,base,loss,n):
    ss = sum(float(np.square(local[k]-v,dtype=np.float64).sum()) for k,v in base.items())
    norm = sum(float(np.square(v,dtype=np.float64).sum()) for v in base.values())
    check(math.isfinite(ss+norm+loss),'Non-finite submission')
    return dict(client=i,width=w,n=n,loss=loss,dimension=COUNTS[w],upload_bytes=4*COUNTS[w],
                base_l2=math.sqrt(norm),update_l2=math.sqrt(ss),rms=math.sqrt(ss/COUNTS[w]))


def trajectory(folder,seed,data,mark,widths,groups,env,limit=192,attack=None):
    folder.mkdir(exist_ok=True)
    immutable(folder/'allocation.json',mark)
    x,y,dev,truth,flags = data
    if attack is not None:
        from image_attacks import ImageAttack
        check(isinstance(attack, ImageAttack) and
              attack.owner_sha256 == hashlib.sha256(np.asarray(mark['owner']).astype('<i4').tobytes()).hexdigest() and
              attack.strata_sha256 == hashlib.sha256(np.asarray(mark['matching_strata']).astype('<i4').tobytes()).hexdigest() and
              attack.labels_sha256 == hashlib.sha256(y.detach().cpu().numpy().astype('<i8').tobytes()).hexdigest() and
              attack.seed == seed, 'Attack assignment mismatch')
        immutable(folder/'attack.json',attack.manifest())
    ids = [np.flatnonzero(np.asarray(mark['owner'])==i) for i in range(30)]
    sizes = list(map(len,ids))
    check(len(set(sizes))==1 and sum(sizes)==len(y),'Wrong client sizes')
    cal = torch.as_tensor(mark['calibration_positions'],device=x.device)
    method = env['method']
    context_input = [env,folder.name,seed,mark]
    if attack is not None:
        context_input.append(attack.manifest())
    context = hashlib.sha256(encode(context_input).encode()).hexdigest()
    nets = {w:p.network(seed,x.device,w) for w in groups}
    parent = {w:p.parameters(nets[w]) for w in ((16,) if method in SHARED else groups)}
    engines = {w:p.Clients(x,y,ids,seed,p.parameters(nets[w]),1,idx) for w,idx in groups.items()}
    def update(state,r):
        bases,merge = dispatch(state,widths,method,r)
        rows = {}
        if attack is not None:
            training_y = attack.training_labels(y) if r < 96 else y
            for engine in engines.values():
                engine.y = training_y
        for w,engine in engines.items():
            rows.update(engine.train(bases[w],r,p.SETTING))
        local = [diagnostic(i,w,rows[i][0],bases[w],rows[i][1],sizes[i]) for i,w in enumerate(widths)]
        if attack is not None and attack.kind == 'A3':
            rows = {i:(attack.submission(bases[widths[i]],value,i,r),loss)
                    for i,(value,loss) in rows.items()}
            for i,w in enumerate(widths):
                local[i]['submitted_l2'] = diagnostic(i,w,rows[i][0],bases[w],rows[i][1],sizes[i])['update_l2']
        return combine(state,groups,rows,sizes,merge,r),local

    history = []
    files = sorted(folder.glob('round-*.npz'))
    check(len(files)<=limit+1,'Too many checkpoints')
    for r,path in enumerate(files):
        check(path.name==f'round-{r:03}.npz','Non-contiguous history')
        saved = load(path)
        row = json.loads(str(saved['record']))
        check(row['context']==context and row['round']==r,'Resume configuration mismatch')
        history.append(row)
        if r==len(files)-1:
            parent = {w:{k:saved[f's{w}.{k}'] for k in state} for w,state in parent.items()}
    if files:
        print('Verified',folder.name,len(files),'checkpoints',flush=True)
    for r in range(len(files),limit+1):
        tick = time.perf_counter()
        local = []
        if r:
            before = parent
            parent,local = update(before,r-1)
            if r==1:
                # Restore persisted initialisation and repeat one real local round.
                init = load(folder/'round-000.npz')
                restored = {w:{k:init[f's{w}.{k}'] for k in s} for w,s in before.items()}
                repeat,other = update(restored,0)
                check(local==other and all(signature(v)==signature(repeat[w]) for w,v in parent.items()),
                      'Round 1 restart mismatch')
                print('PASS exact round 1 replay',folder.name,flush=True)
        arrays = {f's{w}.{k}':v for w,s in parent.items() for k,v in s.items()}
        # State at r is the model to be dispatched for zero-based training step r.
        delivered,_ = dispatch(parent,widths,method,r)
        metrics = {}
        for w,s in delivered.items():
            key = str(w)
            metrics[key],pred,z = evaluate(nets[w],s,x,cal,dev,truth,flags)
            arrays['prediction'+key] = pred.astype(np.uint8)
            if r%16==0:
                arrays['logits'+key] = z
            for k,v in nets[w].named_buffers():
                arrays[f'bn{w}.{k}'] = v.detach().cpu().numpy()
        row = dict(context=context,round=r,models=metrics,clients=local,
                   lr=p.lr(r-1) if r else None,dispatch=r-1 if r else None,
                   evaluation_phase=r%64 if method=='FedRolex' else 0,
                   seconds=time.perf_counter()-tick)
        arrays['record'] = encode(row)
        store(folder/f'round-{r:03}.npz',arrays)
        history.append(row)
        if r<=3 or r%8==0 or r==limit:
            print(folder.name,r,'macro-F1',{w:round(s['primary']['macro_f1'],5) for w,s in metrics.items()},
                  'seconds',round(row['seconds'],2),flush=True)
    return history


def summarise(folder,history,truth,flags,groups,tag,summary,metrics,classes):
    check(len(history)==193,'Incomplete trajectory')
    for r,row in enumerate(history):
        check(len(row['clients'])==(30 if r else 0),'Incomplete round')
        data = load(folder/f'round-{r:03}.npz')
        check(encode(row)==encode(json.loads(str(data['record']))),'Record mismatch')
        for w in groups:
            pred = data['prediction'+str(w)]
            key = 'logits'+str(w)
            check((key in data)==(r%16==0),'Logit schedule')
            if key in data:
                z = data[key]
                check(z.dtype==np.float32 and z.shape==(len(truth),10) and np.isfinite(z).all()
                      and np.array_equal(z.argmax(1),pred),'Logit verification')
            for scope,keep in [('primary',np.ones(len(flags),bool)),('without_flags',~flags)]:
                result = row['models'][str(w)][scope]
                cm = np.bincount(10*truth[keep].astype(int)+pred[keep],minlength=100).reshape(10,10)
                check(np.array_equal(cm,result['confusion']) and
                      abs(f.scores(cm)['macro_f1']-result['macro_f1'])<1e-12,'Metric reconstruction')
                info = dict(**tag,width=w,scope=scope,round=r)
                metrics.append(dict(**info,**{k:v for k,v in result.items() if k not in ('confusion','per_class')}))
                for i in range(10):
                    classes.append(dict(**info,class_id=i,**{k:v[i] for k,v in result['per_class'].items()}))
    for w in groups:
        for scope in SCOPES:
            values = [row['models'][str(w)][scope] for row in history]
            series = np.array([v['macro_f1'] for v in values])
            summary.append(dict(**tag,width=w,scope=scope,
                accuracy32=np.mean([v['accuracy'] for v in values[-32:]]),
                mean32=series[-32:].mean(),sd32_pp=100*series[-32:].std(),
                change32_pp=100*(series[-32:].mean()-series[-64:-32].mean()),
                mean64=series[-64:].mean(),change64_pp=100*(series[-64:].mean()-series[-128:-64].mean())))


def archive(out,target):
    inventory = {q.relative_to(out).as_posix():digest(q) for q in out.rglob('*')
                 if q.is_file() and q.suffix in ('.json','.npz','.csv')}
    if not target.exists():
        tmp = target.with_suffix('.partial')
        with ZipFile(tmp,'w',compression=8,compresslevel=1,allowZip64=True) as z:
            for key in inventory:
                z.write(out/key,key)
            z.writestr('SHA256.json',encode(inventory))
        with ZipFile(tmp) as z:
            check(verify(z)==inventory,'Archive verification failed')
        tmp.rename(target)
    with ZipFile(target) as z:
        check(verify(z)==inventory,'Archive differs from original directory')
    print('PASS',target,sidecar(target),flush=True)


def main():
    ap = argparse.ArgumentParser()
    for field in ('repo','root','out'):
        ap.add_argument('--'+field,type=Path,required=True)
    args = ap.parse_args()
    pc = identity()
    _,stage,mode,method,targets = JOBS[pc]
    here = Path(__file__).resolve().parent
    out = args.out
    target = out.with_suffix('.zip')
    previous(pc,out.parent)
    for repo in (here,args.repo):
        check(not f.git(repo,'status','--porcelain','--untracked-files=no'),'Tracked changes')
    check(f.git(args.repo,'rev-parse','HEAD')==f.DH,'DataHub revision mismatch')
    check(out.name=='Images192-v1-'+pc,'Output assignment')
    if target.exists():
        check((out/'complete.json').is_file(),'Missing local results')
        archive(out,target)
        return
    check(shutil.disk_usage(out.parent).free>12*1024**3,'Need 12 GiB available for results')
    folder,doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1,'Expected one GPU')
    proof = here/'pc01_e58_reference.json'
    ref = read(proof)
    check(ref['archive']==replay.PIN58,'Wrong replay reference')
    runtime = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
        cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
        gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK)
    for k,v in runtime.items():
        check(ref['runtime'][k]==v,'Runtime mismatch '+k)
    env = dict(runtime,host=platform.node(),workstation=pc,stage='E6.0-'+stage,mode=mode,
        method=method,alpha=.1 if mode in ('HS','HSM') else None,clients=30,full_participation=True,
        split_seed=6001,split=[90,5,5],seeds=list(SEEDS),datasets=list(DATASETS),
        targets=list(targets),batch=64,epochs=2,rounds=192,lanes=1,logits_interval=16,
        commit=f.git(here,'rev-parse','HEAD'),reference_sha256=digest(proof),
        driver=subprocess.check_output(['nvidia-smi','--query-gpu=driver_version','--format=csv,noheader'],text=True).strip(),
        fed_commit='6e49f2cc529520fed37ecca4af634550af3148ca',reserved_test_accessed=False,
        partition_sha256=PINS,architecture='ResNet-20 Option A',lr='cosine192',command=sys.argv[1:])
    out.mkdir(exist_ok=True)
    immutable(out/'run.json',env)
    print('Assignment',env,flush=True)
    prepared = {d:prepare(args,folder,doc,d,None) for d in DATASETS}
    immutable(out/'partitions.json',verify_partitions(out))
    if method in SHARED:
        immutable(out/'exposure.json',{str(w):v for w,v in coverage(method).items()})
    for d,(cpu,marks) in prepared.items():
        immutable(out/(d+'-development.json'),dict(labels=cpu[3],flags=cpu[4]))
        for seed in SEEDS:
            mark,_,_ = ownership(d,seed,mode,cpu[1],marks[seed],targets[0])
            print('PASS ownership',d,seed,mark['allocation'],flush=True)
    print('PASS both PC01 partitions. Starting qualification only.',flush=True)
    immutable(out/'replay.json',replay.qualify(args,folder,doc,ref,env))
    torch.cuda.empty_cache()
    print('PASS qualification. Starting',pc,stage,mode,method,flush=True)
    summary,metrics,classes = [],[],[]
    cases = []
    for d in DATASETS:
        cpu,marks = prepared.pop(d)
        data = tuple(torch.tensor(a,device='cuda') for a in cpu[:3])+cpu[3:]
        for seed in SEEDS:
            for w in targets:
                mark,widths,groups = ownership(d,seed,mode,cpu[1],marks[seed],w)
                name = f'{d}-{seed}-{mode}-{method}-'+(f'w{w}' if w else 'mixed')
                case = out/name
                if (case/'round-192.npz').exists():
                    history = trajectory(case,seed,data,mark,widths,groups,env)
                else:
                    with monitor(case,'training',save):
                        history = trajectory(case,seed,data,mark,widths,groups,env)
                summarise(case,history,cpu[3],cpu[4],groups,
                          dict(dataset=d,seed=seed,mode=mode,method=method),summary,metrics,classes)
                cases.append(name)
                print('VERIFIED',len(cases),'/',len(targets)*4,name,flush=True)
                del history
                torch.cuda.empty_cache()
        del cpu,data
    check(len(cases)==4*len(targets) and len(list(out.glob('*/round-*.npz')))==193*len(cases),
          'Incomplete matrix')
    for key,rows in [('summary',summary),('metrics',metrics),('per_class',classes)]:
        write(out/(key+'.csv'),rows)
    immutable(out/'complete.json',dict(cases=cases,rounds=192,checkpoints=len(cases)*193,
              delivered_histories=len(summary)//2,logit_snapshots=len(summary)//2*13))
    previous(pc,out.parent)
    archive(out,target)


if __name__=='__main__':
    main()
