import csv
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import torch

from class_evidence import ClassEvidence
from run_study import commands, preflight
from torch_device import LocalMLP, arrays


class StudyTests(unittest.TestCase):
    def test_class_pairing(self):
        y = np.array([0, 0, 0, 0, *range(1, 10)])
        groups = np.array([0, 0, 0, 1, *range(2, 11)])
        stream = StringIO()
        report = ClassEvidence(stream, y, groups, range(10))
        baseline = y.copy()
        baseline[3:5] = [4, 2]
        candidate = y.copy()
        candidate[:3] = 1
        report.observe("42-iid", "C2", "clean-0")(32, 16, baseline)
        record = report.observe("42-iid", "C2", "comparison")
        with self.assertRaisesRegex(ValueError, "Missing paired"):
            record(32, 8, candidate)
        record(32, 16, candidate)
        rows = list(csv.DictReader(StringIO(stream.getvalue())))
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[10]["new_errors"], "3")
        self.assertEqual(rows[10]["recoveries"], "1")
        self.assertEqual(float(rows[10]["recall_drop"]), .5)
        self.assertEqual(float(rows[10]["group_recall_drop"]), 0.)
        self.assertEqual(rows[11]["new_error_rate_given_correct"], "")

    def test_commands(self):
        args = SimpleNamespace(output=Path("fresh"), root=Path("data"), synthetic=False,
                               qualified=Path("prior/allocation.json"), device="cuda", controls="all", attacks=True)
        stages = list(commands(args))
        self.assertEqual([s[0] for s in stages], ["class_support.py", "pilot.py", "run_e12.py",
                                                 "run_e13.py", "replay_r2.py", "attack_utility.py"])
        for s in stages[1:5]:
            self.assertEqual(s[s.index("--device")+1], "cuda")
        self.assertIn("--attacks", stages[4])
        self.assertIn("--class-evidence", stages[4])
        args.attacks = False
        self.assertNotIn("--attacks", list(commands(args))[-1])

    def test_no_fallback(self):
        with patch("torch.cuda.is_available", return_value=False):
            with self.assertRaisesRegex(RuntimeError, "CUDA requested"):
                preflight("cuda")

    def check_fit(self, device):
        x = np.random.default_rng(0).normal(size=(260, 909)).astype("f4")
        y = np.arange(len(x)) % 10
        mlp = LocalMLP(x, x, y, 42, device)
        state = arrays(mlp.net(8))
        batch = mlp.client_batch(np.arange(len(y)), y)
        model = mlp.fit(state, *batch)
        self.assertEqual(next(model.parameters()).device.type, device)
        trained = arrays(model)
        for name, value in arrays(mlp.fit(state, *batch)).items():
            np.testing.assert_array_equal(value, trained[name])
        seen = []
        mlp.evaluate(trained, observer=lambda *args: seen.append(args), round_id=1, width=8)
        self.assertEqual(seen[0][:2], (1, 8))
        self.assertEqual(seen[0][2].shape, y.shape)

    def test_cpu(self):
        self.check_fit("cpu")

    def test_cuda(self):
        if not torch.cuda.is_available():
            self.skipTest("CUDA unavailable")
        self.check_fit("cuda")


if __name__ == "__main__":
    unittest.main()
