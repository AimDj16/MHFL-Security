"""Synthetic tests for sigma calibration; no archives, data or GPU."""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import numpy as np

import client_rms_reference as cal


def write_history(folder, rounds, clients_rms):
    """rounds: number of checkpoints (round 0 has no clients). clients_rms: callable(r) -> list or None."""
    folder.mkdir(parents=True)
    for r in range(rounds):
        values = [] if r == 0 else clients_rms(r)
        clients = [] if values is None else [dict(client=i, rms=v, width=16) for i, v in enumerate(values)]
        np.savez(folder / f"round-{r:03}.npz", record=json.dumps(dict(round=r, clients=clients)),
                 filler=np.zeros(50, dtype=np.float32))


def tree_digest(root):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(root).rglob("*")) if p.is_file()}


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def history(self, name, rms, rounds=6):
        write_history(self.root / name, rounds, lambda r: [rms] * 30 if np.isscalar(rms) else rms(r))
        return self.root / name

    def test_rules_differ_on_skewed_clients_and_match_hand_values(self):
        skewed = [1.0] * 29 + [31.0]  # round mean 2.0, pooled median 1.0
        folder = self.history("skew", lambda r: skewed)
        result = cal.run(self.root / "out", "ds", {"skew": folder}, (1, 4))
        self.assertAlmostEqual(result["references"][cal.RULES[0]], 2.0)
        self.assertAlmostEqual(result["references"][cal.RULES[1]], 1.0)
        self.assertAlmostEqual(result["ratio_pooled_over_round_mean"], .5)
        self.assertEqual(result["histories"]["skew"]["client_round_observations"], 120)

    def test_median_across_histories_averages_the_central_pair(self):
        folders = {n: self.history(n, v) for n, v in (("a", 1.0), ("b", 3.0))}
        result = cal.run(self.root / "out", "ds", folders, (1, 3))
        self.assertAlmostEqual(result["references"][cal.RULES[0]], 2.0)

    def test_sigma_is_multiplier_times_reference_for_both_rules_and_nothing_is_chosen(self):
        folder = self.history("h", .4)
        result = cal.run(self.root / "out", "ds", {"h": folder}, (1, 5), multipliers=(.25, .5, 1.0))
        for rule in cal.RULES:
            for m in (.25, .5, 1.0):
                self.assertAlmostEqual(result["sigma_candidates"][rule][str(m)], m * .4)
        self.assertIsNone(result["rule_chosen"])
        self.assertIsNone(result["multiplier_chosen"])

    def test_zeros_count_in_round_means_and_are_reported(self):
        folder = self.history("z", lambda r: [0.0] * 10 + [3.0] * 20)
        result = cal.run(self.root / "out", "ds", {"z": folder}, (1, 3))
        self.assertAlmostEqual(result["references"][cal.RULES[0]], 2.0)
        self.assertEqual(result["histories"]["z"]["zero_rms_count"], 30)

    def test_missing_client_records_fail_unless_allowed_and_are_then_reported(self):
        folder = self.history("m", lambda r: None if r == 3 else [1.0] * 30)
        with self.assertRaises(cal.CalibrationError):
            cal.run(self.root / "out1", "ds", {"m": folder}, (1, 5))
        result = cal.run(self.root / "out2", "ds", {"m": folder}, (1, 5), allow_missing=True)
        self.assertEqual(result["histories"]["m"]["missing_rounds"], [3])
        self.assertEqual(result["histories"]["m"]["rounds_used"], 4)

    def test_all_rounds_missing_is_an_error_even_when_allowed(self):
        folder = self.history("n", lambda r: None)
        with self.assertRaises(cal.CalibrationError):
            cal.run(self.root / "out", "ds", {"n": folder}, (1, 3), allow_missing=True)

    def test_structural_problems_are_rejected(self):
        folder = self.history("s", 1.0)
        cases = [((0, 3), "round 0 is excluded"), ((1, 99), "window beyond history"), ((3, 2), "reversed window")]
        for window, why in cases:
            with self.subTest(why), self.assertRaises(cal.CalibrationError):
                cal.run(self.root / f"out-{why[:4]}", "ds", {"s": folder}, window)
        (folder / "round-002.npz").unlink()
        with self.assertRaises(cal.CalibrationError):
            cal.run(self.root / "out-gap", "ds", {"s": folder}, (1, 1))
        neg = self.history("neg", lambda r: [-1.0] * 30)
        with self.assertRaises(cal.CalibrationError):
            cal.run(self.root / "out-neg", "ds", {"neg": neg}, (1, 2))
        with self.assertRaises(cal.CalibrationError):
            cal.run(self.root / "out-count", "ds", {"x": self.history("x", 1.0)}, (1, 2), expect_histories=12)

    def test_inputs_are_untouched_output_is_new_and_checksummed(self):
        folder = self.history("h", 1.0)
        before = tree_digest(folder)
        out = self.root / "out"
        cal.run(out, "ds", {"h": folder}, (1, 3))
        self.assertEqual(tree_digest(folder), before)
        with self.assertRaises(cal.CalibrationError):
            cal.run(out, "ds", {"h": folder}, (1, 3))  # refuses to overwrite
        for line in (out / "SHA256SUMS.txt").read_text().splitlines():
            digest, name = line.split("  ")
            self.assertEqual(hashlib.sha256((out / name).read_bytes()).hexdigest(), digest)

    def test_report_is_deterministic(self):
        folder = self.history("h", lambda r: [float(i + r) for i in range(30)])
        for name in ("o1", "o2"):
            cal.run(self.root / name, "ds", {"h": folder}, (1, 4))
        self.assertEqual(tree_digest(self.root / "o1"), tree_digest(self.root / "o2"))

    def test_command_line_end_to_end_and_error_exit_code(self):
        folder = self.history("h", .25)
        out, argv = self.root / "cli", ["--dataset", "ds", "--window", "1", "4", "--history", f"h={folder}"]
        with redirect_stdout(io.StringIO()) as shown:
            self.assertEqual(cal.main([str(out), *argv]), 0)
        self.assertAlmostEqual(json.loads(shown.getvalue())["sigma_candidates"][cal.RULES[0]]["1.0"], .25)
        with redirect_stderr(io.StringIO()) as error:
            self.assertEqual(cal.main([str(out), *argv]), 1)  # output now exists
        self.assertIn("already exists", error.getvalue())
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cal.main([str(self.root / "bad"), "--dataset", "ds", "--window", "1", "4", "--history", "no-equals"])


