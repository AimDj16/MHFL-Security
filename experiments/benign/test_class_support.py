import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from class_support import audit, support


class SupportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"allocation"
            pilot = Path(__file__).with_name("pilot.py")
            subprocess.run([sys.executable, str(pilot), str(out), "--synthetic"],
                           check=True, capture_output=True)
            cls.metadata = (out/"allocation.json").read_text()

    def test_mixed_groups_count_rows_within_class(self):
        labels = np.array([0, 1, 0, 0, 1])
        groups = np.array([13, 2, 13, 4, 13])
        rows = list(support(labels, groups, "dev"))
        self.assertEqual(rows[0], dict(dev_rows=3, dev_groups=2, dev_mixed_groups=1,
                                       dev_rows_in_mixed_groups=2))
        self.assertEqual(rows[1]["dev_rows_in_mixed_groups"], 1)
        self.assertEqual(rows[2]["dev_groups"], 0)

    def test_complete_grid(self):
        rows = audit(json.loads(self.metadata), None)
        self.assertEqual([r["class_id"] for r in rows], list(range(10))*4)
        for r in rows:
            self.assertEqual(r["dev_rows"], 15)
            self.assertEqual(r["dev_groups"], 15)
            self.assertEqual(r["dev_one_row_pp"], 100/15)
            self.assertEqual(r["train_rows"], 120)
            self.assertEqual(r["train_mixed_groups"], 10)
            self.assertEqual(sum(r[f"train_rows_w{w}"] for w in (8, 16, 32)), 120)
            self.assertEqual(sum(r[f"clients_with_class_w{w}"] for w in (8, 16, 32)),
                             r["clients_with_class"])
            if r["setting"].endswith("iid"):
                self.assertEqual(r["clients_with_class"], 30)

    def test_reject_incompatible_report(self):
        for field in ("counts", "strata", "allocation", "stratum_counts"):
            meta = json.loads(self.metadata)
            del meta["allocations"]["211-skew"][field]
            with self.assertRaisesRegex(ValueError, field):
                audit(meta, None)
        meta = json.loads(self.metadata)
        del meta["allocations"]["42-iid"]
        with self.assertRaisesRegex(ValueError, "four observation"):
            audit(meta, None)


if __name__ == "__main__":
    unittest.main()
