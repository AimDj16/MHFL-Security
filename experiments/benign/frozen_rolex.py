"""Read-only parent audit. Only development inputs and the original client pool."""
import argparse
import io
import json
import platform
import tempfile
import subprocess
import rolex_transfer as transfer
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import torch

import night192 as n
from night192 import check, p, f

ORIGIN = '435596148b115f3740ce124b27e3ec6df4dbf869'
PINS = {
    'PC02': ('HSM','be1ebb0f2200ec94fdf2c77af1139042e4f063a1413ad9deac85de6996011e1b'),
    'PC04': ('HM','260bebc12acf9cf1c97f5ae1801ccfa033a14eee5ca6ebbfcd16eab2b1c5d409')}
ARMS = ('original1024','disjoint1024','expanded4096')


def pools(mark,seed,size):
    order = np.random.default_rng([seed,817]).permutation(size)
    check(size>=4096 and np.array_equal(order[:1024],mark['calibration_positions']),
          'Calibration mismatch')
    return dict(zip(ARMS,[order[:1024],order[1024:2048],order[:4096]],strict=True))


def verify_reference(w,net,reference,pred,z):
    check(np.array_equal(pred,reference[f'prediction{w}']),f'Prediction mismatch w{w}')
    check(np.array_equal(z,reference[f'logits{w}']),f'Logit mismatch w{w}')
    for k,v in net.named_buffers():
        check(np.array_equal(v.detach().cpu().numpy(),reference[f'bn{w}.{k}']),
              f'BN mismatch w{w} {k}')


def measure(pred,truth,base):
    check(pred.shape==truth.shape and np.all(pred<10),'Invalid predictions')
    cm = np.bincount(10*truth.astype(int)+pred,minlength=100).reshape(10,10)
    s = f.scores(cm)
    return dict(macro_f1_pct=100*s['macro_f1'],accuracy_pct=100*s['accuracy'],
                omitted_classes=int((cm.sum(0)==0).sum()),disagreement_pct=100*np.mean(pred!=base))


def scan(case,seed,parent,reference,data,cal,phases=64):
    x,dev,truth,flags = data
    nets = {w:p.network(seed,x.device,w) for w in n.WIDTHS}
    frozen = n.signature(parent)
    idx = {arm:torch.as_tensor(v,device=x.device) for arm,v in cal.items()}
    for phase in range(phases):
        target = case/f'phase-{phase:02}.npz'
        # Always recheck phase zero, including after interruption.
        if target.exists() and phase:
            continue
        views,_ = n.dispatch({16:parent},[4,8,16],'FedRolex',phase)
        out = dict(parent=frozen,phase=phase)
        for arm,ix in idx.items():
            for w,net in nets.items():
                _,pred,z = n.evaluate(net,views[w],x,ix,dev,truth,flags)
                if phase==0 and arm==ARMS[0]:
                    verify_reference(w,net,reference,pred,z)
                out[f'{arm}_{w}'] = pred.astype(np.uint8)
            if phase==0 and arm==ARMS[0]:
                print('PASS exact phase 0 predictions, logits and BN',case.name,flush=True)
        if target.exists():
            check(n.signature(n.load(target))==n.signature(out),'Phase zero changed')
        else:
            n.store(target,out)
        if phase%8==7:
            print(case.name,phase+1,'/',phases,flush=True)
    check(n.signature(parent)==frozen,'Parent changed')
    return frozen


def report(case,tag,truth,flags,frozen,phases=64):
    rows,summary = [],[]
    for phase in range(phases):
        block = n.load(case/f'phase-{phase:02}.npz')
        check(int(block['phase'])==phase and str(block['parent'])==frozen,'Parent/phase drift')
        for w in n.WIDTHS:
            for scope,keep in [('primary',np.ones(len(flags),bool)),('without_flags',~flags)]:
                base = block[f'{ARMS[0]}_{w}'][keep]
                for arm in ARMS:
                    pred = block[f'{arm}_{w}'][keep]
                    result = measure(pred,truth[keep],base)
                    if arm==ARMS[0]:
                        original = result['macro_f1_pct']
                    rows.append(dict(**tag,width=w,scope=scope,arm=arm,phase=phase,**result,
                                     delta_pp=result['macro_f1_pct']-original))
    for w in n.WIDTHS:
        for scope in ('primary','without_flags'):
            for arm in ARMS:
                group = [v for v in rows if (v['width'],v['scope'],v['arm'])==(w,scope,arm)]
                y = np.array([v['macro_f1_pct'] for v in group])
                delta = np.abs([v['delta_pp'] for v in group])
                summary.append(dict(**tag,width=w,scope=scope,arm=arm,
                    mean_pct=y.mean(),sd_pp=y.std(),min_pct=y.min(),max_pct=y.max(),
                    first_pct=y[0],last_pct=y[-1],phase0_minus_last_pp=y[0]-y[-1],
                    mean_abs_bn_pp=delta.mean(),max_abs_bn_pp=delta.max(),
                    disagreement_pct=np.mean([v['disagreement_pct'] for v in group]),
                    phases_with_missing=sum(v['omitted_classes']>0 for v in group)))
    return rows,summary


