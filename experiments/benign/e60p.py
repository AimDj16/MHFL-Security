"""E6.0-P. Read-only clean class-specific development audit. Python 3.10+, NumPy."""
import csv
import hashlib
import io
import json
import sys
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from e60o import PINS as EARLIER, HI, K, L, WIDTH, FIELDS, matrix, require, sha, table

PINS = {**EARLIER, "E60O-20261219-164649-904141.zip":
        "af702500f1b6fcd1c2481a38b7dbd79b4fccf6ecf9ad2d7784ce7b4918e4a314"}
WINDOWS = ((97,128),(225,256))
TIERS = ("small","medium","large")
TOL = 1e-12


def verify(root):
    for name, digest in PINS.items():
        require(sha(root/name)==digest, "Input checksum mismatch "+name)
        print("Verified",name,flush=True)


def development(hi, dataset):
    raw = hi.read("evidence/"+dataset+".npz")
    with np.load(io.BytesIO(raw),allow_pickle=False) as data:
        y, ids = data["truth"], data["source_ids"].reshape(-1)
    require(y.ndim==1 and y.dtype.kind in "iu" and len(y)==len(ids)>0 and
            np.unique(ids).size==len(ids),dataset+" development IDs or labels")
    if ids.dtype.kind in "fc":
        require(np.isfinite(ids).all(),dataset+" nonfinite IDs")
    return y.astype(np.int64),hashlib.sha256(raw).hexdigest()


def measures(cm):
    # Leading axis is round. Match homo_clean.scores, flag undefined precision separately.
    t, p = cm.sum(2), cm.sum(1)
    tp = cm.diagonal(axis1=1,axis2=2)
    fp, fn = p-tp,t-tp
    return dict(support=t,predicted=p,tp=tp,fp=fp,fn=fn,tn=cm.sum((1,2))[:,None]-t-fp,
                recall=tp/np.maximum(t,1),precision=tp/np.maximum(p,1),
                f1=2*tp/np.maximum(t+p,1),fnr=fn/np.maximum(t,1),
                fpr=fp/np.maximum(cm.sum((1,2))[:,None]-t,1))


def check_series(records, label, pred, y, n, key):
    prefix=key+" "+label+" "
    rows=[r["metrics"][label] for r in records]
    cm=np.asarray([r["confusion"] for r in rows])
    require(cm.shape==(257,n,n) and cm.dtype.kind in "iu" and np.all(cm>=0),
            prefix+"invalid confusion")
    for t, guesses in enumerate(pred):
        counts=np.bincount(n*y+guesses,minlength=n*n).reshape(n,n)
        require(np.array_equal(counts,cm[t]),prefix+"prediction drift round "+str(t))
    v=measures(cm.astype(np.int64))
    for field in ("support","tp","fp","fn","tn","precision","recall","f1","fnr","fpr"):
        stored=np.asarray([r["per_class"][field] for r in rows])
        require(stored.shape==v[field].shape and np.allclose(stored,v[field],rtol=0,atol=TOL),
                prefix+"class drift "+field)
    macro=v["f1"].mean(1)
    err=max(abs(macro-np.array([r["macro_f1"] for r in rows],float)))
    require(np.isfinite([r["macro_f1"] for r in rows]).all() and err<=TOL,prefix+"macro drift")
    return v,macro,err