def checkpoint_bytes(r, values):
    clients = [] if values is None else [dict(client=i, rms=v, width=16) for i, v in enumerate(values)]
    buffer = io.BytesIO()
    np.savez(buffer, record=json.dumps(dict(round=r, clients=clients)), filler=np.zeros(50, dtype=np.float32))
    return buffer.getvalue()


def write_zip(path, runs):
    """runs: {prefix: (n_checkpoints, callable(r) -> list|None)}"""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for prefix, (count, rms) in runs.items():
            for r in range(count):
                name = f"round-{r:03}.npz"
                archive.writestr(f"{prefix}/{name}" if prefix else name,
                                 checkpoint_bytes(r, [] if r == 0 else rms(r)))


class ExtractCombineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.rms = lambda value: (lambda r: [value + .001 * r * (i % 3) for i in range(30)])

    def machine(self, name, runs, host="PC01", window=(1, 4), **kwargs):
        source = self.root / f"src-{name}"
        source.mkdir()
        write_zip(source / "runs.zip", runs)
        return cal.extract(self.root / f"bundle-{name}", source, window, host=host, **kwargs)

    def test_zip_and_folder_histories_are_found_and_match_folder_mode(self):
        source = self.root / "src"
        source.mkdir()
        write_zip(source / "a.zip", {"cifar10-42": (6, self.rms(1.0)), "cifar10-211": (6, self.rms(3.0))})
        write_history(source / "loose" / "cifar10-small", 6, self.rms(2.0))
        manifest = cal.extract(self.root / "bundle", source, (1, 4), host="PC01")
        self.assertEqual([h["label"] for h in manifest["histories"]],
                         ["a.zip::cifar10-211", "a.zip::cifar10-42", "loose/cifar10-small"])
        combined = cal.combine(self.root / "report", [self.root / "bundle"], "cifar10", "cifar10")
        write_history(self.root / "f1", 6, self.rms(1.0))
        write_history(self.root / "f2", 6, self.rms(3.0))
        write_history(self.root / "f3", 6, self.rms(2.0))
        direct = cal.run(self.root / "direct", "cifar10",
                         {k: self.root / k for k in ("f1", "f2", "f3")}, (1, 4))
        self.assertEqual(combined["references"], direct["references"])
        self.assertEqual(combined["sigma_candidates"], direct["sigma_candidates"])

    def test_zip_checksum_is_recorded_and_a_wrong_sidecar_is_refused(self):
        source = self.root / "src"
        source.mkdir()
        write_zip(source / "a.zip", {"r": (6, self.rms(1.0))})
        digest = hashlib.sha256((source / "a.zip").read_bytes()).hexdigest()
        (source / "a.zip.sha256").write_text(f"{digest.upper()}  a.zip\n")
        manifest = cal.extract(self.root / "ok", source, (1, 3))
        self.assertEqual(manifest["histories"][0]["source"]["archive_sha256"], digest)
        self.assertEqual(manifest["histories"][0]["source"]["sidecar_sha256"], digest)
        (source / "a.zip.sha256").write_text("0" * 64 + "  a.zip\n")
        with self.assertRaises(cal.CalibrationError):
            cal.extract(self.root / "bad", source, (1, 3))

    def test_unusable_histories_are_skipped_with_a_reason_but_good_ones_survive(self):
        source = self.root / "src"
        source.mkdir()
        write_zip(source / "a.zip", {"good": (6, self.rms(1.0)), "short": (3, self.rms(1.0)),
                                     "norms": (6, lambda r: None)})
        (source / "broken.zip").write_bytes(b"not a zip")
        manifest = cal.extract(self.root / "bundle", source, (1, 4))
        self.assertEqual([h["label"] for h in manifest["histories"]], ["a.zip::good"])
        reasons = {s["label"]: s["reason"] for s in manifest["skipped"]}
        self.assertEqual(set(reasons), {"a.zip::short", "a.zip::norms", "broken.zip"})
        self.assertIn("window ends", reasons["a.zip::short"])
        self.assertIn("no per-client RMS", reasons["a.zip::norms"])
        empty = self.root / "empty"
        empty.mkdir()
        with self.assertRaises(cal.CalibrationError):
            cal.extract(self.root / "none", empty, (1, 4))

    def test_bundle_holds_no_absolute_paths_and_is_deterministic(self):
        source = self.root / "src"
        source.mkdir()
        write_zip(source / "a.zip", {"r": (6, self.rms(1.0))})
        for name in ("b1", "b2"):
            cal.extract(self.root / name, source, (1, 4), host="PC01", revision="abc")
        for path in (self.root / "b1").iterdir():
            self.assertNotIn(str(self.root), path.read_text())
            self.assertEqual(path.read_bytes(), (self.root / "b2" / path.name).read_bytes())
        with self.assertRaises(cal.CalibrationError):
            cal.extract(self.root / "b1", source, (1, 4))  # never overwrites

    def test_tampered_bundles_are_rejected(self):
        self.machine("m", {"r": (6, self.rms(1.0))})
        bundle = self.root / "bundle-m"
        cal.load_extract(bundle)  # intact
        victim = bundle / "h0001.json"
        original = victim.read_bytes()
        victim.write_bytes(original.replace(b"1.0", b"9.0", 1))
        with self.assertRaises(cal.CalibrationError):
            cal.load_extract(bundle)
        # An edit that also regenerates the checksum list is still caught by the payload hash.
        victim.write_bytes(original.replace(b"1.0", b"9.0", 1))
        sums = []
        for name in ["extract-manifest.json", "h0001.json"]:
            sums.append(f"{hashlib.sha256((bundle / name).read_bytes()).hexdigest()}  {name}\n")
        (bundle / "SHA256SUMS.txt").write_text("".join(sums))
        with self.assertRaises(cal.CalibrationError) as caught:
            cal.load_extract(bundle)
        self.assertIn("Payload mismatch", str(caught.exception))
        victim.write_bytes(original)
        (bundle / "SHA256SUMS.txt").write_bytes(("".join(sums[:1]) +
                                                 f"{hashlib.sha256(original).hexdigest()}  h0001.json\n").encode())
        cal.load_extract(bundle)  # restored and consistent again
        (bundle / "stray.json").write_text("{}")
        (bundle / "SHA256SUMS.txt").write_text((bundle / "SHA256SUMS.txt").read_text() +
                                               f"{hashlib.sha256(b'{}').hexdigest()}  stray.json\n")
        with self.assertRaises(cal.CalibrationError):
            cal.load_extract(bundle)  # inventory no longer matches the manifest

    def test_selection_must_be_explicit_and_consistent(self):
        self.machine("m", {"cifar10-42": (6, self.rms(1.0)), "fashion-42": (6, self.rms(2.0))})
        bundle = [self.root / "bundle-m"]
        for kwargs in (dict(include=""), dict(include="nomatch"), dict(include="[", ),
                       dict(include="cifar10", expect_histories=2)):
            with self.subTest(kwargs), self.assertRaises(cal.CalibrationError):
                cal.combine(self.root / f"o{abs(hash(str(kwargs)))}", bundle, "ds", **kwargs)
        result = cal.combine(self.root / "ok", bundle, "ds", "cifar10", expect_histories=1)
        self.assertEqual(result["selection"]["include"], "cifar10")
        self.assertAlmostEqual(result["references"][cal.RULES[0]],
                               float(np.median([np.mean([1.0 + .001 * r * (i % 3) for i in range(30)])
                                                for r in (1, 2, 3, 4)])))

    def test_the_same_run_twice_is_refused(self):
        source = self.root / "src"
        source.mkdir()
        write_zip(source / "a.zip", {"r": (6, self.rms(1.0))})
        write_history(source / "unzipped", 6, self.rms(1.0))  # same records as the ZIP's run
        cal.extract(self.root / "bundle", source, (1, 4))
        with self.assertRaises(cal.CalibrationError):
            cal.combine(self.root / "both", [self.root / "bundle"], "ds", ".")
        cal.combine(self.root / "one", [self.root / "bundle"], "ds", "^a.zip")  # choosing one is fine

    def test_several_machines_combine_and_label_clashes_are_kept_apart(self):
        self.machine("a", {"run": (6, self.rms(1.0))}, host="PC01")
        self.machine("b", {"run": (6, self.rms(3.0))}, host="PC02")
        bundles = [self.root / "bundle-a", self.root / "bundle-b"]
        result = cal.combine(self.root / "report", bundles, "ds", "run", expect_histories=2, revision="f3d")
        self.assertEqual(sorted(result["histories"]), ["PC01|runs.zip::run", "PC02|runs.zip::run"])
        self.assertEqual(result["revision"], "f3d")
        self.assertEqual([b["host"] for b in result["selection"]["bundles"]], ["PC01", "PC02"])
        self.machine("c", {"run": (6, self.rms(5.0))}, host="PC03", window=(1, 5))
        with self.assertRaises(cal.CalibrationError):
            cal.combine(self.root / "mixed", bundles + [self.root / "bundle-c"], "ds", "run")
        self.machine("d", {"run": (6, self.rms(7.0))}, host="PC01")
        with self.assertRaises(cal.CalibrationError):  # same host and label twice
            cal.combine(self.root / "dup", [bundles[0], self.root / "bundle-d"], "ds", "run")

    def test_revision_is_recorded_in_bundles_and_reports(self):
        manifest = self.machine("m", {"r": (6, self.rms(1.0))}, revision="f3ddd8d")
        self.assertEqual(manifest["revision"], "f3ddd8d")
        direct_folder = self.root / "folder"
        write_history(direct_folder, 6, self.rms(1.0))
        self.assertEqual(cal.run(self.root / "d", "ds", {"x": direct_folder}, (1, 4), revision="r1")["revision"], "r1")
        self.assertIsNone(cal.run(self.root / "e", "ds", {"x": direct_folder}, (1, 4))["revision"])

    def test_command_line_extract_list_combine(self):
        source = self.root / "src"
        source.mkdir()
        write_zip(source / "a.zip", {"cifar10-42": (6, self.rms(1.0)), "cifar10-211": (6, self.rms(2.0))})
        bundle, report = self.root / "bundle", self.root / "report"
        with redirect_stdout(io.StringIO()) as shown:
            self.assertEqual(cal.main(["extract", str(bundle), "--source", str(source), "--window", "1", "4",
                                       "--revision", "r1"]), 0)
        self.assertIn("2 histories extracted", shown.getvalue())
        with redirect_stdout(io.StringIO()) as shown:
            self.assertEqual(cal.main(["combine", "--extracts", str(bundle), "--list"]), 0)
        self.assertIn("a.zip::cifar10-42", shown.getvalue())
        with redirect_stdout(io.StringIO()) as shown:
            self.assertEqual(cal.main(["combine", str(report), "--extracts", str(bundle), "--dataset", "cifar10",
                                       "--include", "cifar10", "--expect-histories", "2", "--revision", "r1"]), 0)
        self.assertEqual(json.loads((report / "calibration.json").read_text())["revision"], "r1")
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cal.main(["combine", str(self.root / "x"), "--extracts", str(bundle), "--dataset", "cifar10"])
        with redirect_stderr(io.StringIO()) as error:
            self.assertEqual(cal.main(["extract", str(bundle), "--source", str(source), "--window", "1", "4"]), 1)
        self.assertIn("already exists", error.getvalue())


if __name__ == "__main__":
    unittest.main()
