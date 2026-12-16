"""Read-only paired development evaluation. No training, filtering or GPU required."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean
from zipfile import ZipFile, ZIP_DEFLATED

CONDITIONS = ("HOMO", "HS", "HM", "HSM")
SEEDS = (42, 211)
LEVELS = (10, 20, 30)
ROUNDS = tuple(range(1, 33))
BASE_CASES = {(a, p) for a in ("label", "gaussian", "sign") for p in LEVELS}
METRICS = ("macro_f1", "accuracy", "source_recall", "tmr", "asr")
COLUMNS = ("metric", "scenario", "percent", "seed", "condition")
STATS = ("clean_final4", "observed_final4", "effect_pp", "round32_pp", "mean32_pp")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_csv(stream):
    reader = csv.DictReader(stream)
    require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
            "Missing or duplicate column names")
    for row in reader:
        require(None not in row and None not in row.values(), "Malformed row")
        yield row


def convert(rows, dataset, native=False):
    """Normalise paired rows. Legacy C1/C2 are alternative controls, never FedAvg."""
    for r in rows:
        if "defence" in r:
            require(r["defence"] == "none", "Defended data excluded")
        if "control" in r and not native:
            require(set(r) in (set("seed dist control width attack percent round clean observed drop_pp".split()),
                               set("seed distribution control round attack percent width clean_f1 attacked_f1 f1_drop".split())),
                    "Unknown legacy schema")
            require(dataset == "ton-iot", "Legacy control CSV requires ton-iot")
            if r["control"] in ("C1", "C2"):
                continue
            require(r["control"] == "C0" and r["width"] == "32", "Unexpected control")
            cond = {"iid": "HM", "skew": "HSM"}[r.get("dist", r.get("distribution"))]
            kind, metric = r["attack"], "macro_f1"
            clean = r.get("clean", r.get("clean_f1"))
            obs = r.get("observed", r.get("attacked_f1"))
        else:
            cond, kind = r["condition"], r["scenario"]
            metric = "macro_f1" if native else r["metric"]
            if not native:
                require((r["dataset"], r["defence"], r["split"]) ==
                        (dataset, "none", "development"), "Unexpected dataset, defence or split")
                require(r["aggregation"] == ("FedAvg" if cond in CONDITIONS[:2] else "FedRolex"),
                        "Condition/aggregation mismatch")
            clean, obs = r["clean"], r["observed"]
        yield (metric, kind, int(r["percent"]), int(r["seed"]), cond,
               int(r["round"]), float(clean), float(obs))


def extract(path, dataset, baseline=None):
    """Read directly from archives without extracting files or executing their contents."""
    if path.suffix.lower() == ".csv":
        require(baseline is None, "--baseline applies only to ToN-IoT feature ZIPs")
        with path.open(encoding="utf-8-sig", newline="") as f:
            yield from convert(read_csv(f), dataset)
        return
    with ZipFile(path) as z:
        require(len(z.namelist()) == len(set(z.namelist())), "Duplicate archive names")
        if dataset == "fashion-mnist":
            require(baseline is None, "Fashion P1 already contains its controls")
            m = json.loads(z.read("manifest.json"))
            require(m["source"] == "Fashion-MNIST" and m["defence"] is False
                    and m["propagated"] is True and m["full_participation"] is True
                    and m["rounds"] == 32 and m["seeds"] == list(SEEDS), "Unexpected Fashion protocol")
            with io.TextIOWrapper(z.open("curves.csv"), encoding="utf-8-sig") as f:
                rows = list(convert(read_csv(f), dataset, native=True))
                expected = {(kind, pct, seed, cond) for kind,pct in BASE_CASES | {("clean",0)}
                            for seed in SEEDS for cond in CONDITIONS}
                require({row[1:5] for row in rows} == expected, "Incomplete Fashion P1 grid")
                yield from rows
            return
        require(dataset == "ton-iot" and baseline, "Supply --baseline benign-e13.zip")
        run = json.loads(z.read("run.json"))
        require(run["propagated"] is True, "Expected propagated trajectories")
        with ZipFile(baseline) as b:
            for seed in SEEDS:
                for dist, cond in (("iid", "HM"), ("skew", "HSM")):
                    name = f"{seed}-{dist}-C0.jsonl"
                    raw = b.read(name)
                    require(hashlib.sha256(raw).hexdigest() == run["hashes"]["e13/"+name],
                            "Baseline fingerprint mismatch")
                    old = list(map(json.loads, raw.splitlines()))
                    current = list(map(json.loads, z.read("features/"+name).splitlines()))
                    for i, ref, row in zip(ROUNDS, old, current, strict=True):
                        scores = row["dev_f1_after"]
                        require(i == row["round"] == ref["round"] and
                                scores["clean-0"] == ref["dev_f1_after"], "Unmatched clean reference")
                        for key, values in scores.items():
                            kind, pct = key.rsplit("-", 1)
                            yield ("macro_f1", kind, int(pct), seed, cond, i,
                                   scores["clean-0"]["32"], values["32"])


def evaluate(rows):
    """Reject partial runs. Keep absent runs explicit and never impute their effects."""
    series = defaultdict(dict)
    refs = {}
    for metric, kind, pct, seed, cond, i, clean, obs in rows:
        key = metric, kind, pct, seed, cond
        require(metric in METRICS and cond in CONDITIONS and seed in SEEDS and i in ROUNDS,
                f"Invalid protocol {key} round {i}")
        require(kind and kind.isidentifier() and
                (pct == 0 if kind == "clean" else pct in LEVELS), f"Invalid scenario {key}")
        require(all(math.isfinite(v) and 0 <= v <= 1 for v in (clean, obs)), "Invalid rate")
        require(i not in series[key], f"Duplicate round {key} {i}")
        ref = metric, seed, cond, i
        require(refs.setdefault(ref, clean) == clean, f"Inconsistent clean reference {ref}")
        require(kind != "clean" or clean == obs, "Clean replay differs")
        series[key][i] = clean, obs
    require(any(k[1] != "clean" for k in series), "No affected trajectories")
    for key, curve in series.items():
        require(set(curve) == set(ROUNDS), f"Incomplete trajectory {key}")
        require((key[0], "clean", 0, *key[3:]) in series, f"Missing clean trajectory {key}")

    paired, curves, coverage, summary, contrasts = [], [], [], [], []
    cases = {(m, k, p) for m,k,p,_,_ in series if k != "clean"}
    cases.update(("macro_f1", k, p) for k,p in BASE_CASES)
    for m,k,p in sorted(cases):
        by_condition = defaultdict(list)
        for seed in SEEDS:
            effects = {}
            for cond in CONDITIONS:
                key = m,k,p,seed,cond
                row = dict(zip(COLUMNS, key))
                coverage.append(dict(**row, status="present" if key in series else "missing"))
                if key not in series:
                    continue
                clean, obs = zip(*(series[key][i] for i in ROUNDS))
                # More errors or less utility both produce a positive signed effect.
                sign = -1 if m in ("tmr", "asr") else 1
                delta = [sign * 100 * (a-b) for a,b in zip(clean, obs)]
                for i,a,b,d in zip(ROUNDS, clean, obs, delta):
                    curves.append(dict(**row, round=i, clean=a, observed=b, effect_pp=d))
                vals = mean(clean[-4:]), mean(obs[-4:]), mean(delta[-4:]), delta[-1], mean(delta)
                paired.append(dict(**row, **dict(zip(STATS, vals))))
                by_condition[cond].append(vals)
                effects[cond] = vals[2]
            def diff(a, b):
                return effects[a]-effects[b] if a in effects and b in effects else None
            iid, skew = diff("HM","HOMO"), diff("HSM","HS")
            contrasts.append(dict(metric=m, scenario=k, percent=p, seed=seed,
                                  hm_minus_homo_pp=iid, hsm_minus_hs_pp=skew,
                                  hs_minus_homo_pp=diff("HS","HOMO"),
                                  hsm_minus_hm_pp=diff("HSM","HM"),
                                  interaction_pp=None if None in (iid,skew) else skew-iid))
        for cond in CONDITIONS:
            vals = by_condition[cond]
            fields = [mean(col) for col in zip(*vals)] if len(vals)==2 else [None]*len(STATS)
            summary.append(dict(metric=m, scenario=k, percent=p, condition=cond,
                                seeds_present=len(vals), **dict(zip(STATS, fields))))
    return dict(paired=paired, curves=curves, coverage=coverage, summary=summary, contrasts=contrasts)


def run(paths, dataset, output, baseline=None):
    require(output.suffix.lower()==".zip" and not output.exists(), "Choose a new ZIP filename")
    require(not baseline or (dataset=="ton-iot" and any(p.suffix.lower()==".zip" for p in paths)),
            "Baseline requires a ToN-IoT feature ZIP")
    sources = [*paths] + ([baseline] if baseline else [])
    before = [digest(p) for p in sources]
    results = evaluate(row for path in paths for row in extract(
        path, dataset, baseline if path.suffix.lower()==".zip" else None))
    require(before == [digest(p) for p in sources], "Input changed while reading")
    missing = sum(r["status"]=="missing" for r in results["coverage"])
    manifest = dict(dataset=dataset, defence="none", split="development", rounds=32,
                    final_window=[29,32], seeds=SEEDS, missing=missing,
                    evaluator_sha256=digest(Path(__file__)),
                    inputs=[dict(file=p.name,sha256=h) for p,h in zip(sources,before)])
    with ZipFile(output, "x", ZIP_DEFLATED) as z:
        z.writestr("manifest.json",json.dumps(manifest,indent=2))
        for name, records in results.items():
            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
            z.writestr(name+".csv",buf.getvalue())
    with ZipFile(output) as z:
        require(z.testzip() is None, "Invalid output archive")
    print(f"{len(results['paired'])} paired trajectories, {missing} missing. {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--dataset", required=True, choices=("ton-iot","fashion-mnist","cifar10"))
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run(args.inputs, args.dataset, args.output, args.baseline)
