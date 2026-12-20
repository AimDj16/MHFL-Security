"""RC-02 historical evidence inventory. No extraction, deserialisation or writes."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from collections import Counter
from pathlib import Path


def _check(ok, reason):
    if not ok:
        raise ValueError(reason)


def _name(s):
    # Reject path separators, alternate streams and ambiguous Windows names on all hosts.
    _check(s and s not in (".", "..") and not s.endswith((" ", ".")) and
           not re.search(r'[<>:"/\\|?*\x00-\x1f]', s) and
           not re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?", s),
           "Invalid evidence name")
    return s


def _safe(path, directory=False):
    s = path.lstat()
    _check(not stat.S_ISLNK(s.st_mode) and
           not getattr(s, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
           "Link, junction or reparse point refused")
    _check((stat.S_ISDIR if directory else stat.S_ISREG)(s.st_mode), "Wrong entry type")
    return s


def _identity(s):
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


def _read(path, before, keep=False):
    h = hashlib.sha256()
    payload = bytearray()
    with path.open("rb") as stream:
        _check(_identity(before) == _identity(os.fstat(stream.fileno())), "Changed before read")
        while block := stream.read(1024 * 1024):
            h.update(block)
            if keep:
                _check(len(payload) + len(block) <= 8 * 1024 * 1024, "Oversized receipt")
                payload.extend(block)
    _check(_identity(before) == _identity(_safe(path)), "Changed during read")
    return h.hexdigest(), bytes(payload)


def _q_directory(folder, raw):
    # Only called after the inventory itself matches its externally pinned digest.
    hashes = {}
    for line in raw.decode("utf-8-sig").splitlines():
        sha, sep, member = line.partition("  ")
        _check(sep and re.fullmatch("[0-9a-fA-F]{64}", sha), "Malformed Q inventory")
        hashes[_name(member)] = sha.lower()
    _check(len(hashes) == len(raw.decode("utf-8-sig").splitlines()) ==
           len({n.casefold() for n in hashes}), "Duplicate Q entry")
    _check("verification.json" in hashes and "SHA256SUMS.txt" not in hashes, "Missing Q verification")
    names = set(hashes) | {"SHA256SUMS.txt"}
    _check({p.name for p in folder.iterdir()} == names, "Q directory membership mismatch")
    for name, expected in hashes.items():
        path = folder / name
        actual, payload = _read(path, _safe(path), name == "verification.json")
        _check(actual == expected, f"Q digest mismatch for {name}")
        if name == "verification.json":
            receipt = json.loads(payload)
    reports = receipt["reports"]
    _check(receipt["status"] == "PASS" and len(reports) == 64 and
           len({r["file"] for r in reports}) == 64 and
           all(r["file"] == r["experiment"] + ".zip" and
               r["file"] in hashes and hashes[r["file"]] == r["sha256"] for r in reports),
           "Invalid Q report coverage")
    _check({p.name for p in folder.iterdir()} == names, "Q directory changed")
    return {"checked_files": len(hashes), "reports": len(reports)}


def audit(results: Path, expected: dict[str, str], full: bool = False) -> dict:
    """Inventory one local results root. Only pinned files are eligible for hashing."""
    root = Path(results).absolute()
    issues, records, extras = [], [], []
    known = set()
    report = {
        "mode": "FULL" if full else "METADATA",
        "scope": "Local pins only. Extra entries are unverified. No archive extraction, "
                 "checkpoint validation, backup verification or runtime approval.",
        "issues": issues, "records": records, "extras": extras,
    }
    try:
        for folder in (*reversed(root.parents), root):
            _safe(folder, directory=True)
        listing = {p.name: p for p in root.iterdir()}
    except (OSError, ValueError) as exc:
        issues.append(f"Results directory unavailable ({type(exc).__name__})")
        report.update(status="HOLD", counts={"expected": len(expected), "checked": 0})
        return report

    if not expected:
        issues.append("No evidence pins supplied")
    for rel, digest in sorted(expected.items()):
        row = {"name": rel, "expected_sha256": digest}
        records.append(row)
        try:
            parts = [_name(n) for n in rel.replace(chr(92), "/").split("/")]
            _check(len(parts) == 1 or (len(parts) == 2 and parts[0].startswith("E60Q-")
                                      and parts[1] == "SHA256SUMS.txt"), "Unsupported evidence path")
            _check(re.fullmatch("[0-9a-fA-F]{64}", digest), "Invalid digest pin")
            _check(parts[0].casefold() not in known, "Duplicate evidence pin")
            known.add(parts[0].casefold())
            if len(parts) == 2:
                _safe(root / parts[0], directory=True)
            path = root.joinpath(*parts)
            st = _safe(path)
            row.update(bytes=st.st_size, mtime_ns=st.st_mtime_ns)
            _check(st.st_size > 0, "Empty evidence file")
            if not full:
                row["status"] = "PRESENT_UNVERIFIED"
                continue
            actual, payload = _read(path, st, len(parts) == 2)
            row["sha256"] = actual
            _check(actual == digest.lower(), "Digest mismatch")
            if len(parts) == 2:
                row["q_inventory"] = _q_directory(path.parent, payload)
            row["status"] = "MATCH"
        except FileNotFoundError:
            row["status"] = "MISSING"
            issues.append(f"{rel} missing from local results or changed during inspection")
        except OSError as exc:
            row["status"] = "UNREADABLE"
            issues.append(f"{rel} unreadable ({type(exc).__name__})")
        except (ValueError, KeyError, TypeError, RecursionError) as exc:
            row["status"] = "INVALID"
            issues.append(f"{rel} failed verification ({exc})")

    for name, path in sorted(listing.items()):
        if name.casefold() in known:
            continue
        if not name.lower().startswith(("e", "image", "mhfl", "img", "a1", "a2", "a3")):
            continue
        try:
            mode = path.lstat().st_mode
            directory = stat.S_ISDIR(mode)
            st = _safe(path, directory)
            state = "UNVERIFIED"
            if name.lower().endswith((".partial", ".tmp", ".part")):
                state = "PARTIAL_NAME"
            elif directory and name + ".zip" not in listing:
                state = "DIRECTORY_WITHOUT_LOCAL_ZIP"
            extras.append({"name": name, "kind": "directory" if directory else "file",
                           "bytes": None if directory else st.st_size, "status": state})
        except (OSError, ValueError):
            extras.append({"name": name, "status": "SKIPPED_LINK_OR_UNREADABLE"})

    counts = Counter(r["status"] for r in records)
    report["counts"] = dict(expected=len(expected), checked=counts["MATCH"], extras=len(extras),
                            by_status=dict(counts))
    report["status"] = ("FAIL" if counts["INVALID"] else "HOLD" if issues else
                        "PASS" if full else "INVENTORY_ONLY")
    return report
