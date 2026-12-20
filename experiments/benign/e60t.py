"""E6.0-T. Read-only IDS clean directional evaluation. No registration or training."""
import csv
import io
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import e60p as p
import e60s as s
from e60m import HI, K, require, sha, table
from e60q import digest, encode, index

S = "E60S-20261219-182055-194946.zip"
S_HASH = "aa937cbc80893b536dd01d2fbaa08b402efccfc4ee76cb9e60b3beffa0dd0a65"
S_REV = "1aeb77dbf09960f498989c3d5e1ac1fae5d64bd3"
P = next(n for n in s.PINS if n.startswith("E60P-"))
CANDIDATES = {"5g-nidd": (2,"UDPFlood",3,"SYNFlood"), "ton-iot": (2,"ddos",3,"dos")}


def snapshot(root):
    require(sha(root/S)==S_HASH, "E6.0-S checksum mismatch")
    inputs = s.verify_inputs(root)
    with ZipFile(root/S) as z:
        meta = json.loads(z.read("verification.json"))
        require(meta["revision"]==S_REV and meta["inputs"].items() <= inputs.items()
                and meta["release_authorised"] is False, "S provenance")
    print("Verified",S,flush=True)
    return {**inputs,S:S_HASH}


def mapping(d, support, y, dev_hash):
    rows = sorted((r for r in support if r["dataset"]==d),key=lambda r:int(r["class_id"]))
    names = [r["class_name"] for r in rows]
    n = len(rows)
    require(n>=2 and len(set(names))==n and y.min()>=0 and y.max()<n, d+" vocabulary")
    counts = np.bincount(y,minlength=n)
    for i,r in enumerate(rows):
        require(int(r["class_id"])==i and int(r["support"])==counts[i]
                and int(r["records"])==len(y) and r["development_sha256"]==dev_hash,
                d+" support or split mismatch")
    a,source,b,target = CANDIDATES[d]
    require(0<=a<n and 0<=b<n and a!=b and names[a]==source and names[b]==target,
            d+" direction mismatch")
    size = int(counts[a])
    return names,dict(dataset=d,source_id=a,source=source,target_id=b,target=target,
                      source_support=size,target_support=int(counts[b]),
                      one_record_pp=100/size if size else None,
                      directional_status="MEASURABLE" if size else "UNAVAILABLE",
                      target_recall_available=bool(counts[b]),registration="PROPOSED",
                      vocabulary_sha256=digest(encode(names)),development_sha256=dev_hash)


def counts(cm,a,b):
    require(cm.ndim==3 and cm.shape[1]==cm.shape[2] and cm.dtype.kind in "iu"
            and np.all(cm>=0) and 0<=a<cm.shape[1] and 0<=b<cm.shape[1] and a!=b,
            "Invalid matrix or direction")
    source = cm[:,a,:].astype(np.int64)
    total = source.sum(1)
    require(np.all(total==total[0]),"Source support changed")
    correct, directed = source[:,a],source[:,b]
    other = total-correct-directed
    require(np.all(other>=0),"Source reconciliation")
    return correct,directed,other,int(total[0])


def evaluate(z,row,dev,windows):
    y,names,info = dev
    name = row["experiment"]
    path = "evidence/"+name+"/"
    require(list(json.loads(z.read(path+"population.json"))["classes"])==names,name+" class order")
    with z.open(path+"rounds.jsonl") as stream:
        records = [json.loads(line) for line in stream]
    require([r["round"] for r in records]==list(range(257)),name+" round sequence")
    labels = ("shared",) if row["method"]=="FedAvg" else p.TIERS
    order = labels+(("parent",) if row["method"] in ("HeteroFL","FedRolex") else ())
    require(all(set(r["metrics"])==set(order) for r in records),name+" model coverage")
    pred = np.load(io.BytesIO(z.read(path+"predictions.npy")),allow_pickle=False)
    require(pred.shape==(257,len(order),len(y)) and pred.dtype.kind in "iu"
            and pred.min()>=0 and pred.max()<len(names),name+" prediction schema")
    a,b = info["source_id"],info["target_id"]
    daily, summaries, scores = [],[],[]
    for j,label in enumerate(order):
        v,macro,_ = p.check_series(records,label,pred[:,j],y,len(names),name)
        if label=="parent":
            continue
        scores.append(macro)
        cap = row["capacity"] if label=="shared" else label.title()
        tag = dict(clean_id=name,dataset=row["dataset"],seed=row["seed"],condition=row["condition"],
                   method=row["method"],capacity=cap,source=names[a],target=names[b])
        cm = np.asarray([r["metrics"][label]["confusion"] for r in records])
        ok,hits,other,size = counts(cm,a,b)
        require(size==info["source_support"] and np.all(v["support"][:,b]==info["target_support"]),
                name+" denominator")
        for t in range(1,257):
            daily.append(dict(**tag,round=t,support=size,correct=int(ok[t]),
                              directional=int(hits[t]),other_errors=int(other[t]),
                              directional_pct=100*int(hits[t])/size if size else None))
        for start,end in p.WINDOWS:
            w = slice(start,end+1)
            for i in (a,b):
                ref = windows.pop((name,cap,start,end,i))
                require(ref["class_name"]==names[i] and int(ref["support"])==v["support"][0,i]
                        and all(abs(float(ref[k])-v[k][w,i].mean())<=p.TOL for k in ("f1","recall")),
                        name+" P window mismatch")
            rate = 100*float(hits[w].mean())/size if size else None
            summaries.append(dict(**tag,start=start,end=end,source_support=size,
                                  target_support=info["target_support"],status=info["directional_status"],
                                  directional_count_sum=int(hits[w].sum()),record_rounds=size*(end-start+1),
                                  directional_pct=rate,
                                  source_recall_pct=100*float(v["recall"][w,a].mean()) if size else None,
                                  source_f1_pct=100*float(v["f1"][w,a].mean()) if size else None,
                                  target_recall_pct=100*float(v["recall"][w,b].mean()) if info["target_support"] else None))
    require(np.allclose(np.mean(scores,axis=0),[r["common_macro_f1"] for r in records],
                        rtol=0,atol=p.TOL),name+" common score")
    return daily,summaries,257*len(order)


