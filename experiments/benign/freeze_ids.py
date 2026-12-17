"""E4.6. Rebuild clean development baselines from pinned evidence, without training."""
import argparse
import csv
import hashlib
import json
import math
import statistics as st
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

INPUTS = [
    ("E4-Optimisation-20261216-171602.zip", "7b75bc93c10def188dc93668b06cea09bf0657ba66fdf1e0333f717898c705f0"),
    ("E44-IDS-20261216-212846-843.zip", "05f1ca5ba3033c96050f72c25d4ab11a4b532be4b17e4363a068c113dace2722"),
    ("E45B-HSM-20261217-083401-275.zip", "5983a735fa8ec4a51a2440233af5f9e963e325b7e0c96b2a47b4e6269a5fa0ef"),
]
CONFIG = {"ton-iot": ("A4", "epochs5", 5, 128), "5g-nidd": ("A0", "base", 1, 32)}
SEEDS = (42, 211)
METRICS = ("accuracy", "macro_f1", "weighted_f1", "loss", "macro_precision", "macro_recall")
CLASS = ("precision", "recall", "f1", "fpr", "fnr")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def cases(index):
    for dataset, (_, policy, _, _) in CONFIG.items():
        for seed in SEEDS:
            for mode in (("HOMO", "HS"), ("HM", "HSM"), ("HSM",))[index]:
                for method in (("FedAvg",) if index == 0 else ("HeteroFL", "FedRolex")):
                    tag = "IID" if mode == "HOMO" else mode
                    name = f"{dataset}-{seed}-{tag}-{method if index else policy}"
                    yield dataset, seed, mode, method, name


def means(rows, fields):
    return {k: st.fmean(v[k] for v in rows) for k in fields}


def summarise(h, labels, key, start, end):
    block = h[start:end+1]
    require(len(block) == end-start+1, "Short window")
    detail = []
    for i, label in enumerate(labels):
        scores = {k: st.fmean(r["per_class"][k][i] for r in block) for k in CLASS}
        detail.append(dict(**key, label=label, support=block[0]["per_class"]["support"][i], **scores))
    worst = min(detail, key=lambda r: r["f1"])
    row = dict(**key, start=start, end=end, **means(block, METRICS),
               sd32=st.pstdev(r["macro_f1"] for r in block),
               worst_label=worst["label"], worst_f1=worst["f1"],
               worst_recall=min(r["recall"] for r in detail),
               final_f1=block[-1]["macro_f1"],
               gain32_pp=100*(block[-1]["macro_f1"]-h[start-1]["macro_f1"]))
    return row, detail


def check_history(h, end, context, widths, name):
    require([r["round"] for r in h] == list(range(end+1)), name+" rounds")
    for r in h:
        require(r["context"] == context and all(math.isfinite(r[k]) for k in METRICS),
                name+" context or metrics")
        if r["round"]:
            clients = sorted(r["clients"], key=lambda c: c["client"])
            require([c["client"] for c in clients] == list(range(30)) and
                    [c["width"] for c in clients] == widths, name+" participation or tiers")
        pc = r["per_class"]
        require(pc["support"] == h[0]["per_class"]["support"] and
                math.isclose(st.fmean(pc["f1"]), r["macro_f1"], abs_tol=1e-10),
                name+" class metrics")


def cost(z, name, key, block, phase):
    logs = [json.loads(z.read(k)) for k in z.namelist()
            if k.startswith(f"gpu-{name}-{phase}-") and k.endswith(".json")]
    energy = [r["summary"]["estimated_Wh"] for r in logs]
    return dict(**key, phase=phase, rounds=len(block),
                steps=sum(c["steps"] for r in block for c in r["clients"]),
                round_s=sum(r["round_s"] for r in block),
                traffic_MiB=sum(r["upload_bytes"]+r["download_bytes"] for r in block)/2**20,
                sessions=len(logs), wall_s=sum(r["wall_s"] for r in logs) if logs else None,
                coverage_s=sum(r["summary"]["power_coverage_s"] for r in logs) if logs else None,
                estimated_Wh=sum(energy) if energy and None not in energy else None)


