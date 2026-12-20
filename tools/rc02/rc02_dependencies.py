"""RC-02 dependency inventory. Does not import study code, run pip or query CUDA."""
from __future__ import annotations

import ast
from collections import Counter
import importlib.metadata as metadata
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tomllib


# The pilot, historical image jobs and isolated KD environment use different pins.
PILOT = ("requirements.txt", "requirements-datahub.txt")
ENV_DIR = "configs/env-locks/"
CLEAN_FILES = {
    "experiments/benign/run_night192.ps1": {"hub": "ai-security-datahub", "fed": "fedagghub"},
    "experiments/benign/run_e60u.ps1": {"pin": "fedagghub"},
    "experiments/benign/image_fl.py": {"dh": "ai-security-datahub"},
}
EXTERNAL = {"datahub": "ai-security-datahub", "sklearn": "scikit-learn",
            "PIL": "Pillow", "cv2": "opencv-python", "yaml": "PyYAML"}
CLEAN_MODULES = {"kd192", "rolex_phase", "frozen_rolex"}
NAME = r"([A-Za-z0-9][A-Za-z0-9_.-]*)"
VERSION = r"([A-Za-z0-9][A-Za-z0-9.+!_-]*)"


def _read(root, name):
    # Only regular files below the supplied checkout, including on NTFS.
    path = root
    for part in PurePosixPath(name).parts:
        if part in ("", ".", "..") or any(c in part for c in ":/\\"):
            raise ValueError("Invalid path")
        path = path / part
        info = path.lstat()
        if (stat.S_ISLNK(info.st_mode) or
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError("Link or reparse point")
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("Expected regular file")
    return path.read_bytes().replace(b"\r\n", b"\n").decode("utf-8")


def _pins(text, source, paths, issues):
    """Only record allowlisted pin fields. Never copy a URL, option or raw line."""
    values = {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        version = re.fullmatch(NAME + r"\s*==\s*" + VERSION, line)
        commit = re.fullmatch(NAME + r"\s*@\s*git\+https://\S+@([0-9a-fA-F]{40})", line)
        if version or commit:
            key, value = (version or commit).groups()
            key = re.sub(r"[-_.]+", "-", key).lower()
            if key in values:
                issues.append(f"Repeated requirement in {source} line {n}")
            values[key] = {"commit" if commit else "version": value}
        elif line == "-r requirements.txt" and "requirements.txt" in paths:
            continue
        else:
            issues.append(f"Unparsed or unpinned requirement in {source} line {n}")
    return values


def _imports(text):
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name.partition(".")[0]
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            yield node.module.partition(".")[0]


def _installed(name):
    try:
        value = metadata.version(name)
    except metadata.PackageNotFoundError:
        return "NO_METADATA"
    except (OSError, ValueError):
        return "UNREADABLE_METADATA"
    return value if value and re.fullmatch(VERSION, value) else "NONSTANDARD_METADATA"


def _compare_markers(pins, markers, issues):
    documented = markers.get(ENV_DIR+"README.md", [])
    image = markers.get("experiments/benign/run_night192.ps1", {})
    adapter = markers.get("experiments/benign/image_fl.py", {})
    if image.get("ai-security-datahub") != adapter.get("ai-security-datahub"):
        issues.append("Clean image adapter and launcher refer to different DataHub commits")
    for label, package, source in (("FedAggHub", "fedagghub", PILOT[0]),
                                   ("DataHub", "ai-security-datahub", PILOT[1])):
        for key, pin in (("pilot", pins.get(source, {}).get(package, {}).get("commit")),
                         ("clean image", image.get(package))):
            if not pin or [label, pin] not in documented:
                issues.append(f"Missing or undocumented {key} {label} commit")


def audit(root: Path, paths: list[str]) -> dict:
    paths = {str(p).replace("\\", "/") for p in paths}
    issues, markers, pins = [], {}, {}
    files = sorted(p for p in paths if p.endswith(".py"))
    local = {PurePosixPath(p).stem for p in files}
    for path in files:
        local.update(PurePosixPath(path).parts[:-1])
    imports = Counter()
    parsed = 0
    python_spec = None
    sources = set(files) | set(PILOT) | set(CLEAN_FILES) | {"pyproject.toml", ENV_DIR+"README.md"}
    for path in sorted(sources):
        if path not in paths:
            issues.append("Missing dependency source " + path)
            continue
        try:
            text = _read(root, path)
            if path.endswith(".py"):
                imports.update(set(_imports(text)))
                parsed += 1
            elif path in PILOT:
                pins[path] = _pins(text, path, paths, issues)
            elif path == "pyproject.toml":
                spec = tomllib.loads(text).get("project", {}).get("requires-python", "")
                if isinstance(spec, str) and re.fullmatch(r"[0-9.*><=!~, ]+", spec):
                    python_spec = spec
                else:
                    issues.append("Missing or unrecognised Python constraint")
            elif path == ENV_DIR+"README.md":
                markers[path] = [list(pair) for pair in re.findall(
                    r"\b(FedAggHub|DataHub) `([0-9a-f]{40})`", text)]
            if path in CLEAN_FILES:
                values = {}
                for field, package in CLEAN_FILES[path].items():
                    hits = re.findall(r"(?im)^\s*\$?"+field+r"""\s*=\s*['"]([0-9a-f]{40})['"]""", text)
                    if len(hits) != 1:
                        issues.append("Missing or ambiguous dependency marker in " + path)
                    else:
                        values[package] = hits[0]
                markers[path] = values
        except (ValueError, SyntaxError, OSError, RecursionError, AttributeError):
            issues.append("Dependency scan failed for " + path)
    _compare_markers(pins, markers, issues)
    locks = sorted(p for p in paths if p.startswith(ENV_DIR)
                   and p.endswith((".lock", ".txt", ".toml", ".json", ".yml", ".yaml")))
    if not locks:
        issues.append("No versioned environment lock files identified in " + ENV_DIR)
    outside = sorted(set(imports) - local - sys.stdlib_module_names)
    missing = sorted(set(outside) & CLEAN_MODULES)
    if missing:
        issues.append("Clean modules referenced but absent: " + ", ".join(missing))
    external = {m: {"files": imports[m], "distribution_hint": EXTERNAL.get(m, m)}
                for m in outside if m not in missing}
    names = {v["distribution_hint"] for v in external.values()} | {n for pin in pins.values() for n in pin}
    return {
        "issues": issues,
        "python": sys.version.split()[0], "requires_python": python_spec,
        "python_files": len(files), "parsed": parsed,
        "pilot_requirements": pins, "historical_markers": markers, "environment_lock_candidates": locks,
        "external_or_unresolved_imports": external, "missing_clean_imports": missing,
        "audit_interpreter_metadata": {name: _installed(name) for name in sorted(names)},
        "runtime_qualified": False,
        "scope": ("Static absolute imports, including tests and conditional imports. Local names inferred "
                  "from tracked Python paths. No dynamic import or transitive resolution. Distribution names "
                  "are hints. Metadata covers this interpreter only. Historical pins and candidate locks "
                  "do not establish runtime equivalence, source provenance or CUDA readiness."),
    }
