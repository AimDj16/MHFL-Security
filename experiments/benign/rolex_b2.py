"""Compare last-trained and next-dispatched views of the SAME post-aggregation parent."""
import argparse,io,json,platform,tempfile,sys
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import torch
import night192 as n
from night192 import f,p,check
import rolex_b1 as b
import rolex_b3 as comparison

ROUNDS=range(129,193)
BASE=Path(__file__).resolve().parent


def evaluate_pair(saved,r,models,data):
    x,cal,dev,truth,flags=data
    row=json.loads(str(saved['record']))
    check((row['round'],row['dispatch'],row['evaluation_phase'])==(r,r-1,r%64),'Phase metadata drift')
    parent={k[4:]:v for k,v in saved.items() if k.startswith('s16.')}
    check(sum(t.size for t in parent.values())==269722,'Parent size')
    before=n.signature(parent)
    output={'round':r,'parent':before}
    for name,phase in [('next',r),('last',r-1)]:
        views,_=n.dispatch({16:parent},[4,8,16],'FedRolex',phase)
        for w,net in models.items():
            metrics,pred,z=n.evaluate(net,views[w],x,cal,dev,truth,flags)
            if name=='next':
                check(np.array_equal(pred,saved[f'prediction{w}']),f'Prediction mismatch {r}/{w}')
                for key,v in net.named_buffers():
                    check(np.array_equal(v.detach().cpu().numpy(),saved[f'bn{w}.{key}']),f'BN mismatch {r}/{w}')
                check((f'logits{w}' in saved)==(r%16==0),'Logit schedule')
                if r%16==0:
                    check(np.array_equal(z,saved[f'logits{w}']),f'Logits mismatch {r}/{w}')
                for scope in n.SCOPES:
                    check(np.array_equal(metrics[scope]['confusion'],row['models'][str(w)][scope]['confusion']),
                          'Archived confusion mismatch')
            output[f'{name}{w}']=pred.astype(np.uint8)
    check(n.signature(parent)==before,'Parent changed')
    return output


def score(pred,y):
    check(pred.shape==y.shape and np.all(pred<10),'Prediction range')
    cm=np.bincount(y.astype(int)*10+pred,minlength=100).reshape(10,10)
    result=f.scores(cm)
    return result['macro_f1']*100,result['accuracy']*100,cm.sum(0)==0,result['per_class']['f1']*100


def compare(block,tag,truth,flags,rows,classes):
    r=int(block['round'])
    for w,tier in zip(b.WIDTH,b.NAMES):
        for scope,mask in [('primary',np.ones(len(flags),bool)),('without_flags',~flags)]:
            last,nxt=(block[f'{k}{w}'][mask] for k in ('last','next'))
            a,acc,miss,cls=score(last,truth[mask])
            v,vc,vm,cf=score(nxt,truth[mask])
            key=dict(**tag,capacity=tier,scope=scope,round=r,last_phase=(r-1)%64,next_phase=r%64)
            rows.append(dict(**key,last_f1=a,next_f1=v,delta_pp=a-v,last_accuracy=acc,next_accuracy=vc,
                       disagreement_pct=100*np.mean(last!=nxt),last_missing=miss.sum(),next_missing=vm.sum()))
            for c in range(10):
                classes.append(dict(**key,class_id=c,last_f1=cls[c],next_f1=cf[c],delta_pp=cls[c]-cf[c],
                                    last_missing=int(miss[c]),next_missing=int(vm[c])))


def summarise(rows):
    result=[]
    for d in b.SIZES:
        for seed in (42,211):
            for tier in b.NAMES:
                for scope in n.SCOPES:
                    group=[v for v in rows if (v['dataset'],v['seed'],v['capacity'],v['scope'])==(d,seed,tier,scope)]
                    check([v['round'] for v in group]==list(ROUNDS),'Incomplete B2')
                    for win in (32,64):
                        def vals(k):return np.array([v[k] for v in group[-win:]])
                        delta=vals('delta_pp')
                        result.append(dict(dataset=d,seed=seed,mode=group[0]['mode'],capacity=tier,scope=scope,
                            window=win,last_f1=vals('last_f1').mean(),next_f1=vals('next_f1').mean(),
                            delta_pp=delta.mean(),abs_delta_pp=np.abs(delta).mean(),
                            disagreement_pct=vals('disagreement_pct').mean(),
                            last_omissions=vals('last_missing').sum(),next_omissions=vals('next_missing').sum()))
    return result


