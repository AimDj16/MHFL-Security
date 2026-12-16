"""Read the pinned PC02 pilot, then summarise development trajectories only."""
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np

PIN = "2dc7ca3dc44ef50b1caeadccfd391010f082c457dd3742e98ebfb16f3fec7237"
BASE = "9a6f9a39c8003a5bde9b983dbcada995a1666d4b"
NAMES = [f"{d}-{s}" for d in ("ton-iot","5g-nidd") for s in (42,211)]


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def prepare(source,out,env,resume):
    with source.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=PIN:
            raise ValueError("Wrong PC02 archive or checksum mismatch")
    with ZipFile(source) as z:
        prior = json.loads(z.read("qualified.json"))
        if prior["git"]!=BASE or any(prior[k]!=v for k,v in env.items() if k not in ("git","runner")):
            raise ValueError("Use original PC02 environment")
        hashes = json.loads(z.read("SHA256.json"))
        for name in NAMES:
            folder = out/name
            folder.mkdir(exist_ok=resume)
            for file in ["manifest.json","benchmark.json","allocation.json"]+[
                    f"round-{r:03}.npz" for r in range(97)]:
                key = name+"/"+file
                data = z.read(key)
                if hashlib.sha256(data).hexdigest()!=hashes[key]:
                    raise ValueError(key)
                target = folder/file
                if target.exists():
                    if not resume or target.read_bytes()!=data:
                        raise ValueError("Modified original checkpoint or configuration "+key)
                else:
                    target.write_bytes(data)
    return prior


def write(path,rows):
    with path.open("w",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def analyse(out,names=NAMES,phase="extension"):
    global_rows,classes,windows,energy = [],[],[],[]
    for name in names:
        folder = out/name
        labels = read(folder/"manifest.json")["classes"]
        history = read(folder/"history.json")
        if [x["round"] for x in history]!=list(range(193)):
            raise ValueError("Incomplete history "+name)
        previous = None
        for r,row in enumerate(history):
            with np.load(folder/f"round-{r:03}.npz",allow_pickle=False) as z:
                state = np.concatenate([z[k].ravel() for k in sorted(z.files)
                                        if k not in ("record","cpu","gpu")]).astype(float)
            delta = None if previous is None else float(np.linalg.norm(state-previous))
            previous = state
            pc = row["per_class"]
            worst = int(np.argmin(pc["recall"]))
            local = [c["l2"] for c in row["clients"]]
            global_rows.append(dict(experiment=name,round=r,**{k:row[k] for k in
                ("accuracy","macro_f1","weighted_f1","loss","macro_precision","macro_recall","mcc")},
                worst_class=labels[worst],worst_recall=pc["recall"][worst],global_update_l2=delta,
                mean_client_l2=float(np.mean(local)) if local else None))
            for j,label in enumerate(labels):
                classes.append(dict(experiment=name,round=r,class_id=j,label=label,
                                    **{key:v[j] for key,v in pc.items()}))
        for r in (96,128,160,192):
            record = dict(experiment=name,round=r)
            for key in ("macro_f1","accuracy","loss","weighted_f1"):
                v = np.array([x[key] for x in history[:r+1]])
                record.update({key:v[-1],key+"_last10":v[-10:].mean(),
                               key+"_sd10":v[-10:].std(),key+"_gain32":v[-1]-v[-33],
                               key+"_change10":v[-10:].mean()-v[-20:-10].mean()})
            windows.append(record)
            print(name,r,"macro-F1",round(record["macro_f1"],6),
                  "32-round gain (pp)",round(100*record["macro_f1_gain32"],3))
        for path in sorted(out.glob(f"gpu-{name}-{phase}-*.json")):
            log = read(path)
            s = log["summary"]
            energy.append(dict(experiment=name,session=log["start_utc"],wall_s=log["wall_s"],
                coverage_s=s["power_coverage_s"],estimated_Wh=s["estimated_Wh"],
                mean_gpu=s.get("util_percent",{}).get("mean"),mean_W=s.get("watts",{}).get("mean")))
    write(out/"global.csv",global_rows)
    write(out/"per_class.csv",classes)
    write(out/"windows.csv",windows)
    if energy:
        write(out/f"{phase}_energy.csv",energy)
    changes = []
    for name in names:
        for a,b in zip([x for x in classes if x["experiment"]==name and x["round"]==96],
                       [x for x in classes if x["experiment"]==name and x["round"]==192],strict=True):
            changes.append(dict(experiment=name,label=a["label"],support=a["support"],
                recall96=a["recall"],recall192=b["recall"],recall_gain_pp=100*(b["recall"]-a["recall"]),
                f1_96=a["f1"],f1_192=b["f1"],f1_gain_pp=100*(b["f1"]-a["f1"])))
    write(out/"class_changes.csv",changes)
