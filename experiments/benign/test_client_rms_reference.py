"""Synthetic tests for sigma calibration; no archives, data or GPU."""
import hashlib
import io
import json
import tempfile
import unittest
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


if __name__ == "__main__":
    unittest.main()
