"""CPU-only classifier support audit. No training, raw data, or checkpoint deserialisation."""
import argparse,csv,hashlib,io,json,platform,sys,zipfile
from pathlib import Path
from datetime import datetime
import numpy as np
from image_hs import PINS
from severity import digest,require
from convergence import write

REV='435596148b115f3740ce124b27e3ec6df4dbf869'
PARENT={'HSM':'be1ebb0f2200ec94fdf2c77af1139042e4f063a1413ad9deac85de6996011e1b',
        'HM':'260bebc12acf9cf1c97f5ae1801ccfa033a14eee5ca6ebbfcd16eab2b1c5d409'}
WIDTH=(4,8,16)
NAMES=('Small','Medium','Large')
SIZES={'cifar10':1350,'fashion-mnist':1620}
HS = {
    ('cifar10',42):'6996b99ec35f54c004644a5048da8d462241f9936bd3790454c2e35a16490105',
    ('cifar10',211):'787f97d21f50b5d5a44403489a31733100e8e29062cc18798f67fb7784b84d49',
    ('fashion-mnist',42):'0cff8197dc28ec1720e8f2d8b80bded8d04bded1b3d28d1739395abeaba2e1d4',
    ('fashion-mnist',211):'7d676f9a0db2b3bb60f1a93a981f9238e9c9008401307d4b5b247edca6f91a16',
}


def columns(w,t):
    # Classifier reads the final Option A residual output.
    return [(t+i)%16+b for b in (0,16) for i in range(w)]+[32+(t+i)%32 for i in range(2*w)]


def groups():
    members=np.zeros((64,3,64),bool)
    for t in range(64):
        for j,w in enumerate(WIDTH):
            members[t,j,columns(w,t)]=True
            require(members[t,j].sum()==4*w,'Duplicate column')
    require(np.array_equal(members[:32],members[32:]),'Head period')
    require(np.all(members[:,0]<=members[:,1]) and members[:,2].all(),'Nesting')
    for j,w in enumerate(WIDTH):
        require(np.all(members[:,j].sum(0)==4*w),'Unequal exposure')
    return members


