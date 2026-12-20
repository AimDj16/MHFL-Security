"""E6.0-V: read-only IDS evidence consolidation. No runner, training or release."""
import csv
import json
import math
import platform
import numpy as np
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import e60s as s
import e60t as t
import e60u as u
from e60m import require, sha, table, WIDTH, CAPS
from e60q import encode, digest, index, MULTI, PARTIAL

U = "E60U-PC02-STU-CZC623738D-20261219-193341-501.zip"
U_HASH = "8faac47f32bdc63b6ff917a44fd9b656cc07d62a74ab69c0f4664323ccc25702"
U_REV = "e8b93757710ae4fe961534f3d8bd08026b983d52"
POLICY_HASH = "9e697bd61390f63133cc91f314cbb6be3c60b961e718da629c6a2f344ada2c40"
RECORDS = Path(__file__).resolve().parent/"e60v_records"


def record(path,expected):
    raw=path.read_bytes().replace(b"\r\n",b"\n")
    require(digest(raw)==expected,"Decision record mismatch "+path.name)
    return json.loads(raw)


def decisions():
    policy=record(RECORDS/"frozen_decisions.json",POLICY_HASH)
    ref=policy["class_register"]
    reg=record(RECORDS/ref["file"],ref["sha256"])
    require(reg["version"]==ref["version"] and reg["status"]=="REGISTERED" and
            reg["archive"]==u.T and reg["reported_sha256"]==u.T_HASH and
            reg["commit"]==u.T_REV and reg["execution_authorised"] is False and
            policy["release_authorised"] is False,"Registration identity")
    return policy,reg


def inventory(z):
    hashes=json.loads(z.read("SHA256.json"))
    require(len(z.namelist())==len(hashes)+1 and set(z.namelist())==set(hashes)|{"SHA256.json"}
            and all(digest(z.read(n))==v for n,v in hashes.items()),"Internal inventory mismatch")
    return json.loads(z.read("verification.json"))


def snapshot(root):
    require(sha(root/U)==U_HASH and sha(root/u.T)==u.T_HASH,"U or T checksum mismatch")
    inputs=t.snapshot(root)
    with ZipFile(root/u.T) as z:
        meta=inventory(z)
        require(meta["revision"]==u.T_REV and meta["inputs"].items()<=inputs.items()
                and meta["development_only"] and not meta["release_authorised"],"T provenance")
    inputs[u.T]=u.T_HASH
    with ZipFile(root/U) as z:
        receipt=inventory(z)
    require(receipt["revision"]==U_REV and receipt["prior_evidence_unchanged"],"U provenance")
    extra=set(receipt["inputs"])-set(inputs)
    require(len(extra)==4 and all(Path(n).name==n and n.endswith(".zip") for n in extra),
            "Original clean input inventory")
    for name in sorted(extra):
        inputs[name]=sha(root/name)
        require(inputs[name]==receipt["inputs"][name],"Clean input mismatch "+name)
    require(receipt["inputs"].items()<=inputs.items(),"U parent mismatch")
    print("Verified T, U and four original clean inputs",flush=True)
    return {**inputs,U:U_HASH}


def plans(root):
    clean=s.clean_rows(root)
    expected=s.registry(clean)
    with ZipFile(root/t.S) as z:
        meta=inventory(z)
        require(meta["revision"]==t.S_REV and not meta["release_authorised"],"S revision")
        require(table(z,"clean_references.csv")==clean,"S reference drift")
        rows=table(z,"experiment_registry.csv")
        require(rows==[{k:str(v) for k,v in item.items()} for item in expected],"S registry drift")
        hosts=table(z,"workstations.csv")
        require([v["workstation"] for v in hosts]==[f"PC{i:02}" for i in range(1,9)]
                and all(v["assigned_jobs"]=="0" for v in hosts) and not table(z,"attempts.csv"),
                "S planning scope")
    return clean,rows,hosts