def trajectory(z,row,ref,prior,y,names):
    key=row["experiment"]
    path="evidence/"+key+"/"
    n=len(names)
    with z.open(path+"rounds.jsonl") as f:
        records=[json.loads(line) for line in f]
    require([r["round"] for r in records]==list(range(257)),key+" round coverage")
    labels=("shared",) if row["method"]=="FedAvg" else TIERS
    order=labels+(("parent",) if row["method"] in ("HeteroFL","FedRolex") else ())
    require(all(set(r["metrics"])==set(order) for r in records),key+" model coverage")
    if ref.get("model_order"):
        require(tuple(ref["model_order"].split(","))==order,key+" model order")
    pred=np.load(io.BytesIO(z.read(path+"predictions.npy")),allow_pickle=False)
    require(pred.shape==(257,len(order),len(y)) and pred.dtype.kind in "iu"
            and pred.min()>=0 and pred.max()<n,key+" invalid predictions")
    meta={f:row[f] for f in ("experiment",*FIELDS)}
    scores=[]
    windows=[]
    max_err=0.
    for j,label in enumerate(order):
        v,macro,err=check_series(records,label,pred[:,j],y,n,key)
        max_err=max(max_err,err)
        if label=="parent":
            continue
        scores.append(macro)
        for start,end in WINDOWS:
            w=slice(start,end+1)
            for i,name in enumerate(names):
                rates={k:float(v[k][w,i].mean()) for k in ("recall","precision","f1","fnr","fpr")}
                windows.append(dict(meta,delivered=row["capacity"] if label=="shared" else label.title(),
                                    start=start,end=end,class_id=i,class_name=name,
                                    support=int(v["support"][0,i]),**rates,
                                    zero_pred_rounds=int((v["predicted"][w,i]==0).sum()),
                                    mean_predicted=float(v["predicted"][w,i].mean()),
                                    recall_sd_pp=100*v["recall"][w,i].std(),
                                    f1_sd_pp=100*v["f1"][w,i].std()))
    common=np.mean(scores,axis=0)
    require(np.allclose(common,[r["common_macro_f1"] for r in records],rtol=0,atol=TOL),
            key+" federation drift")
    for src,field,end in [(row,"mean256",256),(ref,"mean256",256),
                          (prior,"mean97_128",128),(prior,"mean225_256",256)]:
        require(abs(common[end-31:end+1].mean()-float(src[field]))<=TOL,key+" reference drift")
    return windows,dict(meta,models=len(order),delivered_models=len(labels),
                        matrices_checked=257*len(order),max_macro_error=max_err)


def audit(hi,k,old):
    index=table(k,"primary64.csv")
    require(len(index)==64 and len({r["experiment"] for r in index})==64 and
            {tuple(r[f] for f in FIELDS) for r in index}==set(matrix()),"Primary matrix")
    summaries={}
    for archive,count in ((hi,48),(k,16)):
        rows=table(archive,"summary.csv")
        require(len(rows)==count,"Summary count")
        for r in rows:
            require(r["experiment"] not in summaries,"Duplicate summary")
            summaries[r["experiment"]]=archive,r
    refs=table(old,"trajectories64.csv")
    prior={r["experiment"]:r for r in refs}
    require(len(refs)==len(prior)==64,"E60L coverage")
    data={d:development(hi,d) for d in WIDTH}
    classes={}
    windows,checks,support=[],[],[]
    for row in index:
        key,d=row["experiment"],row["dataset"]
        z,ref=summaries[key]
        require(row["archive"]==(HI if z is hi else "E60K") and
                (z is k)==(row["capacity"] in ("Small","Medium")) and
                all(row[f]==ref[f] for f in ("dataset","seed","method","condition","initial","allocation"))
                and all(row[f]==prior[key][f] for f in FIELDS),key+" identity")
        names=tuple(json.loads(z.read("evidence/"+key+"/population.json"))["classes"])
        y,digest=data[d]
        if d not in classes:
            require(len(set(names))==len(names)>=2 and np.array_equal(np.unique(y),np.arange(len(names))),
                    d+" class labels or zero support")
            classes[d]=names
            for i,total in enumerate(np.bincount(y)):
                support.append(dict(dataset=d,class_id=i,class_name=names[i],support=int(total),
                                    records=len(y),one_record_pp=100/total,development_sha256=digest))
        require(names==classes[d],key+" class order drift")
        w,c=trajectory(z,row,ref,prior[key],y,names)
        windows.extend(w)
        checks.append(c)
    require(sum(c["delivered_models"] for c in checks)==144 and
            len(windows)==144*sum(map(len,classes.values())),"Delivered coverage")
    return dict(support=support,checks=checks,windows=windows,matched=matched(windows),
                class_means=class_means(windows))


def class_means(windows):
    groups={}
    for r in windows:
        fields=("dataset","condition","method","delivered","start","end","class_id","class_name","support")
        groups.setdefault(tuple(r[k] for k in fields),[]).append(r)
    out=[]
    for key,rows in sorted(groups.items()):
        pair={r["seed"]:r for r in rows}
        require(len(rows)==2 and set(pair)=={"42","211"},"Seed pairing")
        out.append(dict(zip(fields,key),recall_42=pair["42"]["recall"],recall_211=pair["211"]["recall"],
                        recall=np.mean([r["recall"] for r in rows]),f1=np.mean([r["f1"] for r in rows]),
                        zero_pred_rounds=sum(r["zero_pred_rounds"] for r in rows)))
    return out


