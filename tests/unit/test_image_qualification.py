"""Read-only qualification and natural-update reference contracts."""

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from mhfl_security.studies.images.qualification import ROOT, PLAN, clean_update_rms, load_plan


class QualificationTests(unittest.TestCase):
    def test_plan_matches_frozen_inputs_and_keeps_unselected_events(self):
        plan = load_plan()
        self.assertEqual(plan["A2_events"], {"cifar10": None, "fashion-mnist": None})
        self.assertEqual(plan["confirmatory_seeds"], [42, 211])

    def test_changed_frozen_registration_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / PLAN).parent.mkdir(parents=True)
            shutil.copy2(ROOT / PLAN, root / PLAN)
            refs = load_plan()["frozen_references"]
            for entry in refs.values():
                dest = root / entry["path"]
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / entry["path"], dest)
            registration = root / refs["prior_a1_registration"]["path"]
            registration.write_text(registration.read_text() + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "digest changed"):
                load_plan(root)

    def test_proposal_cannot_become_runnable_by_status_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / PLAN).parent.mkdir(parents=True)
            plan = json.loads((ROOT / PLAN).read_text())
            plan["status"] = "FROZEN"
            (root / PLAN).write_text(json.dumps(plan), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unlaunched proposal"):
                load_plan(root)

    def test_individual_update_reference(self):
        records = [{"l2": 2.0, "trainable_dimensions": 4},
                   {"l2": 6.0, "trainable_dimensions": 4},
                   {"l2": 8.0, "trainable_dimensions": 4}]
        self.assertEqual(clean_update_rms(records), 3.0)
        with self.assertRaises(ValueError):
            clean_update_rms([])
        with self.assertRaises(ValueError):
            clean_update_rms([{"l2": 1.0, "trainable_dimensions": 0}])


if __name__ == "__main__":
    unittest.main()