def bind(reg,clean,eligibility,vocab,windows):
    candidates={v["dataset"]:v for v in reg["directions"]}
    require(len(reg["directions"])==2 and set(candidates)==set(WIDTH)
            and len(eligibility)==2 and {v["dataset"] for v in eligibility}==set(WIDTH),"Dataset coverage")
    bound={}
    for e in eligibility:
        d=e["dataset"]
        pair=candidates[d]
        classes=sorted((v for v in vocab if v["dataset"]==d),key=lambda v:int(v["class_id"]))
        require([int(v["class_id"]) for v in classes]==list(range(len(classes))) and
                digest(encode([v["class_name"] for v in classes]))==e["vocabulary_sha256"],
                d+" vocabulary")
        require(e["directional_status"]==pair["status"]=="MEASURABLE" and
                e["source_id"]!=e["target_id"],d+" eligibility")
        for role in ("source","target"):
            value=pair[role]
            v=classes[value["id"]]
            require(e[role]==value["name"]==v["class_name"] and int(e[role+"_id"])==value["id"]
                    and int(e[role+"_support"])==value["support"]==int(v["support"]),
                    d+" class mismatch")
        refs=[v for v in clean if v["dataset"]==d]
        require(len(refs)==32 and all(v["development_sha256"]==e["development_sha256"]
                    for v in refs+classes),d+" split mismatch")
        items=[v for v in windows if v["dataset"]==d]
        for w in pair["clean_windows"]:
            rates=[float(v["directional_pct"]) for v in items if
                   (int(v["start"]),int(v["end"]))==(w["first"],w["last"])]
            require(len(rates)==w["histories"]==72 and all(0<=x<=100 for x in rates),
                    d+" directional coverage")
            observed=(min(rates),statistics.median(rates),max(rates))
            require(all(math.isclose(x,w[k],abs_tol=5.01e-7,rel_tol=0)
                        for x,k in zip(observed,("min_pct","median_pct","max_pct"))),
                    d+" rounded transcript mismatch")
        bound[d]=dict(version=reg["version"],direction=pair,eligibility=e,
                      evaluation_only=True,window_evidence_sha256=digest(encode(items)))
    expected={(r["clean_id"],c,l,h) for r in clean for c in
              (CAPS if r["capacity"]=="Mixed" else (r["capacity"],)) for l,h in t.p.WINDOWS}
    require(len(windows)==len(expected)==288 and
            {(v["clean_id"],v["capacity"],int(v["start"]),int(v["end"])) for v in windows}==expected,
            "Window identity mismatch")
    lookup={r["clean_id"]:r for r in clean}
    for v in windows:
        require(all(v[k]==lookup[v["clean_id"]][k] for k in ("dataset","condition","method","seed"))
                and all(v[k]==bound[v["dataset"]]["eligibility"][k] for k in ("source","target")),
                "Window provenance")
    return bound


def qualification(root,policy):
    with ZipFile(root/s.K) as k:
        selected=u.selection(index(k))
    with ZipFile(root/s.R) as z:
        inventory(z)
        refs=table(z,"references.csv")
    with ZipFile(root/U) as z:
        receipt=inventory(z)
        require(receipt["status"]=="PASS" and receipt["seed"]==42 and
                receipt["replay_rounds"]==[128,129,130] and receipt["reference_controls"]==24
                and receipt["cross_host"]==receipt["images"]=="UNTESTED" and
                receipt["release_authorised"] is False,"U scope")
        fixtures=json.loads(z.read("fixtures.json"))
        require(fixtures["distribution"]["passed"] and fixtures["distribution"]["size"]==u.N,
                "Numerical fixtures")
        runtimes=[json.loads(z.read("runtime-"+v+".json")) for v in ("8","9")]
        require(all(x["host"]==receipt["host"] and x["deterministic"] and
                    x["fedagghub"]=="0.1.0.dev"+version for x,version in zip(runtimes,("8","9"))),"Runtime identity")
        exact=json.loads(z.read("references.json"))
        require(len(refs)==2 and {v["dataset"] for v in refs}==set(exact)==set(WIDTH),"RMS coverage")
        for row in refs:
            d=row["dataset"]
            require(float(row["reference"])==exact[d]["reference"]==float(policy["clean_rms_reference"][d])
                    ==u.REF[d] and exact[d]["histories"]==12 and exact[d]["history_rounds"]==1536,
                    "RMS reference drift "+d)
        replay=[]
        for v in selected:
            name=v["experiment"]
            report=json.loads(z.read(name+".json"))
            require(all(report[k]==v[k] for k in ("experiment","method","capacity","condition","dataset"))
                    and report["runtime"]==("9" if v["method"] in MULTI else "8")
                    and int(report["seed"])==42 and report["exact_tensor_checks"]==5
                    and report["outputs_checked"]==(4 if v["method"] in PARTIAL else
                                                     3 if v["method"] in MULTI else 1),"U replay "+name)
            replay.append(name)
        require(len(replay)==receipt["replay_histories"]==16 and receipt["tensor_comparisons"]==80
                and receipt["outputs_per_checkpoint"]==40,"U totals")
    return dict(receipt=receipt,runtimes=runtimes,replay_histories=replay,clean_reference=exact,
                coverage="PC02 scoped clean replay only",migration="UNTESTED",images="SEPARATE")


