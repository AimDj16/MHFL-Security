"""Stage B.2: read-only input replay and new client-fitted tabular evidence."""
import argparse
import json
import platform
import sys
import zipfile
from pathlib import Path

import numpy as np

import e60b_split as b
from e60d1 import digest, require, write, git
a = b.a
BPIN = "22ae922bc3b986caf6a3704ab79e5bfc1cbc0d5df6b5483e34b7f457fc2a2acb"
TON = "raw/ton-iot/network-subset-v1/train_test_network.csv"
META = "splits/ton-iot/hpa-v1/preprocessing_manifest.json"
FIVE = "raw/5g-nidd/encoded-v1/Encoded.csv"
VERSIONS = {"ton-iot":"hpa-v1-r0-n5-float32-v1",
            "5g-nidd":"balanced-1301-drop-seq-tcp-n5-float32-v1"}


def read(path):
    return json.loads(path.read_bytes())


def locate(roots, relative, pin):
    for root in roots:
        path = root / relative
        if path.is_file() and digest(path)==pin:
            print("Verified",path,flush=True)
            return path
    raise ValueError("Missing or checksum mismatch: "+relative+" under "+str(roots))


def extract(path,ids,labels,names,label,mapping,n,chunk,cats=()):
    """Stream canonical CSV, selecting only approved source positions."""
    import pandas as pd
    require(ids.min()>=0 and ids.max()<n and len(np.unique(ids))==len(ids),"Source IDs")
    pos=np.full(n,-1,dtype=np.int64)
    pos[ids]=np.arange(len(ids))
    x=np.empty((len(ids),len(names)),dtype=np.float64)
    categorical={c:np.empty(len(ids),object) for c in cats}
    options={"low_memory":False} if cats else {}
    offset=seen=0
    with pd.read_csv(path,usecols=[*names,*cats,label],chunksize=chunk,**options) as reader:
        for frame in reader:
            ix=pos[offset:offset+len(frame)]
            offset+=len(frame)
            rows=frame.iloc[np.flatnonzero(ix>=0)]
            dest=ix[ix>=0]
            seen+=len(dest)
            if not len(dest):
                continue
            require(np.array_equal(rows[label].map(mapping).to_numpy(),labels[dest]),"Label replay")
            values=rows[list(names)]
            if not cats:
                values=values.apply(pd.to_numeric,errors="raise")
            x[dest]=values.to_numpy(dtype=np.float64)
            for c in cats:
                categorical[c][dest]=rows[c].astype(str).to_numpy()
    require(offset==n and seen==len(ids) and not np.isinf(x).any(),"Source coverage")
    return x,categorical


def encode(cats,idx):
    """Learn category levels only from client rows. Last position is unknown."""
    import pandas as pd
    vocab={}
    codes=[]
    offset=0
    for name,values in cats.items():
        levels=sorted(set(values[idx]))
        vocab[name]=levels
        v=pd.Index(levels).get_indexer(values)
        v[v<0]=len(levels)
        codes.append(v+offset)
        offset+=len(levels)+1
    return vocab,np.column_stack(codes),offset


def n5(x,idx,names,policy,impute):
    from datahub.qualification.normalisation import fit_normalisation
    fit=x[idx]
    med=None
    if impute:
        med=np.nanmedian(fit,axis=0)
        require(np.isfinite(med).all(),"Missing client median")
        r,c=np.where(np.isnan(fit))
        fit[r,c]=med[c]
    require(np.isfinite(fit).all(),"Nonfinite fit")
    params=fit_normalisation(fit,names,"N5",feature_policy=policy)
    require(params.fitting_observations==len(idx),"N5 fit count")
    return med,params


def apply(x,names,params,med,mask):
    from datahub.qualification.normalisation import transform
    x=x.copy()
    if med is not None:
        r,c=np.where(np.isnan(x))
        x[r,c]=np.asarray(med)[c]
    z=transform(x,names,params,precision="float32")
    z[:,mask]=0
    return z


def ton_columns(meta,cfg):
    """Pair the CSV headers with their frozen numerical coordinates in order."""
    raw=tuple(meta["numerical_preprocessing"]["retained_features"])
    encoded=tuple(cfg["numerical_columns"])
    layout=meta["encoded_representation"]["layout"]
    require(len(raw)==len(set(raw))==16 and len(layout)==909
            and cfg["identity_range"]==[16,909],"ToN dimensions")
    require(encoded==tuple("num::"+c for c in raw),"ToN N5 column order")
    for source,name,entry in zip(raw,encoded,layout[:16],strict=True):
        require(entry["kind"]=="numerical" and entry["source_feature"]==source
                and entry["encoded_name"]==name,"ToN layout mismatch: "+source)
    return raw,encoded


