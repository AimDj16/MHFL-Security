"""Read-only B.2 ToN-IoT categorical replay. No new fit or population selection."""
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import e60b2 as m

PIN = "29faea9958c95312d5435b1b74730e3bfc2027273f6ef7bd4c0be5fa0dd75548"


def codes(block):
    m.require(np.all((block == 0) | (block == 1)) and
              np.all(block.sum(axis=1) == 1), "Invalid one-hot block")
    return block.argmax(axis=1)


def check(old, new, parts, cat, fit):
    start = end = 16
    report = []
    affected = np.zeros(len(old), dtype=bool)
    for field in fit["categorical_order"]:
        levels = cat["vocabularies"][field]
        learned = fit["vocabularies"][field]
        m.require(cat["encoded_offsets"][field]["start"] == start, "Offset mismatch")
        stop = start + len(levels) + 1
        right = end + len(learned) + 1
        historical = codes(old[:, start:stop])
        observed = set(historical[parts["clients"]].tolist())
        m.require(len(levels) not in observed and
                  sorted(levels[i] for i in observed) == learned, "Client vocabulary: "+field)
        lookup = {v:i for i,v in enumerate(learned)}
        mapping = np.array([lookup.get(v,len(learned)) for v in levels]+[len(learned)])
        actual = codes(new[:, end:right])
        m.require(np.array_equal(actual, mapping[historical]), "Encoding drift: "+field)
        lost = set(range(len(levels))) - observed
        server = np.concatenate([parts["kd"],parts["validation"]])
        m.require(lost <= set(historical[server].tolist()), "Unexplained omission: "+field)
        changed = (actual == len(learned)) & (historical != len(levels))
        affected |= changed
        row = dict(field=field, removed=len(lost), old=len(levels), new=len(learned),
                   newly_unknown={r:int(changed[ix].sum()) for r,ix in parts.items()})
        report.append(row)
        print(row)
        start,end = stop,right
    m.require((start,end)==(old.shape[1],new.shape[1]), "Unaccounted columns")
    return dict(fields=report, removed=start-end,
                affected_rows={r:int(affected[ix].sum()) for r,ix in parts.items()})


def main():
    repo,root,extra = map(Path,sys.argv[1:])
    sys.path.insert(0,str(repo/"src"))
    m.require(m.git(repo,"rev-parse","HEAD")==m.a.HUB,"DataHub revision")
    from datahub.preparation import ton_iot as t
    res = Path.home()/"MHFL-results"
    a = res/"E60D1-Partitions-20261217-175847-376.zip"
    z = res/"E60D1B2-20261217-182114-984.zip"
    m.require(m.digest(a)==m.b.PIN and m.digest(z)==PIN,"Archive digest")
    meta = m.read(m.locate([root,extra],m.META,t.PREPROCESSING_SHA256))
    train,dev = m.a.load("ton-iot",root)
    with zipfile.ZipFile(a) as source:
        indices,_ = m.b.membership(source,"ton-iot",train,dev)
    parts = dict(zip(m.a.ROLES,indices,strict=True))
    parts["development"] = np.arange(len(dev[1]))+len(train[1])
    with zipfile.ZipFile(z) as archive:
        fit = json.loads(archive.read("ton-iot/fit.json"))
        arrays = []
        for part,batch in zip(("train","development"),(train,dev)):
            def load(key):
                return np.load(io.BytesIO(archive.read(f"ton-iot/{part}_{key}.npy")),allow_pickle=False)
            m.require(np.array_equal(load("source_ids"),batch[2]) and
                      np.array_equal(load("labels"),batch[1]), "Row alignment")
            arrays.append(load("features"))
    result = check(np.concatenate([train[0],dev[0]]),np.concatenate(arrays),parts,
                   meta["categorical_preprocessing"],fit)
    m.require(result["removed"]==28 and result["affected_rows"]["clients"]==0,"Width review")
    from datetime import datetime
    out = res/("B2-width-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".json")
    m.write(out,dict(result,stage_a=m.b.PIN,stage_b2=PIN,script=m.digest(Path(__file__))))
    print("PASS 909 to 881. Newly unknown rows",result["affected_rows"])
    print(out,m.digest(out))


if __name__=="__main__":
    main()
