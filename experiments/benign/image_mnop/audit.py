"""E6.0 M-P. Read only saved development evidence. No training imports."""
import argparse
import csv
import hashlib
import io
import json
import math
import sys
import tempfile
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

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
PINS = {
    "cifar10": "211109293ee60a1b263a28b43fc849b49193a82c61d5ea5afde6d8161e585407",
    "fashion-mnist": "e2df51fc930c489fd79121aa4cdaf4b37fff8205413f233a5bf7d90939a55c99",
}
PACKETS = {
    'PC02': ('be1ebb0f2200ec94fdf2c77af1139042e4f063a1413ad9deac85de6996011e1b',
           '0de3982a8de6cec745ac64b11a90c232f3cd664e70c5d8ae56f40426fa6be6d2'),
    'PC03': ('e9908e6a3bfbe43d05ed44d0eb41bf6a8a43b94b17629b0c82373ab446105884',
           '98753f63406aef6eecd31226dcd9e97d4cb44a5c8b368c53fd29f2662b3df6f7'),
    'PC04': ('260bebc12acf9cf1c97f5ae1801ccfa033a14eee5ca6ebbfcd16eab2b1c5d409',
           'dab4c1e91c2013fdfb6505a12275036204351c6ee9ad468934798d1c3505dd46'),
    'PC05': ('211f3f76b364bed80cf857f63184d63b74b375bb7dd6dcb579a571e1c7d28aa8',
           'a9bfae3a78f7210c132e59ecc02d5f4c220828f0078c6ae51df3ee661c39bfd1'),
    'PC06': ('1d1ad40a3f0b251cd329052b70b37404bc8bccb19f1c9588bd0d3823de23c657',
           'a215d358bbbb09f26b027cbec0b27eaf87aad7bf09155820b48cc105622898f4'),
    'PC07': ('5635a0ff828135777be22853740b915e89900323530e77dc5fdf63546c55c501',
           '80c9f27670511fefc443c31da03e99b441c548cb49a8cca205cb21b75b596ec4'),
    'PC08': ('774d57a3fa4050dcdebcf72becdbf8d1ba3f9c14ea162d29fa3cf4c4d3bf9bfd',
           '598488db02a88032139d07d19f74d3d8d213c2412f5ef9837102a198d76b1c95'),
}
SIZES = {'cifar10':1350, 'fashion-mnist':1620}
DIM = {4:17326, 8:68050, 16:269722}
KD = {'PC03':'FedDF', 'PC04':'DCFL-S4'}
SCOPES = ('primary','without_flags')
WINDOWS = [(65,96),(161,192),(33,96),(129,192)]
REV = '435596148b115f3740ce124b27e3ec6df4dbf869'


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def jobs():
    for pc,(_,_,mode,method,targets) in JOBS.items():
        yield 'Images192-v1-'+pc, pc, [mode], method, targets, PACKETS.get(pc,[None])[0]
    for pc,method in KD.items():
        yield 'ImagesKD192-v1-'+pc, pc, ['HM','HSM'], method, (0,), None
    for pc,(name,pin) in PREVIOUS.items():
        yield name[:-4], pc, ['HS' if pc=='PC03' else 'HOMO'], 'FedAvg', (16,), pin


def discover(roots):
    found = defaultdict(list)
    names = {j[0]+'.zip' for j in jobs()}
    names.update(pc+'-'+v[0][:12]+'.zip' for pc,v in PACKETS.items())
    for root in roots:
        if root.is_dir():
            for path in root.rglob('*.zip'):
                if path.name in names and path not in found[path.name]:
                    found[path.name].append(path)
    return found


def select(found, name, pc, pin):
    paths = found[name+'.zip']
    compact = False
    if not paths and name.startswith('Images192-') and pc in PACKETS:
        pin, expected = PACKETS[pc]
        paths = found[pc+'-'+pin[:12]+'.zip']
        compact = True
    if not paths:
        return None
    hashes = set()
    for p in paths:
        h = digest(p)
        hashes.add(h)
        side = Path(str(p)+'.sha256')
        if side.exists():
            check(side.read_text(encoding='utf-8-sig').strip().lower()==h, 'Sidecar mismatch '+str(p))
        if compact:
            check(h==expected,'Changed transfer '+str(p))
        elif pin:
            check(h==pin,'Source pin mismatch '+str(p))
        else:
            check(side.is_file(),'Missing checksum '+str(side))
    check(len(hashes)==1,'Conflicting copies '+name)
    return paths[0],h,compact