def matched(windows):
    def pair(r):
        return (r["dataset"],r["seed"],r["condition"] in ("HS","HSM"),r["delivered"],
                r["class_id"],r["start"])
    base={pair(r):r for r in windows if r["method"]=="FedAvg"}
    result=[]
    for r in windows:
        if r["method"]=="FedAvg":
            continue
        ref=base[pair(r)]
        result.append(dict(r,reference=ref["experiment"],ref_recall=ref["recall"],ref_f1=ref["f1"],
                           clean_recall_gap_pp=100*(r["recall"]-ref["recall"]),
                           clean_f1_gap_pp=100*(r["f1"]-ref["f1"])))
    require(len(result)==5*len(base),"Matched coverage")
    return result


def run(root):
    verify(root)
    try:
        with ZipFile(root/HI) as hi, ZipFile(root/K) as k, ZipFile(root/L) as old:
            tables=audit(hi,k,old)
    finally:
        verify(root)
    out=root/("E60P-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    out.mkdir()
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",newline="",encoding="utf-8-sig") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    manifest=dict(inputs=PINS,verified_before_and_after=True,python=sys.version,numpy=np.__version__,
                  code={n:sha(Path(__file__).with_name(n)) for n in
                        ("e60p.py","test_e60p.py","run_e60p.ps1","e60o.py","e60n.py","e60m.py")},
                  rows={k:len(v) for k,v in tables.items()},windows=WINDOWS,
                  matrices=sum(c["matrices_checked"] for c in tables["checks"]),
                  max_macro_error=max(c["max_macro_error"] for c in tables["checks"]),
                  tolerance=TOL,development_only=True,stage_6d4_frozen=False,
                  alignment="HI unique source IDs and truth. Predictions reproduce confusion. No independent per-run IDs.")
    with (out/"verification.json").open("x") as f:
        json.dump(manifest,f,indent=2,allow_nan=False)
    dest=out.with_suffix(".zip")
    with ZipFile(dest,"x",compression=ZIP_DEFLATED) as z:
        for p in sorted(out.iterdir()):
            z.write(p,p.name)
    with ZipFile(dest) as z:
        require(z.testzip() is None and all(z.read(p.name)==p.read_bytes() for p in out.iterdir()),
                "Report verification failed")
    digest=sha(dest)
    with Path(str(dest)+".sha256").open("x") as f:
        f.write(digest+"  "+dest.name+"\n")
    print("PASS | 64 clean trajectories | 144 delivered histories | 7 prior archives preserved")
    print("Matrices checked",manifest["matrices"],"Max Macro-F1 error",manifest["max_macro_error"])
    print("Development support | one-record recall change (pp)")
    for r in tables["support"]:
        print("{dataset:9} {class_name!s:25} {support:8} {one_record_pp:9.4f}".format(**r))
    print("Final window | 2-seed clean means (%) by delivered capacity, equally across configurations")
    for d in WIDTH:
        for cap in ("Small","Medium","Large"):
            rows=[r for r in tables["windows"] if r["dataset"]==d and r["end"]==256 and r["delivered"]==cap]
            print(d,cap,"Macro-F1 %.3f | Macro-recall %.3f | zero-prediction class windows %d/%d" %
                  (100*np.mean([r["f1"] for r in rows]),100*np.mean([r["recall"] for r in rows]),
                   sum(r["zero_pred_rounds"]>0 for r in rows),len(rows)))
    print("Final class means | range across delivered configurations, averaged over seeds first")
    print("Dataset   Class                     Recall min/max %   F1 min/max %")
    for item in tables["support"]:
        rows=[r for r in tables["class_means"] if r["dataset"]==item["dataset"]
              and r["class_id"]==item["class_id"] and r["end"]==256]
        print("{dataset:9} {class_name!s:25}".format(**item),
              " ".join("%7.2f" % (100*fn(r[field] for r in rows))
                       for field in ("recall","f1") for fn in (min,max)))
    print("Shared truth consistency checked. Independent per-run ID order unavailable.")
    print("Report",dest,"SHA256",digest)
    return dest


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/"MHFL-results")
