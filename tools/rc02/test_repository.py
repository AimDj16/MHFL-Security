"""Small, entirely local git fixtures. No network, GPU or workstation archives."""
from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import audit
import rc02_repository as repo


class History(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name).resolve()
        self.root = self.tmp / "test clone"
        self.root.mkdir()
        self.git = lambda *args: repo.git(self.root, "-c", "user.name=Test", "-c",
            "user.email=test@example.invalid", "-c", "commit.gpgsign=false", "-c",
            "core.autocrlf=false", "-c", "core.hooksPath=.no-hooks", *args)
        self.git("init", "-q", "-b", "base")
        self.common = self.commit("a.txt", "initial")
        self.base = self.commit("a.txt", "review")
        self.git("checkout", "-q", "-b", "side", self.common)
        self.commit("a.txt", "other")
        self.other = self.commit("extra.txt", "only on side")
        self.git("update-ref","refs/remotes/origin/side",self.other)
        self.git("checkout", "-q", "base")
        self.source = dict(baseline_commit=self.base, baseline_files=1,
            file_manifest_sha256_lf=repo.content_id(repo.fingerprint(self.root, ["a.txt"])),
            refs=[dict(branch="side", tip=self.other, common=self.common, unique=2,
                       base_only=1, changes=[["modified","a.txt"],["added","extra.txt"]])])

    def commit(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(text.encode())
        self.git("add", "-f", name)
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def test_branch_and_moved_tip(self):
        self.commit("tools/rc02/test.txt", "RC02")
        check = repo.check_checkout(self.root, self.source)
        report = repo.branches(self.root, self.source, check)
        self.assertEqual(report["both_changed"], ["a.txt"])
        self.assertEqual(report["absent_from_baseline"], ["extra.txt"])
        self.assertEqual(report["counts"]["matching"],1)
        self.git("update-ref","refs/remotes/origin/side",self.base)
        check = repo.check_checkout(self.root, self.source)
        self.assertEqual(repo.branches(self.root, self.source, check)["refs"][0]["ref_status"],"MOVED")

    def test_missing_ref(self):
        self.source["refs"][0]["tip"] = "0"*40
        check = repo.check_checkout(self.root, self.source)
        self.assertEqual(repo.branches(self.root, self.source, check)["counts"]["unavailable"],1)

    def test_end_to_end_with_partial_local_inventory(self):
        # Use committed decision copies, with no workstation inputs or experiment imports.
        source, pins, expected = audit.load_inputs(audit.HERE)
        checks = source["decision_records_sha256_lf"]
        paths = list(checks) + ["experiments/benign/image_mnop/audit.py"]
        for name in paths:
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((audit.ROOT / name).read_bytes())
        self.git("add", "-f", ".")
        self.git("commit", "-qm", "copy of policy evidence")
        baseline = self.git("rev-parse", "HEAD")
        files = repo.fingerprint(self.root, repo.tree(self.root, baseline))
        self.source.update(schema=source["schema"], baseline_commit=baseline, baseline_files=len(files),
                           decision_records_sha256_lf=checks, file_manifest_sha256_lf=repo.content_id(files))
        self.source["refs"][0]["base_only"] += 1
        self.commit("tools/rc02/sources.json", json.dumps(self.source))
        self.commit("tools/rc02/evidence_pins.json", json.dumps(pins))
        results = self.tmp / "results"
        results.mkdir()
        out = self.tmp / "new"
        self.assertEqual(audit.run(self.root, results, out, True), 0)
        self.assertFalse(list(results.iterdir()))
        with ZipFile(out/"RC02.zip") as z:
            summary = json.loads(z.read("summary.json"))
            self.assertEqual(summary["historical_evidence"], "HOLD")
            self.assertEqual(summary["evidence"]["by_status"]["MISSING"], 31)
            self.assertEqual(summary["changed_on_both_sides"], ["a.txt"])
            self.assertFalse(summary["release_authorised"])
        wrong = results / next(name for name in expected if name.endswith(".zip"))
        wrong.write_bytes(b"incorrect synthetic archive")
        self.assertEqual(audit.run(self.root, results, self.tmp / "failure", True), 2)
        self.assertEqual(wrong.read_bytes(), b"incorrect synthetic archive")
        self.assertEqual(json.loads((self.tmp/"failure"/"summary.json").read_bytes())["verification"], "FAIL")

    def test_dirty_or_changed_source(self):
        (self.root/"a.txt").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Dirty"):
            repo.check_checkout(self.root, self.source)
        self.commit("a.txt", "changed")
        with self.assertRaisesRegex(ValueError,"Historical"):
            repo.check_checkout(self.root, self.source)

    def test_input_drift_prevents_publication(self):
        check = repo.check_checkout(self.root, self.source)
        out = self.tmp/"report"
        with patch.object(audit, "load_inputs", return_value=(self.source,{},{})), \
             patch.object(repo, "check_checkout", side_effect=[check, {}]), \
             patch.object(repo, "decision_audit", side_effect=RuntimeError("interrupted")), \
             self.assertRaisesRegex(ValueError,"Repository changed"):
            audit.run(self.root, self.tmp/"data", out)
        self.assertFalse(out.exists())


class Receipts(unittest.TestCase):
    def test_status_categories(self):
        delta = repo.classify({"a":1,"b":1}, {"a":0,"b":1,"c":0}, {"a":1,"b":2,"c":1})
        self.assertEqual([delta[k]["state"] for k in "abc"],
                         ["SAME_CONTENT","MODIFIED_ON_SIDE","BOTH_CHANGED"])

    def test_line_ending_and_drift(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"record.json"
            p.write_bytes(b"{}\r\n")
            key = repo.fingerprint(Path(tmp),[p.name])
            p.write_bytes(b"{}\n")
            self.assertEqual(key, repo.fingerprint(Path(tmp),[p.name]))
            p.write_bytes(b"[]\n")
            self.assertNotEqual(key, repo.fingerprint(Path(tmp),[p.name]))

    def test_checkout_policy_and_registry(self):
        source, _, pins = audit.load_inputs(audit.HERE)
        d = repo.decision_audit(audit.ROOT, source, pins)
        self.assertEqual((d["ids_rounds"],d["image_rounds"]), (256,192))
        self.assertFalse(d["release_authorised"])
        self.assertEqual(len(source["refs"]),82)
        self.assertEqual(len(d["decision_records_sha256_lf"]),24)
        self.assertEqual(len(pins),31)
        source["decision_records_sha256_lf"]["docs/methodology/IMAGE192_POLICY.md"] = "0"*64
        with self.assertRaisesRegex(ValueError,"Decision record drift"):
            repo.decision_audit(audit.ROOT, source, pins)

    def test_output_isolation_no_overwrite(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            for bad in (base,base/"repo"/"x",base/"evidence"/"y"):
                with self.assertRaises(ValueError):
                    audit.output_guard(base/"repo",base/"evidence",bad)
            out = base/"reports"/"one"
            audit.output_guard(base/"repo",base/"evidence",out)
            z, h = audit.publish(out, {"summary":{"released":False}})
            with ZipFile(z) as receipt:
                self.assertFalse(json.loads(receipt.read("summary.json"))["released"])
            with self.assertRaises(FileExistsError):
                audit.publish(out, {})
            self.assertEqual(audit.sha(z.read_bytes()), h)


if __name__ == "__main__":
    unittest.main()