def validate_mark(a,d,s,mode,w,legacy):
    size = SIZES[d]
    strata = np.random.default_rng([s,90]).permutation(np.repeat(np.arange(3),10))
    widths = [w]*30 if w else np.array(list(DIM))[strata].tolist()
    check(a['partition_sha256']==PINS[d] and a['matching_strata']==strata.tolist(),'Strata/partition')
    check(a['widths']==([64]*30 if legacy else widths),'Capacity assignment')
    cal = np.random.default_rng([s,817]).permutation(30*size)[:1024]
    check(a['calibration_positions']==cal.tolist(),'BN calibration order')
    owner,counts = np.asarray(a['owner']),np.asarray(a['counts'])
    check(owner.shape==(30*size,) and owner.dtype.kind in 'iu' and owner.min()==0 and owner.max()==29
          and (np.bincount(owner)==size).all(),'Owner vector')
    check(counts.shape==(30,10) and counts.dtype.kind in 'iu' and counts.min()>=0
          and (counts.sum(0)==3*size).all() and (counts.sum(1)==size).all(),'Class totals')
    h = sha(owner.astype('<i4').tobytes())
    check(h==a['allocation'],'Owner fingerprint')
    if mode in ('HS','HSM'):
        check(h==HS[d,s] and a['alpha']==.1,'HS fingerprint')
        check(a['stratum_counts']==[counts[strata==i].sum(0).tolist() for i in range(3)],'Tier counts')
    else:
        check((counts==size//10).all(),'IID totals')
    signature = (h,sha(counts.astype('<i4').tobytes()),sha(json.dumps(a['calibration_ids']).encode()))
    return widths,signature


def client_checks(row,r,widths,size,legacy,method,seed):
    clients = row['clients']
    check(row['round']==r and sorted(v['client'] for v in clients)==(list(range(30)) if r else []),
          'Round or participant mismatch')
    if legacy:
        check(row['upload_bytes']==len(clients)*4*DIM[16],'Large FedAvg payload')
    else:
        check(row['dispatch']==(r-1 if r else None) and
              row['evaluation_phase']==(r%64 if method=='FedRolex' else 0),'Dispatch or phase')
    if r and method in KD.values():
        t = row['server']
        check(t['method']==method and t['round']==r and sorted(t['samples'].values())==[size*10]*3,
              'Server samples')
        if method=='FedDF':
            order = np.random.default_rng([seed,r,603]).permutation(size*30//18)
            check(t['teachers']==30 and t['teacher_weight']==1/30 and
                  t['order_hash']==sha(order.astype('<i8').tobytes()),'FedDF teachers/order')
        else:
            check(bool(t['decision']),'Missing S4 trace')
    for c in clients:
        check(c['n']==size and math.isfinite(c['loss']),'Client sample count or loss')
        if not legacy:
            w = widths[c['client']]
            dim = DIM[w]
            check((c['width'],c['dimension'],c['upload_bytes'])==(w,dim,4*dim),'Contribution shape')
            check(all(math.isfinite(c[k]) and c[k]>=0 for k in ('base_l2','update_l2','rms'))
                  and math.isclose(c['rms'],c['update_l2']/math.sqrt(dim),abs_tol=1e-12),'Update norms')


def scores(x,accuracy,macro,d,scope):
    # columns = truth support, TP, FP, FN
    n,tp,fp,fn = x.T
    check(x.shape==(10,4) and x.min()>=0 and (n==tp+fn).all() and fp.sum()==fn.sum(),'Count identities')
    if scope=='primary':
        check((n==SIZES[d]*10//27).all(),'Development support')
    pred = tp+fp
    f1 = 2*tp/np.maximum(n+pred,1)
    check(abs(tp.sum()/n.sum()-accuracy)<1e-11 and abs(f1.mean()-macro)<1e-11,'Score mismatch')
    return np.column_stack((n,tp/np.maximum(n,1),tp/np.maximum(pred,1),f1,pred==0,fp,fn))


def compact_scores(z,expected):
    def records(k):
        return csv.DictReader(io.TextIOWrapper(z.open(k+'.csv'),encoding='utf-8-sig'))
    def key(v):
        return (v['dataset'],int(v['seed']),v['mode'],v['method'],int(v['width']),v['scope'],int(v['round']))
    scores_by_key = {}
    for v in records('metrics'):
        k = key(v)
        check(k not in scores_by_key,'Duplicate metrics')
        scores_by_key[k] = float(v['accuracy']),float(v['macro_f1'])
    check(set(scores_by_key)==expected,'Incomplete compact matrix')
    values = {k:np.full((10,4),-1,dtype=int) for k in expected}
    for v in records('per_class'):
        k,i = key(v),int(v['class_id'])
        check(0<=i<10 and values[k][i,0]==-1,'Repeated class')
        values[k][i] = [int(v[f]) for f in ('support','tp','fp','fn')]
    for k,x in values.items():
        yield k,scores(x,*scores_by_key[k],k[0],k[-2]),None


def full_case(z,folder,tag,w,legacy,dev,read,out):
    d,s,mode,method = tag
    a = json.loads(read(folder+'/allocation.json'))
    widths,sig = validate_mark(a,d,s,mode,w,legacy)
    groups = sorted(set(widths))
    for i,u in enumerate(widths):
        out['M_clients'].append((*tag,i,u,a['matching_strata'][i],*sig,*a['counts'][i]))
    counts = np.asarray(a['counts'])
    for u in groups:
        subset = counts[np.array(widths)==u]
        for i,col in enumerate(subset.T):
            out['M_support'].append((*tag,u,i,len(col),np.count_nonzero(col),col.sum(),col.min(),col.max()))
    updates = defaultdict(list)
    ctx = None
    for r in range(193):
        data = read(f'{folder}/round-{r:03}.npz')
        with np.load(io.BytesIO(data),allow_pickle=False) as npz:
            row = json.loads(str(npz['record']))
            if r==0:
                ctx = row['context']
                parents = [16] if method in ('FedRolex','HeteroFL') else groups
                for u in parents:
                    keys = [k for k in npz.files if (k not in ('record','prediction') if legacy
                                                       else k.startswith(f's{u}.'))]
                    arrays = [npz[k] for k in keys]
                    check(sum(v.size for v in arrays)==DIM[u] and all(v.dtype==np.float32 for v in arrays),
                          'Parent tensor layout')
                    h = hashlib.sha256()
                    for k,v in sorted(zip(keys,arrays),key=lambda entry:entry[0]):
                        h.update(k.removeprefix(f's{u}.').encode())
                        h.update(v.tobytes())
                    out['O_initial'].append((*tag,u,h.hexdigest()))
                if not legacy:
                    for u in groups:
                        buffers = [npz[k] for k in npz.files if k.startswith(f'bn{u}.')]
                        check(buffers and all(np.isfinite(v).all() for v in buffers),'Evaluator BN')
                        out['N_buffers'].append((*tag,u,len(buffers),sum(v.size for v in buffers),
                                                  sum(v.nbytes for v in buffers)))
            check(row['context']==ctx,'Changed checkpoint context')
            client_checks(row,r,widths,SIZES[d],legacy,method,s)
            if not legacy:
                for c in row['clients']:
                    u = c['width']
                    updates[u].append([c['base_l2'],c['update_l2'],c['rms']])
                    out['N_clients'].append((*tag,r,c['client'],u,*updates[u][-1]))
            for u in groups:
                pred = npz['prediction' if legacy else 'prediction'+str(u)]
                check(pred.shape==(SIZES[d]*100//27,) and pred.dtype.kind in 'iu'
                      and pred.min()>=0 and pred.max()<10,'Prediction vector')
                if not legacy:
                    k = 'logits'+str(u)
                    check((k in npz.files)==(r%16==0),'Logit schedule')
                    if r%16==0:
                        logits = npz[k]
                        check(logits.dtype==np.float32 and logits.shape==(len(pred),10) and
                              np.isfinite(logits).all() and np.array_equal(logits.argmax(1),pred),'Logits')
                for scope in SCOPES:
                    m = (row if legacy else row['models'][str(u)])[scope]
                    cm = np.asarray(m['confusion'])
                    check(cm.shape==(10,10) and cm.dtype.kind in 'iu' and cm.min()>=0,'Confusion matrix')
                    if not legacy:
                        y,flags = dev[d]
                        keep = ~flags if scope=='without_flags' else np.ones(len(y),bool)
                        actual = np.bincount(10*y[keep]+pred[keep],minlength=100).reshape(10,10)
                        check(np.array_equal(cm,actual),'Prediction reconstruction')
                    elif scope=='primary':
                        check(np.array_equal(cm.sum(0),np.bincount(pred.astype(int),minlength=10)),'Predicted totals')
                    tp = cm.diagonal()
                    x = np.column_stack((cm.sum(1),tp,cm.sum(0)-tp,cm.sum(1)-tp))
                    key = (*tag,u,scope,r)
                    yield key,scores(x,m['accuracy'],m['macro_f1'],d,scope),cm
    for u,rows in updates.items():
        base,l2,rms = np.array(rows).T
        out['N_summary'].append((*tag,u,len(rows),DIM[u],4*DIM[u],base.mean(),l2.mean(),
                                 np.median(l2),np.quantile(l2,.95),rms.mean()))


def summarise(hist,out):
    for key,rows in hist.items():
        check(set(rows)==set(range(193)),'Incomplete trajectory')
        for lo,hi in WINDOWS:
            a = np.stack([rows[i][0] for i in range(lo,hi+1)])
            avg = a.mean(0)
            for i,v in enumerate(avg):
                out['P_classes'].append((*key,lo,hi,i,*v[:4],int(a[:,i,4].sum()),*v[5:]))
            out['P_summary'].append((*key,lo,hi,avg[:,3].mean(),avg[:,3].min(),int(a[:,:,4].sum())))
            if rows[lo][1] is not None:
                cm = np.stack([rows[i][1] for i in range(lo,hi+1)])
                rates = cm/np.maximum(cm.sum(2,keepdims=True),1)
                for i,v in enumerate(rates.mean(0)):
                    out['P_confusion'].append((*key,lo,hi,i,*v))


def audit_source(z,job,compact,out,devhash):
    name,pc,modes,method,targets,pin = job
    legacy = targets==(16,)
    names = set(z.namelist())
    check(len(names)==len(z.namelist()),'Duplicate ZIP name')
    manifest = {} if compact else json.loads(z.read('SHA256.json'))
    if not compact:
        check(names==set(manifest)|{'SHA256.json'},'Unexpected ZIP contents')
    seen = set()

    def read(k):
        b = z.read(k)
        if not compact:
            check(sha(b)==manifest[k],'Invalid member '+k)
            seen.add(k)
        return b

    env = json.loads(read('run.json'))
    required = dict(clients=30,seeds=[42,211],epochs=2,batch=64,rounds=192,split_seed=6001,
                    split=[90,5,5],architecture='ResNet-20 Option A',full_participation=True,
                    reserved_test_accessed=False)
    check(all(env[k]==v for k,v in required.items()),'Configuration mismatch')
    if len(modes)==1:
        check(env.get('alpha')==(.1 if modes[0] in ('HS','HSM') else None),'Alpha')
    else:
        check(env['alpha']=={'HM':None,'HSM':.1},'KD alpha')
    check(env.get('method',env.get('aggregation'))==method and env.get('modes',[env.get('mode')])==modes,
          'Wrong assignment')
    if not legacy:
        check(env['workstation']==pc and env['partition_sha256']==PINS and env['logits_interval']==16
              and env['lr']=='cosine192','Run configuration')
        partition = json.loads(read('partitions.json'))
        check(partition['actual']==partition['expected']==PINS,'Partition manifest')
        if method not in KD.values():
            check(env['commit']==REV,'Night revision')
        if method in ('FedRolex','HeteroFL'):
            exposure = json.loads(read('exposure.json'))
            for w in DIM:
                fields = exposure[str(w)]
                def total(k):
                    return sum(v[k]*(9 if layer=='0.weight' or layer.endswith(('.branch.0.weight','.branch.3.weight'))
                                     else 1) for layer,v in fields.items())
                check(total('pairs')==DIM[16] and DIM[w]<=total('covered')<=DIM[16],'Exposure')
                out['O_coordinates'].append((name,method,w,total('covered'),total('pairs')))
    cases = {}
    expected = set()
    dev = {}
    for d in SIZES:
        if not compact:
            raw = read(d+'-partition.json')
            check(sha(raw)==PINS[d],'Partition pin')
            ids = json.loads(raw)['roles']['client_training']['source_ids']
            for case in (k for k in names if k.startswith(d+'-') and k.endswith('/allocation.json')):
                a = json.loads(read(case))
                check([ids[i] for i in a['calibration_positions']]==a['calibration_ids'],'Calibration IDs')
            if not legacy:
                b = read(d+'-development.json')
                check(devhash.setdefault(d,sha(b))==sha(b),'Changed development labels or flags')
                a = json.loads(b)
                dev[d] = np.array(a['labels'],dtype=int),np.array(a['flags'],dtype=bool)
        for s in (42,211):
            for mode in modes:
                for w in targets:
                    tag = (d,s,mode,method)
                    suffix = 'ResNet20' if legacy else method+('-w'+str(w) if w else '-mixed')
                    cases[f'{d}-{s}-{mode}-{suffix}'] = tag,w
                    for u in ([w] if w else DIM):
                        for scope in SCOPES:
                            expected.update((*tag,u,scope,r) for r in range(193))
    if compact:
        check(json.loads(read('verification.json'))['sha256']==pin,'Transfer source')
        data = compact_scores(z,expected)
    else:
        check({k for k in names if k.endswith('.npz') and '/round-' in k}==
              {f'{case}/round-{r:03}.npz' for case in cases for r in range(193)},'Checkpoint inventory')
        data = (item for case,(tag,w) in cases.items()
                for item in full_case(z,case,tag,w,legacy,dev,read,out))
    hist = defaultdict(dict)
    for key,x,cm in data:
        expected.remove(key)
        hist[key[:-1]][key[-1]] = x,cm
    check(not expected,'Missing observations')
    if not legacy:
        complete = json.loads(read('complete.json'))
        check(sorted(complete['cases'])==sorted(cases) and complete['checkpoints']==193*len(cases)
              and complete['delivered_histories']*2==len(hist)
              and complete['logit_snapshots']*2==13*len(hist),'Completion manifest')
    for k in set(manifest)-seen:
        read(k)
    summarise(hist,out)
    return env['commit'],len(cases)


TAG = 'dataset seed mode method'
HIST = TAG+' width scope start end'
HEAD = {
    'sources':'archive evidence sha256 revision cases',
    'coverage':'archive status M N O P',
    'M_support':TAG+' width class_id clients supporting_clients records min_per_client max_per_client',
    'N_buffers':TAG+' width evaluator_buffer_tensors scalars bytes',
    'O_initial':TAG+' parent_width initial_sha256',
    'M_clients':TAG+' client width stratum owner_sha counts_sha calibration_sha '+' '.join(f'class{i}' for i in range(10)),
    'N_clients':TAG+' round client width base_l2 update_l2 rms',
    'N_summary':TAG+' width observations dimension upload_bytes mean_base mean_l2 median_l2 p95_l2 mean_rms',
    'O_coordinates':'archive method width covered total',
    'O_matches':TAG+' width reference allocation_match',
    'P_classes':HIST+' class_id support recall precision f1 zero_prediction_rounds mean_fp mean_fn',
    'P_confusion':HIST+' true_class '+' '.join(f'pred{i}' for i in range(10)),
    'P_summary':HIST+' macro_f1 worst_class_f1 omitted_class_rounds'
}


def matches(out):
    initial = {}
    for d,s,mode,method,u,h in out['O_initial']:
        check(initial.setdefault((d,s,u),h)==h,'Initial parent drift '+str((d,s,mode,method,u)))
    refs = {}
    for d,s,mode,method,i,w,stratum,*v in out['M_clients']:
        k = d,s,mode,method,w
        check(refs.setdefault(k,v[:3])==v[:3],'Inconsistent allocation')
    blocks = {}
    for (d,s,mode,method,w),sig in refs.items():
        regime = 'HS' if mode in ('HSM','HS') else 'HOMO'
        check(blocks.setdefault((d,s,regime),sig)==sig,'Ownership/count/calibration drift')
        if mode in ('HM','HSM'):
            other = refs.get((d,s,regime,'FedAvg',w))
            out['O_matches'].append((d,s,mode,method,w,regime,'MATCH' if other==sig else 'PENDING'))


def run(roots,results):
    found = discover(roots)
    out = defaultdict(list)
    devhash = {}
    for job in jobs():
        name,pc,_,_,targets,pin = job
        source = select(found,name,pc,pin)
        if source is None:
            print('MISSING',name+'.zip')
            out['coverage'].append((name,'MISSING',*['PENDING']*4))
            continue
        path,h,compact = source
        print('Checking',path,flush=True)
        with zipfile.ZipFile(path) as z:
            revision,n = audit_source(z,job,compact,out,devhash)
        kind = 'COMPACT' if compact else 'FULL'
        out['sources'].append((path.name,kind,h,revision,n))
        if compact:
            state = ('PENDING','PENDING','CONFIG_ONLY','CLASS_ONLY')
        elif targets==(16,):
            state = ('CHECKED','PAYLOAD_ONLY','PARTICIPATION','STORED_CONFUSION')
        else:
            state = ('CHECKED','RECORDED_NORMS','ROUND_CHECKS','RECONSTRUCTED')
        out['coverage'].append((name,kind,*state))
    check(out['sources'],'No recognised evidence under '+str(roots))
    matches(out)
    results.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='E60MNOP-'+datetime.now().strftime('%Y%m%d-%H%M%S-'),dir=results))
    for name,header in HEAD.items():
        with (folder/(name+'.csv')).open('x',newline='',encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(header.split())
            writer.writerows(out[name])
    status = dict(status='PARTIAL' if any(r[1]!='FULL' for r in out['coverage']) else 'ALL_SOURCES_WITH_LIMITATIONS',
                  source_count=len(out['sources']),full=sum(r[1]=='FULL' for r in out['coverage']),
                  expected_sources=12,expected_trajectories=64,observed_trajectories=sum(r[-1] for r in out['sources']),
                  matched_capacity_pairs=sum(r[-1]=='MATCH' for r in out['O_matches']),expected_pairs=120,
                  limitations=['Legacy Large FedAvg lacks individual update norms',
                               'Stored diagnostics cannot independently replay local training or aggregation'],
                  implementation_sha256=digest(Path(__file__)),numpy=np.__version__,python=sys.version)
    (folder/'status.json').write_text(json.dumps(status,indent=2))
    inventory = {p.name:digest(p) for p in folder.iterdir()}
    target = Path(str(folder)+'.zip')
    with zipfile.ZipFile(target,'x',compression=8) as z:
        for k in inventory:
            z.write(folder/k,k)
        z.writestr('SHA256.json',json.dumps(inventory,indent=2))
    with zipfile.ZipFile(target) as z:
        check(json.loads(z.read('SHA256.json'))==inventory and
              all(sha(z.read(k))==v for k,v in inventory.items()),'Output verification')
    with Path(str(target)+'.sha256').open('x') as f:
        f.write(digest(target)+'\n')
    print('Archive | format | M | N | O | P')
    for record in out['coverage']:
        print(' | '.join(record))
    print(json.dumps(status,indent=2))
    print('Verified output',target)
    print('Coverage',folder/'coverage.csv')
    return folder


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--root',type=Path,action='append')
    p.add_argument('--results',type=Path,default=Path.home()/'MHFL-results')
    args = p.parse_args()
    cloud = Path.home()/'OneDrive - UWE Bristol'
    run(args.root or [args.results,cloud/'MHFL-Transfer',cloud/'PhD'/'MHFL-Security'],args.results)
