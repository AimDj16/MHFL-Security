"""Read the pinned history and working tree. Never fetch, check out or import a study."""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

from rc02_dependencies import _read


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    proc = subprocess.run(["git", "--no-optional-locks", "--no-replace-objects", "-C", str(root), *args],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode:
        raise ValueError(f"Git {args[0]} failed. Use a clean, non-shallow clone with all branches.")
    return proc.stdout.decode("utf-8").strip("\r\n")


def tree(root, ref):
    entries = {}
    for line in git(root, "ls-tree", "-r", "-z", ref).split("\0"):
        if line:
            meta, name = line.split("\t", 1)
            mode, kind, oid = meta.split()
            require(kind == "blob" and mode in ("100644", "100755"), "Non-regular entry " + name)
            entries[name] = mode + ":" + oid
    return entries


def fingerprint(root, paths):
    """The 281 original objects are UTF-8 text. Only CRLF is canonicalised."""
    return {p: hashlib.sha256(_read(root, p).encode("utf-8")).hexdigest() for p in sorted(paths)}


def content_id(hashes):
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode("ascii")).hexdigest()


def check_checkout(root, source):
    base = source["baseline_commit"]
    require(git(root, "rev-parse", "--is-shallow-repository") == "false", "Shallow clone")
    require(not git(root, "status", "--porcelain", "--untracked-files=all"), "Dirty checkout")
    revision = git(root, "rev-parse", "HEAD")
    git(root, "merge-base", "--is-ancestor", base, revision)
    original, current = tree(root, base), tree(root, revision)
    require(len(original) == source["baseline_files"] and original.items() <= current.items(),
            "Historical path, file mode or blob changed")
    extras = sorted(set(current)-set(original))
    require(all(p.startswith("tools/rc02/") or p == "docs/audits/RC02.md" for p in extras),
            "Unexpected files outside RC-02")
    require(len({p.casefold() for p in current}) == len(current), "Case-insensitive path collision")
    hashes = fingerprint(root, original)
    require(content_id(hashes) == source["file_manifest_sha256_lf"], "Baseline content mismatch")
    return dict(head=revision, baseline=base, baseline_files=hashes, added_paths=extras,
                remote_refs=remote_refs(root))


def remote_refs(root):
    lines = git(root, "for-each-ref", "--format=%(refname:strip=3) %(objectname)", "refs/remotes/origin")
    return {name: oid for name, oid in (line.split(" ") for line in lines.splitlines()) if name != "HEAD"}


def classify(base, common, other):
    """Compare all three blob/mode identities. This is not a textual conflict detector."""
    result = {}
    for p in sorted(common.keys() | other.keys()):
        old, left, right = common.get(p), base.get(p), other.get(p)
        if old == right:
            continue
        if left == right:
            state = "SAME_CONTENT"
        elif left != old:
            state = "BOTH_CHANGED"
        elif right is None:
            state = "REMOVED_ON_SIDE"
        elif left is None:
            state = "SIDE_ONLY"
        else:
            state = "MODIFIED_ON_SIDE"
        result[p] = dict(state=state, baseline=left, ancestor=old, side=right)
    return result