def main(*,pc04_on_pc02=False):
    ap = argparse.ArgumentParser()
    for field in ('root','repo','results'):
        ap.add_argument('--'+field,type=Path,required=True)
    args = ap.parse_args()
    pc = n.identity()
    origin = transfer.PAIRS.get(pc,pc)
    if pc04_on_pc02:
        check(pc=='PC02','Central HM requires PC02')
        origin = 'PC04'
    mode,pin = PINS[origin]
    cross = origin!=pc
    if cross:
        check(transfer.identify()==pc and pin==transfer.HASH[origin],'Routing mismatch')
    local = args.results/'FedRolex-imports-v1' if cross else args.results
    suffix = f'{origin}-on-{pc}' if cross else pc
    source = local/f'Images192-v1-{origin}.zip'
    check(n.digest(source)==pin==Path(str(source)+'.sha256').read_text().strip().lower(),
          'Source SHA mismatch')
    out = args.results/f'RolexBN-v1-{suffix}'
    target = out.with_suffix('.zip')
    if target.exists():
        check((out/'complete.json').exists(),'Incomplete output')
        n.archive(out,target)
        return
    check(f.git(args.repo,'rev-parse','HEAD')==f.DH and not f.git(args.repo,'status','--porcelain'),
          'DataHub mismatch')
    f.bind(args.repo)
    f.c7.base.configure(True)
    folder,doc = f.handoff(args.root)
    runtime = dict(python=platform.python_version(),torch=str(torch.__version__),numpy=np.__version__,
        fedagghub=f.fedagghub.__version__,cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),
        gpu=torch.cuda.get_device_name(),host=transfer.HOST[origin],commit=ORIGIN,workstation=origin,
        rounds=192,method='FedRolex',mode=mode,partition_sha256=n.PINS,reserved_test_accessed=False)
    out.mkdir(exist_ok=True)
    rows,summary = [],[]
    with ZipFile(source) as z, tempfile.TemporaryDirectory(dir=args.results) as temp:
        n.verify(z)
        run = json.loads(z.read('run.json'))
        driver = subprocess.check_output(['nvidia-smi','--query-gpu=driver_version','--format=csv,noheader'],text=True).strip()
        if cross:
            check(driver==run['driver'],'Driver changed since original study')
        executor = dict(workstation=pc,host=platform.node(),driver=driver)
        for k,v in runtime.items():
            check(run[k]==v,'Runtime or protocol mismatch '+k)
        n.immutable(out/'run.json',dict(source=source.name,sha256=pin,source_runtime=runtime,executor=executor,
            audit_revision=f.git(Path(__file__).resolve().parent,'rev-parse','HEAD'),
            training_performed=False,arms=list(ARMS),phases=64))
        args.out = Path(temp)
        for d in n.DATASETS:
            cpu,marks = n.prepare(args,folder,doc,d,None)
            check(n.digest(args.out/(d+'-partition.json'))==n.PINS[d],'Partition mismatch')
            x,dev = (torch.tensor(cpu[i],device='cuda') for i in (0,2))
            truth,flags = cpu[3:]
            for seed in n.SEEDS:
                name = f'{d}-{seed}-{mode}-FedRolex-mixed'
                case = out/name
                case.mkdir(exist_ok=True)
                mark,_,_ = n.ownership(d,seed,mode,cpu[1],marks[seed],0)
                check(n.encode(mark)==n.encode(json.loads(z.read(name+'/allocation.json'))),'Owner drift')
                cal = pools(mark,seed,len(x))
                n.immutable(case/'positions.json',cal)
                ref = n.load(io.BytesIO(z.read(name+'/round-192.npz')))
                check(json.loads(str(ref['record']))['round']==192,'Wrong round')
                parent = {k[4:]:v for k,v in ref.items() if k.startswith('s16.')}
                check(sum(v.size for v in parent.values())==269722,'Invalid parent')
                frozen = scan(case,seed,parent,ref,(x,dev,truth,flags),cal)
                r,s = report(case,dict(dataset=d,seed=seed,mode=mode),truth,flags,frozen)
                rows.extend(r)
                summary.extend(s)
            del cpu,x,dev
        n.verify_partitions(args.out)
    check(len(rows)==4608 and len(summary)==72 and n.digest(source)==pin,'Final verification')
    n.write(out/'phase.csv',rows)
    n.write(out/'summary.csv',summary)
    n.immutable(out/'complete.json',dict(parents=4,forward_evaluations=2304,phase_files=256,
                source_unchanged=True,reserved_test_accessed=False,training_performed=False))
    n.archive(out,target)


if __name__=='__main__':
    main()