def readiness(policy,rows,bound):
    design=policy["design"]
    pending=policy["unresolved"]
    require(set(design["datasets"])==set(WIDTH) and tuple(design["capacities"])==CAPS
            and {int(r["seed"]) for r in rows}==set(design["seeds"])
            and {r["method"] for r in rows}==set(design["methods"])
            and {r["condition"] for r in rows}==set(design["homogeneous"]+design["mixed"])
            and design["clients"]==sum(design["mixed_clients"])==30 and design["rounds"]==256
            and tuple(tuple(policy["evaluation"][k]) for k in ("impact_window","residual_window"))
                ==tuple(t.p.WINDOWS),"Protocol drift")
    links=[]
    for row in rows:
        a,d=row["representative"],row["dataset"]
        if a=="clean":
            continue
        require(a in design["primary"] and int(row["proportion_pct"]) in design["proportions_pct"]
                and row["schedule"]=="IDS-128+128" and str(row["release"])=="False"
                and row["execution"]=="BLOCKED" and not row["assigned_host"],"Registry scope")
        links.append(dict(protocol=policy["schema"],decision_version=policy["decision_version"],
                          decision_path="frozen_decisions.json#/unresolved/"+a,
                          development_sha256=row["development_sha256"],allocation_sha256=row["allocation_sha256"],
                          logical_id=row["logical_id"],clean_id=row["clean_id"],dataset=d,
                          representative=a,registration_id=bound[d]["version"]+"/"+d if a=="A2" else "",
                          status="HOLD",release_authorised=False))
    counts=Counter((v["dataset"],v["representative"]) for v in links)
    require(len({x["logical_id"] for x in links})==len(links)==576 and
            counts==Counter({(d,a):96 for d in WIDTH for a in ("A1","A2","A3")}),"Planning coverage")
    matrix=[dict(dataset=d,representative=a,planned=n,configuration_integrity="PASS",
                 scientific_completeness="HOLD",execution_readiness="HOLD",
                 reason=" | ".join(pending[a]+pending["common"]),released=0)
            for (d,a),n in sorted(counts.items())]
    return links,matrix


def audit(root,policy,reg):
    clean,rows,hosts=plans(root)
    with ZipFile(root/u.T) as z:
        bound=bind(reg,clean,table(z,"eligibility.csv"),table(z,"vocabulary.csv"),table(z,"windows.csv"))
    receipts=qualification(root,policy)
    links,matrix=readiness(policy,rows,bound)
    pending=dict(policy["unresolved"])
    pending["common"]=pending["common"]+["assignment evidence","production dependencies and precision",
                                       "supplementary analyses to freeze or defer"]
    scope=dict(production_revision=None,production_runtime=None,production_precision=None,
               production_sign_off=False,local_continuation_authorised=False,migration_authorised=False,
               tests="Input hashes, registry identity, class binding, scoped receipts and output readback",
               discrepancies=[],pending=pending)
    return {"frozen_decisions.json":policy,"clean_references.json":clean,
            "class_registry.json":dict(original=reg,verified_links=bound),
            "qualification_receipts.json":receipts,"outstanding_requirements.json":pending,
            "review_scope.json":scope,
            "readiness_matrix.csv":matrix,"logical_links.csv":links,"historical_slots.csv":hosts}


def publish(out,files,inputs,revision):
    out.mkdir()
    meta=dict(configuration_integrity="PASS",scientific_completeness="HOLD",execution_readiness="HOLD",
              release_authorised=False,logical_ids=640,clean=64,planned=576,class_links=192,
              assigned=0,released=0,inputs=inputs,prior_evidence_unchanged=True,
              source=sha(Path(__file__)),revision=revision,host=platform.node(),
              python=sys.version,numpy=np.__version__,utc=datetime.now(timezone.utc).isoformat())
    for name,obj in {**files,"verification.json":meta}.items():
        if name.endswith(".csv"):
            with (out/name).open("x",newline="",encoding="utf-8-sig") as f:
                w=csv.DictWriter(f,fieldnames=list(obj[0]))
                w.writeheader()
                w.writerows(obj)
        else:
            with (out/name).open("x",encoding="utf-8") as f:
                json.dump(obj,f,indent=2,sort_keys=True,allow_nan=False)
    hashes={p.name:sha(p) for p in out.iterdir()}
    manifest=dict(schema="E60V-IDS-review-v1",purpose="Review only",revision=revision,
                  release_authorised=False,records=hashes,policy_digest_lf=POLICY_HASH)
    with (out/"master_manifest.json").open("xb") as f:
        f.write(encode(manifest))
    target=out.with_suffix(".zip")
    all_hashes={**hashes,"master_manifest.json":sha(out/"master_manifest.json")}
    with ZipFile(target,"x",ZIP_DEFLATED) as z:
        for n in sorted(all_hashes):
            z.write(out/n,n)
        z.writestr("SHA256.json",encode(all_hashes))
    with ZipFile(target) as z:
        require(inventory(z)==meta and json.loads(z.read("master_manifest.json"))==manifest,"Report readback")
        for n,obj in files.items():
            actual=table(z,n) if n.endswith(".csv") else json.loads(z.read(n))
            expected=[{k:str(v) for k,v in r.items()} for r in obj] if n.endswith(".csv") else obj
            require(actual==expected,"Output drift "+n)
    h=sha(target)
    with Path(str(target)+".sha256").open("x") as f:
        print(h,target.name,file=f)
    return target,h


def run(root,out,revision):
    require(out.parent==root and not out.exists() and not out.with_suffix(".zip").exists()
            and not out.with_suffix(".zip.sha256").exists(),"Require fresh output path")
    policy,reg=decisions()
    before=snapshot(root)
    try:
        files=audit(root,policy,reg)
    finally:
        require(snapshot(root)==before and decisions()==(policy,reg),"Input drift. No publication.")
    path,h=publish(out,files,before,revision)
    print("PASS | 640 IDs | 64 references | 576 plans | 192 A2 links | 0 released")
    print("Scientific completeness HOLD | Execution readiness HOLD")
    print(path,"SHA256",h)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
