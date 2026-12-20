"""Synthetic temporary evidence only. No lab archives or external dependencies."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from rc02_evidence import audit


def sha(data):
    return hashlib.sha256(data).hexdigest()


class HistoricalEvidence(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.z = self.root / "E60V-synthetic.zip"
        self.z.write_bytes(b"no extraction")
        self.pins = {self.z.name: sha(self.z.read_bytes())}

    def test_metadata_reads_no_payloads(self):
        (self.root / "Images192-v1-PC03").mkdir()
        (self.root / "E60X.zip.partial").write_bytes(b"unknown")
        with patch.object(Path, "open", side_effect=AssertionError("payload read")):
            r = audit(self.root, self.pins)
        self.assertEqual(r["status"], "INVENTORY_ONLY")
        self.assertEqual(r["records"][0]["status"], "PRESENT_UNVERIFIED")
        self.assertEqual({e["status"] for e in r["extras"]},
                         {"DIRECTORY_WITHOUT_LOCAL_ZIP", "PARTIAL_NAME"})
        self.assertEqual(r["counts"]["checked"], 0)
        json.dumps(r)

    def test_matched_mismatch_and_preservation(self):
        before = {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in self.root.iterdir()}
        r = audit(self.root, self.pins, True)
        self.assertEqual((r["status"], r["counts"]["checked"]), ("PASS", 1))
        self.assertEqual(audit(self.root, {self.z.name: "0" * 64}, True)["status"], "FAIL")
        self.assertEqual(before, {p.name: (p.stat().st_mtime_ns, p.read_bytes())
                                  for p in self.root.iterdir()})

    def test_absent_evidence(self):
        for root, pins in ((self.root / "absent", self.pins), (self.root, {}),
                           (self.root, {"missing.zip": "1" * 64})):
            r = audit(root, pins, full=True)
            self.assertEqual(r["status"], "HOLD")
            self.assertTrue(r["issues"])
        self.assertFalse((self.root / "absent").exists())

    def test_unsafe_names(self):
        for name in ("../outside.zip", "C:/other.zip", "E60Q-1/../SHA256SUMS.txt",
                     "E60Q-1/verification.json", "/other", "name:stream", "CON.txt"):
            r = audit(self.root, {name: "1" * 64}, full=True)
            self.assertEqual(r["status"], "FAIL", name)

    def test_link_not_followed(self):
        link = self.root / "E60G.zip"
        try:
            link.symlink_to(self.z)
        except (OSError, NotImplementedError):
            self.skipTest("Host does not permit creation of a symlink")
        with patch.object(Path, "open", side_effect=AssertionError("dereferenced symlink")):
            r = audit(self.root, {link.name: self.pins[self.z.name]}, True)
        self.assertEqual(r["status"], "FAIL")

    def make_q(self, rows=64, invalid=""):
        q = self.root / "E60Q-fixture"
        q.mkdir()
        reports = []
        for i in range(rows):
            path = q / f"trajectory{i}.zip"
            payload = str(i).encode()
            path.write_bytes(payload)
            reports.append(dict(experiment=path.stem, file=path.name, sha256=sha(payload)))
        (q / "verification.json").write_text(json.dumps(dict(status="PASS", reports=reports)))
        lines = [f"{sha(f.read_bytes())}  {f.name}\r\n" for f in sorted(q.iterdir())]
        receipt = q / "SHA256SUMS.txt"
        receipt.write_bytes(("".join(lines) + invalid).encode())
        self.pins[str(receipt.relative_to(self.root))] = sha(receipt.read_bytes())
        return q

    def test_q_inventory(self):
        q = self.make_q()
        r = audit(self.root, self.pins, True)
        self.assertEqual(r["status"], "PASS", r)
        self.assertEqual(r["counts"]["checked"], 2)
        self.assertEqual(r["records"][0]["q_inventory"]["reports"], 64)
        (q / "trajectory0.zip").write_bytes(b"corrupted")
        self.assertEqual(audit(self.root, self.pins, True)["status"], "FAIL")
        (q / "unlisted").touch()
        self.assertIn("membership", audit(self.root, self.pins, True)["issues"][0])

    def test_incomplete_q_held(self):
        self.make_q(63)
        self.assertEqual(audit(self.root, self.pins, True)["status"], "FAIL")

    def test_q_inventory_traversal_rejected(self):
        self.make_q(invalid="1" * 64 + "  ../outside.zip\n")
        self.assertIn("Invalid evidence name", audit(self.root, self.pins, True)["issues"][0])