def validate(mark,d,seed,mode):
    size=SIZES[d]
    counts=np.asarray(mark['counts'])
    owner=np.asarray(mark['owner'])
    widths=np.asarray(mark['widths'])
    strata=np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))
    require(mark['partition_sha256']==PINS[d] and np.array_equal(widths,np.array(WIDTH)[strata])
            and np.array_equal(mark['matching_strata'],strata),'Partition or capacity drift')
    require(owner.shape==(30*size,) and np.array_equal(np.bincount(owner),np.full(30,size)),'Ownership')
    require(counts.shape==(30,10) and counts.dtype.kind in 'iu' and (counts>=0).all()
        and (counts.sum(1)==size).all() and (counts.sum(0)==size*3).all(),'Class totals')
    if mode=='HSM':
        # Match the original image_hs.skew serialisation on every platform.
        actual=hashlib.sha256(owner.astype('<i4').tobytes()).hexdigest()
        require(mark['alpha']==.1,f'{d} {seed}: wrong alpha')
        require(actual==HS[d,seed]==mark['allocation'],
                f"{d} {seed}: HS fingerprint expected={HS[d,seed]} stored={mark['allocation']} computed={actual}")
        print('PASS HSM fingerprint',d,seed,actual)
        pooled=np.stack([counts[widths==w].sum(0) for w in WIDTH])
        require(np.array_equal(pooled,mark['stratum_counts']),'Tier totals')
    else:
        require((counts==size//10).all(),'HM imbalance')
    return counts,widths


def outcomes(z,mode):
    result={}
    for v in csv.DictReader(io.StringIO(z.read('per_class.csv').decode('utf-8-sig'))):
        if v['scope']!='primary': continue
        require(v['mode']==mode and v['method']=='FedRolex','Unexpected outcome')
        k=(v['dataset'],int(v['seed']),int(v['width']),int(v['class_id']))
        a=result.setdefault(k,{})
        r=int(v['round'])
        require(r not in a,'Duplicate round')
        tp,fp,fn=(int(v[j]) for j in ('tp','fp','fn'))
        require(tp+fn==int(v['support']) and tp+fn>0,'Class support')
        a[r]=(tp+fp==0,tp/(tp+fn),2*tp/max(1,2*tp+fp+fn))
    require(len(result)==120 and all(set(v)==set(range(193)) for v in result.values()),'Incomplete history')
    return result


def analyse(mode,d,seed,counts,widths,history,m,rows):
    tag=dict(mode=mode,dataset=d,seed=seed)
    support=np.stack([(counts[widths==w]>0).sum(0) for w in WIDTH])
    for i in range(30):
        for c in range(10):
            rows['clients'].append(dict(**tag,client=i,width=widths[i],class_id=c,examples=counts[i,c]))
    # Three nested contributor sets for weights and one for biases.
    denom=m.sum(1)*10
    mass=(m*10/denom[:,None,:]).mean(axis=(0,2))
    np.testing.assert_allclose(mass,[1/12,5/24,17/24])
    for j,w in enumerate(WIDTH):
        subset=counts[widths==w]
        no=10-support[j]
        summary=dict(**tag,capacity=NAMES[j],clients_missing_any=int((subset==0).any(1).sum()),
            absent_classes=int((support[j]==0).sum()),min_support=int(support[j].min()),
            mean_support=float(support[j].mean()),unsupported_pct=int(no.sum()),
            weight_share_pct=100*mass[j],bias_share_pct=100/3)
        rows['summary'].append(summary)
        print(mode,d,seed,NAMES[j], 'absent',summary['absent_classes'],'min',summary['min_support'],
              'mean',summary['mean_support'],'unsupported %',summary['unsupported_pct'])
        for c in range(10):
            v=dict(**tag,capacity=NAMES[j],width=w,class_id=c,examples=subset[:,c].sum(),
                supported_clients=support[j,c],unsupported_clients=no[c],
                weight_contributions=192*10*4*w,unsupported_weight_contributions=192*no[c]*4*w,
                bias_contributions=192*10,unsupported_bias_contributions=192*no[c],
                unsupported_weight_mass_pct=10*mass[j]*no[c])
            for win in (32,64):
                arr=np.asarray([history[d,seed,w,c][r] for r in range(193-win,193)])
                v.update({f'omitted{win}':int(arr[:,0].sum()),f'recall{win}':arr[:,1].mean(),
                          f'f1_{win}':arr[:,2].mean()})
            rows['by_class'].append(v)
    for c in range(10):
        total=0
        for j,group in enumerate(('S+M+L','M+L','L')):
            n=(3-j)*10
            cols=(denom==n).sum(axis=1)
            require((cols==(16,16,32)[j]).all(),'Column membership')
            positive=int(support[j:,c].sum())
            total+=int(cols[0])*(n-positive)/n
            rows['contributors'].append(dict(**tag,class_id=c,field='weight',tiers=group,
                columns_per_round=int(cols[0]),contributors=n,with_examples=positive,
                without_examples=n-positive,unsupported_pct=100*(n-positive)/n,
                zero_support_coordinate_rounds=192*int(cols[0]) if positive==0 else 0))
        positive=int(support[:,c].sum())
        rows['contributors'].append(dict(**tag,class_id=c,field='bias',tiers='S+M+L',
            columns_per_round=1,contributors=30,with_examples=positive,without_examples=30-positive,
            unsupported_pct=100*(30-positive)/30,zero_support_coordinate_rounds=0))
        require(abs(total/64-mass@(10-support[:,c])/10)<1e-10,'Mass mismatch')
        rows['head'].append(dict(**tag,class_id=c,supported_clients=positive,
            weight_mass_without_examples_pct=100*total/64,bias_mass_without_examples_pct=100*(30-positive)/30))


def run(path,mode,rows,m):
    pin=PARENT[mode]
    require(digest(path)==pin==Path(str(path)+'.sha256').read_text().strip().lower(),'Source mismatch')
    with zipfile.ZipFile(path) as z:
        run=json.loads(z.read('run.json'))
        require(run['commit']==REV and run['method']=='FedRolex' and run['mode']==mode
            and run['rounds']==192 and run['clients']==30 and run['full_participation']
            and not run['reserved_test_accessed'] and run['partition_sha256']==PINS,'Configuration')
        hist=outcomes(z,mode)
        for d in SIZES:
            for seed in (42,211):
                key=f'{d}-{seed}-{mode}-FedRolex-mixed/allocation.json'
                counts,widths=validate(json.loads(z.read(key)),d,seed,mode)
                analyse(mode,d,seed,counts,widths,hist,m,rows)
    require(digest(path)==pin,'Archive changed during audit')


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--results',type=Path,default=Path.home()/'MHFL-results')
    args=ap.parse_args()
    root=args.results
    m=groups()
    rows={k:[] for k in ('summary','clients','by_class','contributors','head','rotation')}
    for t in range(64):
        for col in range(64):
            rows['rotation'].append(dict(phase=t,training_rounds=f'{t+1},{t+65},{t+129}',column=col,
                small=int(m[t,0,col]),medium=int(m[t,1,col]),large=1,clients=int(m[t,:,col].sum())*10))
    sources={'HSM':root/'Images192-v1-PC02.zip'}
    run(sources['HSM'],'HSM',rows,m)
    for folder in (root/'FedRolex-imports-v1',root,Path.home()/'OneDrive - UWE Bristol'/'MHFL-Transfer'/'FedRolex-192-v1'/'parents'):
        path=folder/'Images192-v1-PC04.zip'
        if path.is_file() and Path(str(path)+'.sha256').is_file():
            sources['HM']=path
            run(path,'HM',rows,m)
            break
    if 'HM' not in sources: print('HM PENDING. No simulated allocation substituted.')
    out=root/('Rolex-B1-PC02-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    out.mkdir()
    for name,table in rows.items(): write(out/(name+'.csv'),table)
    info=dict(sha256={mode:PARENT[mode] for mode in sources},training_revision=REV,script=digest(Path(__file__)),
        host=platform.node(),numpy=np.__version__,training_performed=False,reserved_test_accessed=False,
        counts={name:len(table) for name,table in rows.items()})
    (out/'audit.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    manifest={p.name:digest(p) for p in out.iterdir()}
    dest=out.with_suffix('.zip')
    with zipfile.ZipFile(dest,'x',compression=8) as z:
        for k in manifest:z.write(out/k,k)
        z.writestr('SHA256.json',json.dumps(manifest))
    with zipfile.ZipFile(dest) as z:
        require(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in manifest.items()),'Output failed')
    with Path(str(dest)+'.sha256').open('x',encoding='ascii') as stream:print(digest(dest),file=stream)
    print('PASS B1',dest,digest(dest))


if __name__=='__main__':main()
