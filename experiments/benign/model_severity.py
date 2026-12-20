"""E3.2. Data-free coordinate audit of the 32-unit, one-hidden-layer clean pilot."""
import argparse
import csv
import hashlib
import json
import platform
from collections import Counter
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import fedagghub
from fedagghub.backends.numpy import NumPyBackend
from fedagghub.core import ArchitectureRelation, Assignment, ModelSpec, ModelState, RoundPlan
from fedagghub.heterofl import HeteroFL, Layer
from fedagghub.fedrolex import FedRolex

DATA = {"ton-iot":(909,10), "5g-nidd":(89,9)}
CONFIG = dict(M0=(32,32,32),M1=(24,28,32),M2=(16,24,32),M3=(8,16,32),
              M4=(4,8,32),D1=(16,18,22),D2=(12,16,28),D3=(8,16,32))
LAYERS = (Layer("0.weight",("0.bias",)),Layer("2.weight",("2.bias",)))
BACKEND = NumPyBackend()


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def mapping(d,k,widths,method,r):
    state = {"0.weight":np.zeros((32,d),"f4"),"0.bias":np.arange(32,dtype="f4"),
             "2.weight":np.zeros((k,32),"f4"),"2.bias":np.zeros(k,"f4")}
    spec = ModelSpec("P","mlp",r,tuple(BACKEND.describe(state)))
    assignments = tuple(Assignment(str(i),spec) for i in range(30))
    plan = RoundPlan(str(r),r,ArchitectureRelation.STRUCTURALLY_RELATED,assignments)
    rates = {str(i):w/32 for i,w in enumerate(widths)}
    if method=="FedRolex":
        strategy = FedRolex.prepare(plan,LAYERS,rates,convention="paper",step=1)
    else:
        check(method=="HeteroFL","Unknown method")
        strategy = HeteroFL.prepare(plan,LAYERS,rates)
    masks = np.zeros((30,32),dtype=bool)
    inputs,classes = tuple(range(d)),tuple(range(k))
    for client in strategy.mapped.clients:
        i = int(client.client_id)
        fields = {f.name:f.axes for f in client.fields}
        units = fields["0.bias"][0]
        start = r if method=="FedRolex" else 0
        expected = tuple((start+j)%32 for j in range(widths[i]))
        check(units==expected and fields["0.weight"]==(units,inputs) and
              fields["2.weight"]==(classes,units) and fields["2.bias"]==(classes,),
              "Inconsistent coordinate map")
        masks[i,list(units)] = True
        if r in (0,31,32,191) and i%10==0:
            local = strategy.extract(ModelState(spec,state),str(i),backend=BACKEND)
            check(np.array_equal(local["0.bias"],units) and
                  sum(v.size for v in local.values())==len(units)*(d+1+k)+k,"Extraction mismatch")
    return masks


def cv(v):
    return float(np.std(v)/np.mean(v))