def paired(rows):
    fields = ("dataset","condition","method","capacity","source","target","start","end")
    groups = {}
    for r in rows:
        pair = groups.setdefault(tuple(r[f] for f in fields),{})
        require(r["seed"] not in pair,"Duplicate seed")
        pair[r["seed"]] = r["directional_pct"]
    result = []
    for key,g in sorted(groups.items()):
        require(set(g)=={"42","211"},"Missing seed")
        x,y = g["42"],g["211"]
        result.append(dict(zip(fields,key),seed42_pct=x,seed211_pct=y,
                           mean_pct=None if None in (x,y) else (x+y)/2))
    return result


def audit(root):
    with ZipFile(root/S) as reg, ZipFile(root/P) as old:
        refs = table(reg,"clean_references.csv")
        support = table(old,"support.csv")
        prior = table(old,"windows.csv")
    by_id = {r["clean_id"]:r for r in refs}
    require(len(by_id)==len(refs)==64,"S clean references")
    windows = {}
    for r in prior:
        if int(r["class_id"]) in CANDIDATES[r["dataset"]][::2]:
            key = (r["experiment"],r["delivered"],int(r["start"]),int(r["end"]),int(r["class_id"]))
            require(key not in windows,"Duplicate P row")
            windows[key] = r
    require(len(windows)==576,"P source and target coverage")
    daily,summary,matrices = [],[],0
    with ZipFile(root/HI) as hi, ZipFile(root/K) as k:
        data = {}
        for d in CANDIDATES:
            y,h = p.development(hi,d)
            data[d] = (y,*mapping(d,support,y,h))
        for i,row in enumerate(index(k),1):
            name = row["experiment"]
            ref = by_id.pop(name)
            archive = K if row["archive"]=="E60K" else HI
            dev = data[row["dataset"]]
            require(all(row[f]==ref[f] for f in s.FIELDS) and ref["archive"]==archive
                    and ref["archive_sha256"]==s.PINS[archive] and ref["allocation_sha256"]==row["allocation"]
                    and ref["initial_sha256"]==row["initial"]
                    and ref["development_sha256"]==dev[2]["development_sha256"],name+" S pairing")
            rounds,rows,n = evaluate(k if archive==K else hi,row,dev,windows)
            daily.extend(rounds)
            summary.extend(rows)
            matrices += n
            if i%8==0:
                print("Clean trajectories checked",i,"/ 64",flush=True)
    require(not windows and not by_id and len(daily)==36864 and len(summary)==288 and matrices==41120,
            "Incomplete clean evidence")
    pairs = paired(summary)
    require(len(pairs)==144,"Seed coverage")
    return dict(eligibility=[dev[2] for dev in data.values()],rounds=daily,windows=summary,
                seed_pairs=pairs,vocabulary=support)


def publish(out,reports,inputs,revision):
    out.mkdir()
    for name,rows in reports.items():
        with (out/(name+".csv")).open("x",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    meta=dict(revision=revision,inputs=inputs,source_sha256=sha(Path(__file__)),host=platform.node(),
              utc=datetime.now(timezone.utc).isoformat(),python=sys.version,numpy=np.__version__,
              rows={k:len(v) for k,v in reports.items()},matrices=41120,development_only=True,
              individual_transitions_verified=False,registration_final=False,release_authorised=False,
              interpretation="Aggregate only. No independent per-run record IDs.")
    with (out/"verification.json").open("x") as f:
        json.dump(meta,f,indent=2,allow_nan=False)
    hashes={v.name:sha(v) for v in out.iterdir()}
    target=out.with_suffix(".zip")
    with ZipFile(target,"x",ZIP_DEFLATED) as z:
        for name in sorted(hashes):
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(hashes))
    with ZipFile(target) as z:
        require(json.loads(z.read("SHA256.json"))==hashes and
                all(digest(z.read(n))==h for n,h in hashes.items()) and
                all(len(table(z,k+".csv"))==len(v) for k,v in reports.items()),"Report readback")
    checksum=sha(target)
    with Path(str(target)+".sha256").open("x") as f:
        print(checksum,target.name,file=f)
    return target,checksum


def run(root,revision):
    out=root/("E60T-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    before=snapshot(root)
    try:
        reports=audit(root)
    finally:
        require(snapshot(root)==before,"Input drift. Hold results.")
    target,h=publish(out,reports,before,revision)
    for r in reports["eligibility"]:
        print(r["dataset"],r["source"],"->",r["target"],r["directional_status"],
              "support",r["source_support"],"target support",r["target_support"])
    for d in CANDIDATES:
        for start,end in p.WINDOWS:
            rates=[r["directional_pct"] for r in reports["windows"] if r["dataset"]==d
                   and r["start"]==start and r["directional_pct"] is not None]
            if rates:
                print(d,start,end,len(rates),"histories | clean directional % min/median/max",
                      *[round(float(x),6) for x in (min(rates),np.median(rates),max(rates))])
    print("PASS | 64 references | 144 delivered histories | 41120 matrices | 288 windows")
    print("Aggregate development evidence only. Registration pending. No jobs released.")
    print(target,"SHA256",h)
    return target


if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2])