def setup(name,cache,paths,repo,ids,y,idx):
    from datahub.qualification.feature_policy import FeaturePolicy
    from datahub.qualification.normalisation import NormalisationParameters as Params
    if name=="ton-iot":
        from datahub.preparation import ton_iot as t
        meta=read(paths[META])
        cfg=read(cache/"N5-parameters.json")
        raw,names=ton_columns(meta,cfg)
        cat=meta["categorical_preprocessing"]
        fields=sorted(cat["vocabularies"],key=lambda c:cat["encoded_offsets"][c]["start"])
        x,cats=extract(paths[TON],ids,y,raw,"type",t.LABEL_TO_INDEX,t.EXPECTED_ROWS,t.CHUNK_SIZE,fields)
        old=Params(candidate="N5",columns=names,fitting_scope="selected_train",
                   fitting_observations=cfg["fitting_observations"],
                   **{k:tuple(cfg[k]) for k in ("operations","centres","scales","log_references","exponents")})
        import pandas as pd
        legacy=[]
        for key in fields:
            levels=cat["vocabularies"][key]
            v=pd.Index(levels).get_indexer(cats[key])
            v[v<0]=len(levels)
            legacy.append(v+cat["encoded_offsets"][key]["start"])
        vocab,codes,width=encode(cats,idx)
        return x,names,FeaturePolicy(columns=names),old,None,[],np.column_stack(legacy),codes,width,vocab
    from datahub.adapters.tabular import five_g_nidd as g, five_g_nidd_n5 as adapter
    cfg=read(cache/"preprocessing.json")
    old=Params(**{k:tuple(v) if isinstance(v,list) else v for k,v in cfg["N5"].items()})
    names=old.columns
    policy=read(repo/"datasets/5g-nidd/configs/normalisation-feature-policy-r0-v1.json")["feature_policy"]
    require(tuple(policy["columns"])==names,"5G feature policy")
    fp=FeaturePolicy(columns=names,bounded_detection=policy["bounded_detection"],
                     **{k:frozenset(policy[k]) for k in ("preserve_always","preserve_feature_aware","logarithmic_features")})
    x,_=extract(paths[FIVE],ids,y,names,"Attack Type",g.LABEL_MAPPING,g.SOURCE_ROWS,50000)
    return x,names,fp,old,cfg["medians"],[names.index(k) for k in adapter.MASK],None,None,0,{}


def overlaps(keys,roles):
    order=np.argsort(keys,kind="stable")
    k=keys[order]
    starts=np.r_[0,1+np.flatnonzero(k[1:]!=k[:-1])]
    r=roles[order]
    return int((np.minimum.reduceat(r,starts)!=np.maximum.reduceat(r,starts)).sum())


