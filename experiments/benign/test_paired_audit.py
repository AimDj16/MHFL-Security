import tempfile
import unittest
from pathlib import Path

from paired_audit import audit


class AuditTests(unittest.TestCase):
    def panel(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"panel.csv"
            path.write_text("sample,group,reference,candidate" + data)
            return audit(path)

    def test_baseline_and_duplicate_sensitivity(self):
        result = self.panel("\na,1,C,E\nb,1,C,E\nc,2,E,C")
        self.assertEqual(result["newly_observed"], 2)
        self.assertEqual(result["no_longer_observed"], 1)
        self.assertAlmostEqual(result["by_row"]["event_change"], 1/3)
        self.assertEqual(result["by_group"]["event_change"], 0)
        self.assertIsNone(self.panel("\na,1,O,E")["by_row"]["event_given_reference_correct"])

    def test_interaction(self):
        data = ",reference_variant,candidate_variant,reference_placebo,candidate_placebo"
        shared = self.panel(data+"\na,1,C,C,E,E,C,C")
        self.assertEqual(shared["by_row"]["variant_interaction"], 0)
        drift = self.panel(data+"\na,1,C,C,C,E,C,E")
        self.assertEqual(drift["by_row"]["variant_minus_placebo"], 0)
        case = self.panel(data+"\na,1,C,C,C,E,C,C\nb,2,C,E,C,E,C,E")
        self.assertEqual(case["by_row"]["variant_interaction"], .5)
        self.assertEqual(case["by_row"]["placebo_interaction"], 0)

    def test_bad_panel(self):
        for bad in ("\na,1,C,E\na,2,C,E", "\na,1,C,X", "\na,1,C", ",reference_variant\na,1,C,E,C"):
            with self.assertRaises(ValueError):
                self.panel(bad)


if __name__ == "__main__":
    unittest.main()
