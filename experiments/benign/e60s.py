"""E6.0-S. Immutable IDS planning snapshot. No training, dispatch or release."""
import csv
import json
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from e60m import HI, K, read_populations, require, sha, table
from e60q import PINS, digest, encode, index
from e60r import snapshot

R = "E60R-20261219-180228-718694.zip"
R_HASH = "19be65937c79337e31757981afd185f504992f9e6022e927d3c8648cdd3920d3"
R_REV = "316e1bf127280733d68a77e9bbf1efef546d2798"
Q = "E60Q-PC02-STU-CZC623738D-20261219-171737-902"
SCHEMA = "E60S-IDS-v1"
ATTEMPTS = ("logical_id","attempt_id","parent_attempt","host","revision","config_sha256",
            "started_utc","ended_utc","last_verified_round","checkpoint_sha256",
            "status","reason","evidence_sha256","backup_receipt")
BLOCKERS = {
    "common": ["signed_off_configuration","runtime_clean_control","restart_qualification",
               "evidence_and_reporting_checks","backup_route_verification"],
    "A1": ["record_exposure_specification"],
    "A2": ["record_exposure_specification","dataset_class_registration"],
    "A3": ["dataset_setting_registration","numerical_qualification"],
}
FIELDS = ("dataset","seed","condition","method","capacity")


def verify_inputs(root):
    require(sha(root/R) == R_HASH, "E6.0-R archive checksum mismatch")
    inputs = snapshot(root)
    with ZipFile(root/R) as z:
        hashes = json.loads(z.read("SHA256.json"))
        require(set(hashes) == {"verification.json","controls.csv","references.csv","windows.csv"}
                and len(z.namelist()) == 5 and all(digest(z.read(n)) == h for n,h in hashes.items()),
                "R inventory mismatch")
        meta = json.loads(z.read("verification.json"))
        require(meta["commit"] == R_REV and meta["clean_only"] is True and
                meta["rows"] == {"references":2,"controls":24,"windows":720}, "R provenance")
        # R was produced on Windows. Compare paths portably.
        pinned = {k.replace(chr(92),"/"):v for k,v in meta["inputs"].items()}
        observed = {k.replace(chr(92),"/"):v for k,v in inputs.items()}
        require(Q+"/SHA256SUMS.txt" in pinned and pinned.items() <= observed.items(),
                "R input provenance or Q inventory changed")
    print("Verified", R, flush=True)
    return {**observed, R:R_HASH}


def clean_rows(root):
    with ZipFile(root/HI) as hi, ZipFile(root/K) as k:
        _, provenance = read_populations(hi,k)
        rows = index(k)
    folder = root/Q
    receipt = json.loads((folder/"verification.json").read_bytes())
    reports = {x["experiment"]:x for x in receipt["reports"]}
    require(len(receipt["reports"]) == len(reports) == 64 and
            set(reports) == {x["experiment"] for x in rows}, "Invalid Q coverage")
    by_id = {p["experiment"]:p for p in provenance}
    clean = []
    for row in rows:
        name = row["experiment"]
        archive = K if row["archive"] == "E60K" else HI
        report = reports[name]
        require(report["file"] == name+".zip" and Path(name).name == name
                and report["method"] == row["method"], "Q identity mismatch")
        with ZipFile(folder/report["file"]) as z:
            manifest = json.loads(z.read("manifest.json"))
        require(manifest["row"] == row and manifest["source_sha256"] == PINS[archive]
                and manifest["transition"] == [128,129] and manifest["reconstructed"] is True
                and set(manifest["checkpoints"]) == set(map(str,range(257)))
                and manifest["env"]["host"] == receipt["host"]
                and digest(encode({k:v for k,v in manifest.items() if k!="env"})) == report["content"],
                "Q provenance mismatch "+name)
        clean.append(dict(clean_id=name,**{k:row[k] for k in FIELDS},
                          regime=by_id[name]["regime"],archive=archive,archive_sha256=PINS[archive],
                          allocation_sha256=row["allocation"],initial_sha256=row["initial"],
                          development_sha256=manifest["development_sha256"],
                          q_content_sha256=report["content"],q_host=receipt["host"]))
    return clean