def audit(args,source,mode,folder,doc):
    pin=b.PARENT[mode]
    check(n.digest(source)==pin==Path(str(source)+'.sha256').read_text().strip().lower(),'Source mismatch')
    out=args.results/f'Rolex-B2-v1-PC02-{mode}'
    target=out.with_suffix('.zip')
    if target.exists():
        check((out/'complete.json').is_file(),'Missing B2 directory')
        n.archive(out,target)
        return
    out.mkdir(exist_ok=True)
    rows,classes=[],[]
    with ZipFile(source) as z,tempfile.TemporaryDirectory(dir=args.results) as tmp:
        n.verify(z)
        run=json.loads(z.read('run.json'))
        runtime=dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
            cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),gpu=torch.cuda.get_device_name(),
            fedagghub=f.fedagghub.__version__,partition_sha256=n.PINS,rounds=192,commit=b.REV,
            method='FedRolex',mode=mode,reserved_test_accessed=False,workstation='PC02' if mode=='HSM' else 'PC04')
        for k,val in runtime.items():check(run[k]==val,'Runtime mismatch '+k)
        n.immutable(out/'run.json',dict(source_sha256=pin,source_runtime=runtime,executor=platform.node(),
            revision=f.git(BASE,'rev-parse','HEAD'),training_performed=False,reserved_test_accessed=False))
        args.out=Path(tmp)
        for d in n.DATASETS:
            cpu,marks=n.prepare(args,folder,doc,d,None)
            check(n.digest(args.out/(d+'-partition.json'))==n.PINS[d],'Partition')
            x,dev=(torch.tensor(cpu[i],device='cuda') for i in (0,2))
            truth,flags=cpu[3:]
            for seed in n.SEEDS:
                name=f'{d}-{seed}-{mode}-FedRolex-mixed'
                mark,_,_=n.ownership(d,seed,mode,cpu[1],marks[seed],0)
                check(n.encode(mark)==n.encode(json.loads(z.read(name+'/allocation.json'))),'Allocation drift')
                cal=torch.as_tensor(mark['calibration_positions'],device=x.device)
                models={w:p.network(seed,x.device,w) for w in b.WIDTH}
                case=out/name
                case.mkdir(exist_ok=True)
                for r in ROUNDS:
                    path=case/f'paired-{r:03}.npz'
                    if not path.exists():
                        saved=n.load(io.BytesIO(z.read(f'{name}/round-{r:03}.npz')))
                        pair=evaluate_pair(saved,r,models,(x,cal,dev,truth,flags))
                        n.store(path,pair)
                    pair=n.load(path)
                    check(int(pair['round'])==r,'Resume drift')
                    compare(pair,dict(dataset=d,seed=seed,mode=mode),truth,flags,rows,classes)
                    if r%8==0: print('Verified',name,r-128,'/64',flush=True)
            del x,dev,cpu
        n.verify_partitions(args.out)
    summary=summarise(rows)
    check(len(rows)==1536 and len(classes)==15360 and n.digest(source)==pin,'B2 coverage')
    for key,table in [('rounds',rows),('classes',classes),('summary',summary)]:n.write(out/(key+'.csv'),table)
    n.immutable(out/'complete.json',dict(parents=256,paired_views=768,source_unchanged=True,
        large_prediction_differences=sum(v['disagreement_pct']>0 for v in rows if v['scope']=='primary' and v['capacity']=='Large')))
    n.archive(out,target)


def main():
    ap=argparse.ArgumentParser()
    for field in ('root','repo','results'):ap.add_argument('--'+field,type=Path,required=True)
    args=ap.parse_args()
    check(n.identity()=='PC02','PC02 only')
    check(f.git(args.repo,'rev-parse','HEAD')==f.DH and not f.git(args.repo,'status','--porcelain'),'DataHub drift')
    f.bind(args.repo)
    f.c7.base.configure(True)
    folder,doc=f.handoff(args.root)
    audit(args,args.results/'Images192-v1-PC02.zip','HSM',folder,doc)
    for base in (args.results/'FedRolex-imports-v1',args.results,Path.home()/'OneDrive - UWE Bristol'/'MHFL-Transfer'/'FedRolex-192-v1'/'parents'):
        path=base/'Images192-v1-PC04.zip'
        if path.is_file() and Path(str(path)+'.sha256').is_file():
            audit(args,path,'HM',folder,doc)
            break
    else:print('B2 HM PENDING: full PC04 archive unavailable. B3 includes both conditions.')


if __name__=='__main__':main()