def process(name,root,paths,repo,za,zb,out):
    cache=root/"processed"/name/VERSIONS[name]
    train,dev=a.load(name,root)
    parts,_=b.membership(za,name,train,dev)
    idx=parts[0]
    for seed in b.SEEDS:
        for skew in (False,True):
            owner=b.allocate(train[1][idx].astype("i8"),seed,a.SIZES[name][3],skew)[0]
            tag="skew" if skew else "IID"
            require(b.sha(owner.tobytes())==json.loads(zb.read(f"{name}/{seed}-{tag}.json"))["owner_sha256"],"Ownership drift")
    ids=np.concatenate([train[2],dev[2]])
    y=np.concatenate([train[1],dev[1]])
    x,names,policy,old,oldmed,mask,legacy,codes,width,vocab=setup(name,cache,paths,repo,ids,y,idx)
    n=len(train[1])
    require(old.fitting_observations==n,"Old fit scope")
    for offset,part in [(0,train),(n,dev)]:
        for start in range(0,len(part[1]),4096):
            expected=part[0][start:start+4096]
            sl=slice(offset+start,offset+start+len(expected))
            prior=apply(x[sl],names,old,oldmed,mask)
            require(np.array_equal(prior,expected[:,:len(names)]),"Historical N5 replay")
            if legacy is not None:
                require(np.all(expected[np.arange(len(expected))[:,None],legacy[sl]]==1)
                        and np.all(expected[:,16:].sum(1)==legacy.shape[1]),"Historical categorical replay")
    print(name,"source IDs, labels and old features PASS",flush=True)
    med,params=n5(x,idx,names,policy,oldmed is not None)
    dest=out/name
    dest.mkdir()
    write(dest/"fit.json",dict(N5=params.to_dict(),medians=None if med is None else med.tolist(),
          masked_positions=mask,vocabularies=vocab,categorical_order=list(vocab),
          client_index_sha256=b.sha(idx.tobytes()),unknown="last in each block"))
    roles=np.empty(len(ids),dtype=np.int8)
    keys=np.empty(len(ids),dtype="V32")
    for j,ix in enumerate([*parts,np.arange(n,len(ids))]):
        roles[ix]=j
    for offset,part,label in [(0,train,"train"),(n,dev,"development")]:
        path=dest/(label+"_features.npy")
        arr=np.lib.format.open_memmap(path,mode="w+",dtype="<f4",shape=(len(part[1]),len(names)+width))
        for start in range(0,len(arr),4096):
            target=arr[start:start+4096]
            sl=slice(offset+start,offset+start+len(target))
            target.fill(0)
            target[:,:len(names)]=apply(x[sl],names,params,med,mask)
            if codes is not None:
                target[np.arange(len(target))[:,None],len(names)+codes[sl]]=1
            keys[sl]=a.fingerprints(target)
        arr.flush()
        del target,arr
        disk=np.load(path,mmap_mode="r",allow_pickle=False)
        require(np.array_equal(a.fingerprints(disk),keys[offset:offset+len(disk)]),"Readback")
        del disk
        for field,value in [("source_ids",part[2]),("labels",part[1])]:
            np.save(dest/(label+"_"+field+".npy"),value,allow_pickle=False)
    crossing=overlaps(keys,roles)
    _,groups=np.unique(keys,return_inverse=True)
    np.save(dest/"groups_train_then_development.npy",groups.reshape(-1).astype("<i8"),allow_pickle=False)
    result=dict(dataset=name,fit_rows=len(idx),historical_width=train[0].shape[1],new_width=len(names)+width,
                cross_role_groups=crossing,ownership_checks=4,source_replay=True,
                status="REVIEW" if crossing or len(names)+width!=train[0].shape[1] else "PASS")
    print(result,flush=True)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","root","stage_a","stage_b","out"):
        parser.add_argument("--"+name,required=True,type=Path)
    parser.add_argument("--extra",type=Path,action="append",default=[])
    args=parser.parse_args()
    repo,root,out=[p.resolve() for p in (args.repo,args.root,args.out)]
    code=Path(__file__).resolve().parents[2]
    roots=[root,*[p.resolve() for p in args.extra]]
    require(git(repo,"rev-parse","HEAD")==a.HUB,"Wrong DataHub revision")
    for directory in (repo,code):
        require(not git(directory,"status","--porcelain","--untracked-files=no"),"Modified checkout")
    require(not any(out.is_relative_to(p) for p in [repo,code,*roots,args.stage_a.with_suffix(""),args.stage_b.with_suffix("")]),"Output overlaps source")
    require(not any(Path(str(out)+s).exists() for s in ("",".zip",".zip.sha256")),"Destination exists")
    require(digest(args.stage_a)==b.PIN and digest(args.stage_b)==BPIN,"Stage A/B SHA256")
    sys.path.insert(0,str(repo/"src"))
    from datahub.preparation import ton_iot as t
    import pandas as pd
    cache=root/"processed/5g-nidd"/VERSIONS["5g-nidd"]
    manifest=cache/"manifest.json"
    require(digest(manifest)==a.PINS["5g-nidd"] and
            digest(cache/"provenance.json")==read(manifest)["provenance.json"],"5G provenance")
    pins={TON:t.SOURCE_SHA256,META:t.PREPROCESSING_SHA256,FIVE:read(cache/"provenance.json")["source"]}
    paths={p:locate(roots,p,h) for p,h in pins.items()}
    with zipfile.ZipFile(args.stage_a) as za, zipfile.ZipFile(args.stage_b) as zb:
        prior=b.verify_source(za)
        info=json.loads(zb.read("run.json"))
        require(info["allocation_pass"] and info["source_sha256"]==b.PIN and
                info["numpy"]==prior["numpy"]==np.__version__ and
                info["python"]==platform.python_version(),"Stage B provenance")
        out.mkdir(parents=True,exist_ok=False)
        results=[]
        for name in VERSIONS:
            print("Starting",name,flush=True)
            results.append(process(name,root,paths,repo,za,zb,out))
    require(all(digest(paths[p])==h for p,h in pins.items()),"Upstream changed")
    require(digest(args.stage_a)==b.PIN and digest(args.stage_b)==BPIN,"Archives changed")
    write(out/"run.json",dict(commit=git(code,"rev-parse","HEAD"),datahub=a.HUB,
          source_sha256=pins,stage_a=b.PIN,stage_b=BPIN,python=platform.python_version(),
          numpy=np.__version__,pandas=pd.__version__,reports=results,training=False,
          raw_csv_streamed=True,reserved_test_evaluated=False,
          scope="Frozen input fields and upstream encodings. Client-only fitted downstream transforms."))
    a.archive(out)
    if any(r["status"]!="PASS" for r in results):
        raise SystemExit("REVIEW: inspect new dimensions or role collisions before use.")
    print("PASS client-fitted downstream transformations. No training performed.")


if __name__=="__main__":
    main()
