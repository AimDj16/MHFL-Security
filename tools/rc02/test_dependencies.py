"""Synthetic read-only dependency checks."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import rc02_dependencies as dep


class DependencyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        a, b, c, d = (x * 40 for x in "abcd")
        self.paths = {
            "pyproject.toml": '[project]\nrequires-python = ">=3.12"\n',
            "requirements.txt": f"fedagghub @ git+https://example.org/a.git@{a}\nnumpy==2.3.5\n",
            "requirements-datahub.txt": f"-r requirements.txt\nai-security-datahub @ git+https://example.org/b.git@{b}\n",
            "experiments/benign/run_night192.ps1": f"$fed = '{c}'\n$hub = '{d}'",
            "experiments/benign/image_fl.py": f"DH = '{d}'",
            "experiments/benign/run_e60u.ps1": f"$Pin = '{b}'",
            "configs/env-locks/README.md": f"FedAggHub `{a}` DataHub `{b}`\nFedAggHub `{c}` DataHub `{d}`",
            "configs/env-locks/demo.lock": "example",
            "src/helpers/__init__.py": "from . import other",
            "demo.py": ("import json, numpy as np, helpers\n"
                        "from numpy.linalg import norm\nfrom datahub.adapters import select\n"
                        "raise AssertionError('must not execute')"),
        }

    def run_audit(self):
        for name, source in self.paths.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(source, encoding="utf-8")
        return dep.audit(self.root, list(self.paths))

    def test_inventory_without_running_modules(self):
        with patch.object(dep.metadata, "version", return_value="2.14.1+cu130"):
            info = self.run_audit()
        self.assertEqual(info["issues"], [])
        self.assertEqual(info["parsed"], 3)
        self.assertEqual(info["requires_python"], ">=3.12")
        self.assertEqual(info["audit_interpreter_metadata"]["numpy"], "2.14.1+cu130")
        self.assertEqual(info["pilot_requirements"]["requirements.txt"]["numpy"], {"version": "2.3.5"})
        imports = info["external_or_unresolved_imports"]
        self.assertEqual(set(imports), {"numpy", "datahub"})
        self.assertEqual(imports["numpy"]["files"], 1)
        self.assertEqual(imports["datahub"]["distribution_hint"], "ai-security-datahub")
        self.assertFalse(info["runtime_qualified"])
        self.assertEqual(info, json.loads(json.dumps(info)))

    def test_missing_locks_and_unresolved_clean_import(self):
        del self.paths["configs/env-locks/demo.lock"]
        self.paths["missing.py"] = "import kd192"
        self.paths["invalid.py"] = "from "
        with patch.object(dep.metadata, "version", side_effect=dep.metadata.PackageNotFoundError):
            info = self.run_audit()
        self.assertEqual(info["audit_interpreter_metadata"]["numpy"], "NO_METADATA")
        self.assertEqual(info["missing_clean_imports"], ["kd192"])
        self.assertEqual(info["python_files"] - info["parsed"], 1)
        self.assertEqual(len(info["issues"]), 3)

    def test_changed_pin_and_no_url_in_report(self):
        self.paths["experiments/benign/image_fl.py"] = "DH = '" + "a"*40 + "'"
        self.paths["requirements.txt"] += "--index-url https://example.org/hidden\n"
        info = self.run_audit()
        self.assertEqual(len(info["issues"]), 2)
        self.assertNotIn("example.org", json.dumps(info))

    def test_paths_outside_tree_rejected(self):
        for path in ("../x.py", "/x.py", "C:/x.py"):
            with self.assertRaises(ValueError):
                dep._read(self.root, path)
