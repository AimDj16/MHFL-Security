"""Matched archived classifier outcomes. No models, training or raw data."""
import hashlib,json,sys
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import rolex_b1 as b
from severity import require,digest
from convergence import write
import csv,io

B1='09ac92579fc6dfccdcb99ce656b07be3046da0e175dfbc0d1a970f92b17755b1'
INPUTS={
    'PC02-be1ebb0f2200.zip': ('0de3982a8de6cec745ac64b11a90c232f3cd664e70c5d8ae56f40426fa6be6d2', 'HSM', 'FedRolex') ,
    'PC04-260bebc12acf.zip': ('dab4c1e91c2013fdfb6505a12275036204351c6ee9ad468934798d1c3505dd46', 'HM', 'FedRolex') ,
    'PC05-211f3f76b364.zip': ('a9bfae3a78f7210c132e59ecc02d5f4c220828f0078c6ae51df3ee661c39bfd1', 'HM', 'HeteroFL') ,
    'PC06-1d1ad40a3f0b.zip': ('a215d358bbbb09f26b027cbec0b27eaf87aad7bf09155820b48cc105622898f4', 'HSM', 'HeteroFL') ,
    'PC07-5635a0ff8281.zip': ('80c9f27670511fefc443c31da03e99b441c548cb49a8cca205cb21b75b596ec4', 'HM', 'ClusterFedAvg') ,
    'PC08-774d57a3fa40.zip': ('598488db02a88032139d07d19f74d3d8d213c2412f5ef9837102a198d76b1c95', 'HSM', 'ClusterFedAvg') ,
}


def find(folder,name,pin):
    for p in folder.rglob(name):
        if p.is_file() and digest(p)==pin:
            return p
    raise ValueError(f'Missing verified {name} under {folder}')


def outcomes(z,mode,method):
    result={}
    for v in csv.DictReader(io.StringIO(z.read('per_class.csv').decode('utf-8-sig'))):
        if v['scope']!='primary': continue
        require(v['mode']==mode and v['method']==method,'Unexpected outcome')
        k=(v['dataset'],int(v['seed']),int(v['width']),int(v['class_id']))
        a=result.setdefault(k,{})
        r=int(v['round'])
        require(r not in a,'Duplicate round')
        tp,fp,fn=(int(v[j]) for j in ('tp','fp','fn'))
        require(tp+fn==int(v['support']) and tp+fn>0,'Class support')
        a[r]=(tp+fp==0,tp/(tp+fn),2*tp/max(1,2*tp+fp+fn))
    require(len(result)==120 and all(set(v)==set(range(193)) for v in result.values()),'Incomplete history')
    return result


def rank(x):
    a=np.asarray(x)
    return np.array([(a<t).sum()+((a==t).sum()+1)/2 for t in a])


def rho(x,y):
    a,c=rank(x),rank(y)
    return None if not np.ptp(a) or not np.ptp(c) else float(np.corrcoef(a,c)[0,1])


def analyse(folder,b1,out):
    require(digest(b1)==B1,'Wrong B1 archive')
    with ZipFile(b1) as z:
        require(json.loads(z.read('audit.json'))['sha256']['HSM']==b.PARENT['HSM'],'B1 provenance')
        support={(v['dataset'],int(v['seed']),int(v['width']),int(v['class_id'])):v
                 for v in csv.DictReader(io.StringIO(z.read('by_class.csv').decode()))}
    require(len(support)==120,'Support grid')
    tables={}
    for name,(pin,mode,method) in INPUTS.items():
        path=find(folder,name,pin)
        with ZipFile(path) as z:
            run=json.loads(z.read('run.json'))
            require(run['commit']==b.REV and run['partition_sha256']==b.PINS and run['method']==method
                and run['mode']==mode and run['full_participation'] and not run['reserved_test_accessed']
                and run['seeds']==[42,211] and run['clients']==30 and run['rounds']==192
                and run['workstation']==name[:4] and run['split_seed']==6001,'Protocol drift')
            tab=outcomes(z,mode,method)
            require(tab.keys()==support.keys(),'Unmatched classes')
            tables[mode,method]=tab
    details,summary=[],[]
    for d in b.SIZES:
        for seed in (42,211):
            for w,tier in zip(b.WIDTH,b.NAMES):
                for win in (32,64):
                    for method in ('FedRolex','HeteroFL','ClusterFedAvg'):
                        tag=dict(dataset=d,seed=seed,capacity=tier,window=win,method=method)
                        group=[]
                        for c in range(10):
                            k=d,seed,w,c
                            v=support[k]
                            row=dict(**tag,class_id=c,examples=int(v['examples']),support=int(v['supported_clients']))
                            for mode in ('HM','HSM'):
                                series=np.array([tables[mode,method][k][r] for r in range(193-win,193)])
                                row[mode+'_omitted']=int(series[:,0].sum())
                                row[mode+'_recall']=100*series[:,1].mean()
                                row[mode+'_f1']=100*series[:,2].mean()
                            row['loss_pp']=row['HM_f1']-row['HSM_f1']
                            if method=='FedRolex':
                                require(row['HSM_omitted']==int(v[f'omitted{win}']) and
                                    abs(row['HSM_f1']-100*float(v[f'f1_{win}']))<1e-8,'B1 mismatch')
                            details.append(row)
                            group.append(row)
                        def take(key):return [g[key] for g in group]
                        summary.append(dict(**tag,HM_f1=np.mean(take('HM_f1')),HSM_f1=np.mean(take('HSM_f1')),
                            loss_pp=np.mean(take('loss_pp')),HM_omissions=sum(take('HM_omitted')),
                            HSM_omissions=sum(take('HSM_omitted')),
                            rho_examples_omitted=rho(take('examples'),take('HSM_omitted')),
                            rho_examples_recall=rho(take('examples'),take('HSM_recall')),
                            rho_examples_loss=rho(take('examples'),take('loss_pp')),
                            rho_clients_omitted=rho(take('support'),take('HSM_omitted'))))
    require(len(summary)==72 and len(details)==720,'B3 matrix')
    write(out/'by_class.csv',details)
    write(out/'summary.csv',summary)
    paired=[]
    for i in range(0,len(summary),3):
        role=summary[i]
        keys=('dataset','seed','capacity','window')
        for other in summary[i+1:i+3]:
            require(all(other[k]==role[k] for k in keys),'Pairing')
            paired.append(dict(**{k:role[k] for k in keys},control=other['method'],
                hm_gap_pp=role['HM_f1']-other['HM_f1'],hsm_gap_pp=role['HSM_f1']-other['HSM_f1'],
                extra_loss_pp=role['loss_pp']-other['loss_pp'],
                extra_omissions=role['HSM_omissions']-other['HSM_omissions']))
    write(out/'paired.csv',paired)
    print('PASS B3',out,flush=True)


if __name__=='__main__':
    out=Path(sys.argv[3])
    out.mkdir()
    analyse(Path(sys.argv[1]),Path(sys.argv[2]),out)