def audit(dataset,config,method):
    d,k = DATA[dataset]
    levels = CONFIG[config]
    widths = [w for w in levels for _ in range(10)]
    span = d+1+k  # input weights, one hidden bias and all outgoing weights
    total = 32*span+k
    params = np.array(widths)*span+k
    tag = dict(dataset=dataset,config=config,method=method)
    cycle = []
    for r in range(192):
        m = mapping(d,k,widths,method,r)
        if r<32:
            cycle.append(m)
        else:
            check(np.array_equal(m,cycle[r%32]),"Cycle mismatch")
    cube = np.stack(cycle)
    counts = cube.sum(axis=1)
    freq = counts.sum(axis=0)*6
    rounds = (counts>0).sum(axis=0)*6
    check(int(freq.sum())*span+30*k*192==int(params.sum())*192,"Contribution conservation")
    coverage = (int((freq>0).sum())*span+k)/total
    if method=="FedRolex":
        check(np.all(freq==sum(widths)*6),"Uneven rolling exposure")
    else:
        check(int((freq>0).sum())==max(widths),"Bad static coverage")
    coordinates = [dict(**tag,unit=j,parameters=span,contributors_192=int(freq[j]),
                        active_rounds=int(rounds[j]),**{f"tier{g}_contributions":int(
                        cube[:,g*10:(g+1)*10,j].sum())*6 for g in range(3)}) for j in range(32)]
    coordinates.append(dict(**tag,unit="output_bias",parameters=k,contributors_192=30*192,
                             active_rounds=192,**{f"tier{g}_contributions":1920 for g in range(3)}))
    tiers = []
    for g,w in enumerate(levels):
        mask = cube[:,10*g]
        tiers.append(dict(**tag,tier=g,width=w,clients=10,parameters=int(params[g*10]),
                          forward_mac=w*(d+k),upload_bytes=int(params[g*10])*4,
                          unique_hidden_32=int(mask.any(0).sum()),
                          unique_parameter_fraction=(int(mask.any(0).sum())*span+k)/total))
    pairs = []
    for a,b in combinations(range(3),2):
        x,y = cube[:,10*a],cube[:,10*b]
        common = (x&y).sum(1)*span+k
        union = (x|y).sum(1)*span+k
        pairs.append(dict(**tag,tier_a=a,tier_b=b,width_a=levels[a],width_b=levels[b],
                          common_parameters=float(common.mean()),jaccard=float((common/union).mean()),
                          common_fraction_smaller=float((common/min(params[a*10],params[b*10])).mean())))
    intersections = np.minimum.outer(params,params)
    unions = np.maximum.outer(params,params)
    mean_j = float((intersections/unions)[np.triu_indices(30,1)].mean())
    freqs = np.r_[np.repeat(freq,span),np.full(k,30*192)]
    hist = Counter(int(x) for x in counts.ravel())
    frequencies = [dict(**tag,contributors=c,parameter_rounds=hist[c]*span*6+(192*k if c==30 else 0))
                   for c in sorted(set(hist)|{30})]
    check(sum(x["parameter_rounds"] for x in frequencies)==total*192,"Frequency mismatch")
    row = dict(**tag,widths="/".join(map(str,levels)),alias_of="M3" if config=="D3" else "",
               width_ratio=max(widths)/min(widths),mean_width=np.mean(widths),width_cv=cv(widths),
               global_parameters=total,mean_parameters=params.mean(),parameter_cv=cv(params),
               forward_mac_30=sum(widths)*(d+k),upload_bytes_30=int(params.sum())*4,
               bidirectional_MiB_192=int(params.sum())*8*192/2**20,
               pair_jaccard=mean_j,hidden_coverage_round=float((counts>0).mean()),
               hidden_coverage_192=float((freq>0).mean()),parameter_coverage_192=coverage,
               uncovered_parameters=int((freq==0).sum())*span,hidden_exposure_cv=cv(freq),
               parameter_exposure_cv=cv(freqs),min_active_rounds=int(rounds.min()),
               max_active_rounds=int(rounds.max()),full_coverage=bool(np.all(freq>0)))
    return row,tiers,pairs,coordinates,frequencies


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    out = parser.parse_args().output
    archive = Path(str(out)+".zip")
    check(fedagghub.__version__=="0.1.0.dev8","Use the qualified FedAggHub dev8 environment")
    check(not archive.exists(),"Existing archive")
    out.mkdir(parents=True,exist_ok=False)
    tables = {key:[] for key in ("summary","tiers","overlap","coordinates","frequency")}
    for dataset in DATA:
        for method in ("HeteroFL","FedRolex"):
            for config in CONFIG:
                print(dataset,method,config,flush=True)
                for table,records in zip(tables.values(),audit(dataset,config,method),strict=True):
                    table.extend(records if isinstance(records,list) else [records])
            rows = {x["config"]:x for x in tables["summary"] if x["method"]==method and x["dataset"]==dataset}
            check(len({rows[c]["upload_bytes_30"] for c in ("D1","D2","D3")})==1,"Capacity mismatch")
            check(all(rows["M3"][k]==rows["D3"][k] for k in rows["M3"] if k not in ("config","alias_of")),
                  "M3 and D3 differ")
    for name,records in tables.items():
        with (out/(name+".csv")).open("x",newline="",encoding="utf8") as f:
            writer = csv.DictWriter(f,fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    protocol = dict(python=platform.python_version(),numpy=np.__version__,fedagghub=fedagghub.__version__,
        script_sha256=digest(Path(__file__)),schemas=DATA,widths=CONFIG,rounds=192,clients=30,
        convention="FedRolex paper step 1, HeteroFL prefix. All output labels. Ten clients per tier.",
        scope="No training or data. Client identities are grouped by tier. Full participation makes aggregate counts invariant to permutation.",
        overlap="Mean same-round parameter-set Jaccard over 435 unordered pairs including within-tier pairs.",
        units="CV uses population SD. Fractions in [0,1]. Exposure counts client-round inclusions, independent of sample weights.",
        cost="MACs for one forward example per client, dense linear layers only. FP32 unicast uploads and equal downloads, no metadata.",
        interpretation="M0 checks full-width maps, not a training run. D3 repeats M3. Static coverage gaps indicate permanently unused coordinates.")
    (out/"protocol.json").write_text(json.dumps(protocol,indent=2),encoding="utf8")
    hashes = {p.name:digest(p) for p in out.iterdir()}
    tmp = Path(str(archive)+".partial")
    with ZipFile(tmp,"x",ZIP_DEFLATED) as z:
        for key in hashes:
            z.write(out/key,key)
        z.writestr("SHA256.json",json.dumps(hashes))
    with ZipFile(tmp) as z:
        check(all(hashlib.sha256(z.read(key)).hexdigest()==v for key,v in hashes.items()),"Bad archive")
    tmp.rename(archive)
    print("PASS",len(tables["summary"]),"configurations",archive,digest(archive))


if __name__=="__main__":
    main()