def branches(root, source, checkout):
    refs, issues, special = [], [], {}
    base = source["baseline_commit"]
    remotes = checkout["remote_refs"]
    parents = {}
    for line in git(root, "rev-list", "--all", "--parents").splitlines():
        oid, *rest = line.split()
        parents[oid] = rest

    def lineage(oid):
        remaining, seen = [oid], set()
        while remaining:
            current = remaining.pop()
            if current not in seen:
                seen.add(current)
                remaining.extend(parents[current])
        return seen

    baseline = lineage(base)
    cache = {}

    def entries(oid):
        if oid not in cache:
            cache[oid] = tree(root, oid)
        return cache[oid]

    names = {r["branch"] for r in source["refs"]}
    require(len(names) == len(source["refs"]), "Duplicate branch in snapshot")
    for record in source["refs"]:
        name, tip, common = (record[k] for k in ("branch", "tip", "common"))
        require(all(re.fullmatch("[0-9a-f]{40}", x) for x in (tip, common)), "Invalid commit ID")
        actual = remotes.get(name)
        ref_status = "MATCH" if actual == tip else "MOVED" if actual else "MISSING_REF"
        row = dict(branch=name, pinned=tip, observed=actual, ref_status=ref_status,
                   common=common, unique_commits=record["unique"])
        refs.append(row)
        if ref_status != "MATCH":
            issues.append(name + " " + ref_status)
        if tip not in parents:
            row["history"] = "OBJECT_UNAVAILABLE"
            issues.append(name + " unavailable in this clone")
            continue
        ancestry = lineage(tip)
        require(common in baseline & ancestry and
                len(ancestry-baseline) == record["unique"] and
                len(baseline-ancestry) == record["base_only"], "History discrepancy " + name)
        row["history"] = "IN_BASE" if tip in baseline else "OUTSIDE_BASE"
        if tip in baseline:
            continue
        require(common in git(root, "merge-base", "--all", base, tip).splitlines(),
                "Merge base discrepancy " + name)
        changes = classify(entries(base), entries(common), entries(tip))
        row["changes"] = changes
        expected = {pair[1] for pair in record.get("changes", [])}
        if set(changes) != expected:
            issues.append(name + " GitHub comparison differs from git ls-tree")
        for path, item in changes.items():
            if item["state"] != "SAME_CONTENT":
                special.setdefault(path, {})[name] = item["state"]
    extras = sorted(set(remotes) - names)
    unseen = [b for b in extras if remotes[b] != checkout["head"]]
    if unseen:
        issues.append("Additional remote branches outside snapshot: " + ", ".join(unseen))
    missing = [p for p in special if p not in entries(base)]
    overlap = [p for p in special if "BOTH_CHANGED" in special[p].values()]
    if special:
        issues.append("Historical differences require review. Do not infer that every path should be merged.")
    return dict(refs=refs, extra_refs=extras, differences=special, issues=issues,
                counts=dict(snapshot=len(refs), matching=sum(r["ref_status"]=="MATCH" for r in refs),
                            outside=sum(r.get("history")=="OUTSIDE_BASE" for r in refs),
                            unavailable=sum(r.get("history")=="OBJECT_UNAVAILABLE" for r in refs)),
                absent_from_baseline=sorted(missing), both_changed=sorted(overlap))


def decision_audit(root, source, evidence):
    pins = source["decision_records_sha256_lf"]
    require(fingerprint(root, pins) == pins, "Decision record drift")
    def read(path):
        return json.loads(_read(root, path))
    ids_folder = "experiments/benign/e60v_records/"
    docs = "docs/methodology/"
    ids = read(ids_folder + "frozen_decisions.json")
    image = read(docs + "IMAGE192_POLICY.json")
    registration = read(docs + "A1_IMAGE_REGISTRATION.json")
    plan = read("configs/studies/images/IMG-PARAM-QUAL-v1.json")
    ref = ids["class_register"]
    require(pins[ids_folder + ref["file"]] == ref["sha256"] and
            read(ids_folder + ref["file"])["version"] == ref["version"], "IDS register mismatch")
    require(ids["design"]["rounds"] == image["ids_record"]["rounds_unchanged"] == 256
            and ids["release_authorised"] is False, "IDS decision scope")
    require(image["document_sha256_lf"] == pins[docs + "IMAGE192_POLICY.md"]
            and image["rounds"] == registration["rounds"] == 192
            and image["execution_authorised_by_document"] is False
            and image["reserved_test_access"] is False, "Image policy scope")
    require(image["datasets"] == registration["datasets"] == plan["datasets"]
            and image["seeds"] == registration["seeds"] == plan["confirmatory_seeds"] == ids["design"]["seeds"]
            and plan["status"] == "PROPOSED_NOT_EXECUTABLE", "Study lineage")
    for link in plan["frozen_references"].values():
        require(pins[link["path"]] == link["sha256"], "Referenced document changed")
    anchors = image["evidence"]
    for record in [anchors, *anchors["sources"]]:
        require(evidence[record["archive"]] == record["sha256"], "Image evidence pin mismatch")
    audit = ast.parse(_read(root, "experiments/benign/image_mnop/audit.py"))
    windows, = [ast.literal_eval(n.value) for n in audit.body if isinstance(n, ast.Assign)
                and getattr(n.targets[0], "id", None) == "WINDOWS"]
    issues = []
    if (129, 160) not in windows:
        issues.append("The PC02 temporal extension is not in the MNOP window list. Preserve its original source separately.")
    for p in (ids["source_record"]["file"], "MHFL_Stages_2_to_6D6_Frozen.md"):
        if not (root / p).is_file():
            issues.append("External decision record not in checkout: " + p)
    if image["clean_evidence_status"] == "PARTIAL":
        issues.append("The image freeze records partial evidence. Later results need separate verification.")
    return dict(status="MATCH", documents=len(pins), issues=issues,
                ids_version=ids["decision_version"], ids_rounds=ids["design"]["rounds"],
                ids_external_record=ids["source_record"], image_policy=image["policy_id"],
                image_parent_decision=image["ids_record"], image_rounds=image["rounds"],
                image_evidence_at_freeze=anchors["observed"], image_expected=anchors["expected"],
                image_windows=windows, proposal_status=plan["status"],
                decision_records_sha256_lf=pins, release_authorised=False)
