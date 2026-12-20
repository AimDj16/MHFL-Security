import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from e12 import verify


class DiagnosticsTests(unittest.TestCase):
    def test_paired_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            base, out = Path(tmp)/"base", Path(tmp)/"out"
            for path, extra in [(base, []), (out, ["--diagnostics"])]:
                subprocess.run([sys.executable, str(Path(__file__).with_name("pilot.py")),
                                str(path), "--train", "--synthetic", *extra], check=True)
            for file in base.iterdir():
                self.assertEqual(file.read_bytes(), (out/file.name).read_bytes())
            with contextlib.redirect_stdout(io.StringIO()):
                rows = verify(base, out)
                self.assertEqual(len(rows), 32)
                self.assertTrue(all(abs(row[8]) < 1e-5 for row in rows if row[3] == 32))
                (out/"diagnostics"/"42-iid-FedAvg.jsonl").write_text("")
                with self.assertRaisesRegex(ValueError, "Missing diagnostic"):
                    verify(base, out)


if __name__ == "__main__":
    unittest.main()