def registry(clean):
    require(len(clean) == len({r["clean_id"] for r in clean}) == 64, "Clean identity")
    result = []
    for r in sorted(clean,key=lambda v:v["clean_id"]):
        for kind, percent in [("clean",0)]+[(k,p) for k in ("A1","A2","A3") for p in (10,20,30)]:
            existing = kind == "clean"
            logical = f'{SCHEMA}-{r["clean_id"]}-{kind}-{percent:02}'
            result.append(dict(logical_id=logical,**r,representative=kind,proportion_pct=percent,
                               schedule="clean-256" if existing else "IDS-128+128",
                               config_version="archived" if existing else "PENDING",
                               assigned_host="",execution="REFERENCE" if existing else "BLOCKED",
                               evidence="VERIFIED_REFERENCE" if existing else "PENDING",
                               backup="UNVERIFIED",release=False,
                               blockers="" if existing else "|".join(BLOCKERS["common"]+BLOCKERS[kind])))
    validate(clean,result)
    return result


def validate(clean,rows):
    lookup = {x["clean_id"]:x for x in clean}
    require(len(lookup) == 64 and len(rows) == len({r["logical_id"] for r in rows}) == 640,
            "Invalid experiment count or duplicate ID")
    expected = {("clean",0)} | {(a,p) for a in ("A1","A2","A3") for p in (10,20,30)}
    seen = set()
    for row in rows:
        k = row["clean_id"]
        require(k in lookup and all(row[f] == v for f,v in lookup[k].items()), "Wrong clean link")
        pair = (row["representative"],row["proportion_pct"])
        require(pair in expected and (k,pair) not in seen and row["release"] is False
                and not row["assigned_host"], "Invalid planning row")
        seen.add((k,pair))
    require(len(seen)==640, "Incomplete plan")


def audit(root):
    clean = clean_rows(root)
    rows = registry(clean)
    hosts = [dict(workstation=f"PC{i:02}",observed_host=clean[0]["q_host"] if i==2 else "",
                  historical_ids_control="E60Q_128_129" if i==2 else "UNVERIFIED",
                  current_runtime="PENDING",migration="UNVERIFIED",assigned_jobs=0)
             for i in range(1,9)]
    readiness = dict(scope="IDS primary only",schema=SCHEMA,counts=dict(Counter(
        r["representative"] for r in rows)),planned=576,assigned=0,release_authorised=False,
        blockers=BLOCKERS,images="separate qualification",attempts="initial empty ledger",
        hosts="PC01-PC08 are planning slots. Only the historical Q host is evidenced.",
        stage="8A registry only")
    return {"clean_references":clean,"experiment_registry":rows,"workstations":hosts,
            "attempts":[]},readiness


def publish(out,tables,readiness,inputs,revision):
    out.mkdir()
    for name,rows in tables.items():
        fields = list(rows[0]) if rows else list(ATTEMPTS)
        file = out/(name+".csv")
        with file.open("x",encoding="utf-8-sig",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with file.open(encoding="utf-8-sig",newline="") as f:
            reader = csv.DictReader(f)
            require(reader.fieldnames == fields and list(reader) ==
                    [{k:str(v) for k,v in r.items()} for r in rows], "CSV readback "+name)
    verification = dict(schema=SCHEMA,revision=revision,inputs=inputs,host=platform.node(),
                        created_utc=datetime.now(timezone.utc).isoformat(),source=sha(Path(__file__)),
                        python=sys.version,rows={k:len(v) for k,v in tables.items()},
                        prior_inputs_unchanged=True,training_performed=False,release_authorised=False)
    for name,obj in (("readiness",readiness),("verification",verification)):
        with (out/(name+".json")).open("x",encoding="utf-8") as f:
            json.dump(obj,f,indent=2,sort_keys=True)
    hashes = {p.name:sha(p) for p in out.iterdir()}
    target = out.with_suffix(".zip")
    with ZipFile(target,"x",ZIP_DEFLATED) as z:
        for name in sorted(hashes):
            z.write(out/name,name)
        z.writestr("SHA256.json",encode(hashes))
    with ZipFile(target) as z:
        require(json.loads(z.read("SHA256.json"))==hashes and
                all(digest(z.read(n))==h for n,h in hashes.items()), "Report readback")
    checksum = sha(target)
    with Path(str(target)+".sha256").open("x") as f:
        print(checksum,target.name,file=f)
    return target,checksum


def run(root,revision):
    out = root/("E60S-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    before = verify_inputs(root)
    try:
        tables,readiness = audit(root)
    finally:
        require(verify_inputs(root) == before, "Prior evidence changed. Hold registry.")
    target,h = publish(out,tables,readiness,before,revision)
    print("PASS | 64 verified references | 576 planned | 640 unique IDs | 0 released")
    print("A1 192 | A2 192 | A3 192 | PC01-PC08 inventory slots only")
    for group,missing in BLOCKERS.items():
        print(group, "pending:", ", ".join(missing))
    print("Report",target,"SHA256",h)
    return target


if __name__ == "__main__":
    run(Path(sys.argv[1]),sys.argv[2])
