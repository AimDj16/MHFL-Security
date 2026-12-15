import tempfile
import unittest
from pathlib import Path

import numpy as np

from attacks import Attack, KINDS, LEVELS


class AttackTests(unittest.TestCase):
    def setUp(self):
        self.strata = np.arange(30) % 3
        self.base = {"a": np.array([4., -2.], "f4"), "b": np.array([3.], "f4")}
        self.local = {"a": np.array([7., 2.], "f4"), "b": np.array([3.], "f4")}

    def test_two_round_training(self):
        from pilot import run
        from run_e13 import experiment

        x = np.random.default_rng(42).normal(size=(330, 20)).astype("f4")
        clients = np.repeat(np.arange(30), 10)
        data = (x[:300], np.arange(300) % 10, x[300:], np.arange(30) % 10,
                clients, self.strata, 42)
        with tempfile.TemporaryDirectory() as tmp:
            ref = Path(tmp)
            (ref/"diagnostics").mkdir()
            run(*data, True, 2, ref/"test-FedRolex.jsonl", diagnostics=True)
            from r2 import observe
            from e2 import placement
            run(*data, False, 2, ref/"test-FedAvg.jsonl", diagnostics=True)
            evidence = []
            def collect(row, mapped, updates):
                evidence.append(observe(row, mapped, updates, 42, "H0", actual="clean-0"))
            experiment(*data, "H0", ref, "test", ref, collect)
            self.assertEqual(len(evidence), 2)
            for entry in evidence:
                self.assertEqual(entry["widths"], [32]*30)
                np.testing.assert_array_equal(entry["ranks"], placement(np.array([8,16,32])[self.strata],42))
            clean = experiment(*data, "C1", ref, "test", ref)
            for kind in KINDS:
                attack = Attack(kind, 20, 42, self.strata)
                out = ref/kind
                out.mkdir()
                rows = experiment(*data, "C1", ref, "test", out, attack=attack)
                for i, affected in enumerate(attack.affected):
                    first = rows[0]["clients"][i]
                    baseline = clean[0]["clients"][i]
                    if affected:
                        self.assertNotEqual(first, baseline)
                    else:
                        self.assertEqual(first, baseline)
                        self.assertNotEqual(rows[1]["clients"][i]["base_norm"],
                                            clean[1]["clients"][i]["base_norm"])

    def test_placement(self):
        previous = np.zeros(30, bool)
        for percent in LEVELS:
            mask = Attack("label", percent, 42, self.strata).affected
            self.assertTrue(mask[previous].all())
            np.testing.assert_array_equal(np.bincount(self.strata[mask]), [percent//10]*3)
            for kind in KINDS:
                np.testing.assert_array_equal(Attack(kind, percent, 42, self.strata).affected, mask)
            previous = mask
        with self.assertRaises(ValueError):
            Attack("other", 10, 42, self.strata)

    def test_labels(self):
        attack = Attack("label", 20, 42, self.strata)
        clients = np.repeat(np.arange(30), 10)
        y = np.arange(300) % 10
        changed = attack.training_labels(y, clients)
        np.testing.assert_array_equal(y, np.arange(300) % 10)
        np.testing.assert_array_equal(changed != y, attack.affected[clients])
        self.assertTrue(np.all((changed >= 0) & (changed < 10)))
        np.testing.assert_array_equal(changed, attack.training_labels(y, clients))
        i = np.flatnonzero(attack.affected)[0]
        self.assertIs(attack.submission(self.base, self.local, i, 1), self.local)

    def test_submissions(self):
        for kind in ("gaussian", "sign"):
            attack = Attack(kind, 10, 42, self.strata)
            i = np.flatnonzero(attack.affected)[0]
            j = np.flatnonzero(~attack.affected)[0]
            self.assertIs(attack.submission(self.base, self.local, j, 1), self.local)
            result = attack.submission(self.base, self.local, i, 1)
            rng = np.random.default_rng([42, 302, 1, i])
            for k, v in self.local.items():
                expected = (2*self.base[k]-v if kind == "sign" else
                            v + rng.normal(0, 5/np.sqrt(3), v.shape))
                np.testing.assert_allclose(result[k], expected, rtol=1e-6)
                self.assertEqual(result[k].dtype, v.dtype)
                np.testing.assert_array_equal(result[k], attack.submission(self.base, self.local, i, 1)[k])
            np.testing.assert_array_equal(self.base["a"], [4, -2])
            np.testing.assert_array_equal(self.local["a"], [7, 2])


if __name__ == "__main__":
    unittest.main()