def collect(root, inputs):
    tables = {k: [] for k in ("primary", "per_class", "windows", "cost", "sensitivity", "extension_classes")}
    protocol = dict(inputs=inputs, primary=[161,192], sensitivity=[225,256], clients=30,
                    participation=1, alpha_skew=0.1, seeds=SEEDS, split="development",
                    versions=[], trajectories=[], checkpoints={})
    refs, tiers, old, base, ids = {}, {}, {}, {}, {}
    for index, (filename, pin) in enumerate(inputs):
        path = root/filename
        print("Checking", filename, flush=True)
        require(sha(path) == pin, "Wrong archive "+filename)
        with ZipFile(path) as z:
            hashes = json.loads(z.read("SHA256.json"))
            env = json.loads(z.read("run.json"))
            end = 256 if index == 2 else 192
            require(env["rounds"] == end and not env["smoke"] and env["device"] == "cuda",
                    "Unexpected run type")
            if index:
                require(env["source"] == inputs[index-1][1] and not env["reserved_test_accessed"],
                        "Parent or partition mismatch")
            protocol["versions"].append(env)
            for d,s,mode,method,name in cases(index):
                key = dict(dataset=d, seed=s, mode=mode, method=method)
                def read(item):
                    return json.loads(z.read(name+"/"+item+".json"))
                mark, audit, replay = read("manifest"), read("allocation"), read("qualification")["replay"]
                arch, policy, epochs, full = CONFIG[d]
                skew = mode in ("HS","HSM")
                require(mark["mode"] == ("IID" if mode=="HOMO" else mode) and
                        mark["policy"] == policy and mark["architecture"] == arch and
                        mark["settings"] == ["SGD",0.05,epochs,128] and mark["seed"] == s and
                        mark["allocation"] == audit["allocation"] and
                        (not skew or audit["alpha"] == 0.1), name+" policy")
                pair = (d,s,skew)
                fields = ("allocation","initial","manifest","classes","train","development",
                          "python","numpy","torch","fedagghub","gpu")
                signature = [mark[k] for k in fields]
                require(refs.setdefault(pair,signature)==signature, name+" unmatched reference")
                for field in ("manifest","classes","train","development","initial"):
                    ident = (d,s if field=="initial" else None,field)
                    require(ids.setdefault(ident,mark[field])==mark[field],name+" changed "+field)
                widths = mark["widths"] if index else [full]*30
                if index:
                    require(mark["method"] == method and mark["step"] == int(method=="FedRolex") and
                            sorted(widths)==[full//4]*10+[full//2]*10+[full]*10 and
                            tiers.setdefault((d,s),widths)==widths, name+" mapping")
                ctx = hashlib.sha256(encode([mark,replay]).encode()).hexdigest()
                h = read("history")
                check_history(h,end,ctx,widths,name)
                prefix = [hashes[f"{name}/round-{r:03}.npz"] for r in range(end+1)]
                protocol["checkpoints"][filename+"/"+name] = prefix
                protocol["trajectories"].append(dict(**key, archive=filename, experiment=name,
                    manifest=mark, replay=replay, context=ctx, end=end))
                if index==1:
                    old[name] = prefix
                if index==2:
                    require(old[name]==prefix[:193],name+" changed checkpoint prefix")
                for r in range(224 if index==2 else 32,end+1,32):
                    w, detail = summarise(h,mark["classes"],key,r-31,r)
                    tables["windows"].append(w.copy())
                if index==2:
                    prev = base[name]
                    tables["sensitivity"].append(dict(**w, primary_f1=prev["macro_f1"],
                        gain_pp=100*(w["macro_f1"]-prev["macro_f1"])))
                    tables["extension_classes"].extend(detail)
                else:
                    base[name] = w
                    tables["primary"].append(w)
                    tables["per_class"].extend(detail)
                tables["cost"].append(cost(z,name,key,h[193:] if index==2 else h[1:],
                                             "extension" if index==2 else "training"))
    for table in ("primary","per_class"):
        rows = tables[table]
        def identity(r,mode):
            return r["dataset"],r["seed"],mode,r.get("label")
        avg = {identity(r,r["mode"]):r for r in rows if r["method"]=="FedAvg"}
        metric = "f1" if table=="per_class" else "macro_f1"
        for r in rows:
            ref = {"HOMO":"HOMO","HS":"HOMO","HM":"HOMO","HSM":"HS"}[r["mode"]]
            r["reference"] = ref
            r["delta_pp"] = 100*(r[metric]-avg[identity(r,ref)][metric])
    cls = {(r["dataset"],r["seed"],r["method"],r["label"]): r
           for r in tables["per_class"] if r["mode"]=="HSM"}
    for r in tables["extension_classes"]:
        parent = cls[r["dataset"],r["seed"],r["method"],r["label"]]
        for metric in ("precision","recall","f1"):
            r[metric+"_gain_pp"] = 100*(r[metric]-parent[metric])
    for table in ("primary","sensitivity"):
        grouped = {}
        for r in tables[table]:
            grouped.setdefault((r["dataset"],r["mode"],r["method"]),[]).append(r)
        rows = tables[table+"_means"] = []
        for (d,mode,method), group in grouped.items():
            require(sorted(r["seed"] for r in group)==list(SEEDS),"Missing seed")
            fields = METRICS+("sd32","worst_f1","worst_recall","delta_pp" if table=="primary" else "gain_pp")
            rows.append(dict(dataset=d,mode=mode,method=method,**means(group,fields)))
    require(len(tables["primary"])==24 and len(tables["sensitivity"])==8,"Incomplete matrix")
    return protocol,tables


def export(root,protocol,tables):
    out = root/("E46-IDS-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    out.mkdir(exist_ok=False)
    protocol["analysis_sha256"] = sha(Path(__file__))
    (out/"protocol.json").write_text(encode(protocol),encoding="utf8")
    for name,rows in tables.items():
        with (out/(name+".csv")).open("x",encoding="utf8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    files={p.name:sha(p) for p in out.iterdir()}
    archive=out.with_suffix(".zip")
    with ZipFile(archive,"x",ZIP_DEFLATED) as z:
        for name in files:
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(files))
    with ZipFile(archive) as z:
        require(all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in files.items()),"Output ZIP")
    archive.with_suffix(".zip.sha256").write_text(sha(archive),encoding="ascii")
    return archive


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    root=parser.parse_args().root
    protocol,tables=collect(root,INPUTS)
    archive=export(root,protocol,tables)
    print("PASS 24 primary, 8 extensions",sha(archive))
    print(archive)
