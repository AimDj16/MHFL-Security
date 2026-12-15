import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from e12 import read


class Controls(unittest.TestCase):
    def test_controls(self):
        here = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            base, ref, out = [Path(tmp)/p for p in ("baseline", "reference", "controls")]
            for path, extra in [(base, []), (ref, ["--diagnostics"])]:
                subprocess.run([sys.executable, str(here/"pilot.py"), str(path),
                                "--synthetic", "--train", *extra], check=True)
            cmd = [sys.executable, str(here/"run_e13.py"), "--synthetic", "--baseline",
                   str(base), "--reference", str(ref), "--output", str(out)]
            subprocess.run(cmd, check=True)
            with zipfile.ZipFile(str(out)+".zip") as archive:
                self.assertIsNone(archive.testzip())
            with (out/"C3-matched.csv").open() as f:
                self.assertEqual(len(list(csv.DictReader(f))), 480)
            for file in out.glob("*-C0.jsonl"):
                c0, c1, c2 = [read(file.with_name(file.name.replace("C0", m)))
                              for m in ("C0", "C1", "C2")]
                self.assertEqual(c0[1]["widths"]["8"]["hidden_indices"], list(range(1, 9)))
                self.assertEqual(c1[1]["widths"]["8"]["hidden_indices"], list(range(8)))
                self.assertEqual(set(c2[1]["dev_f1_after"]), {"8", "16", "32"})
                self.assertEqual(c0[0]["dev_f1_after"], c1[0]["dev_f1_after"])
                self.assertEqual(len(c0[1]["clients"]), 90)
                self.assertEqual(len(c2[1]["clients"]), 30)
            retry = subprocess.run(cmd, capture_output=True, text=True)
            self.assertIn("FileExistsError", retry.stderr)


if __name__ == "__main__":
    unittest.main()
