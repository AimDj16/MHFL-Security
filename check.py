"""Run the synthetic pilot twice without reading workstation data."""
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent / "experiments" / "benign"


def execute(*args):
    subprocess.run([sys.executable, *args], cwd=HERE, check=True)


def main():
    execute("test_pilot.py")
    with tempfile.TemporaryDirectory() as tmp:
        a, b = Path(tmp)/"first", Path(tmp)/"replay"
        for folder in (a, b):
            execute("pilot.py", folder, "--synthetic", "--train")
        files = list(a.iterdir())
        if len(files) != 9 or any(p.read_bytes() != (b/p.name).read_bytes() for p in files):
            raise RuntimeError("Synthetic replay mismatch")
        execute("analyse.py", a)
    print("PASS: 8 synthetic pairs reproduced. No real data loaded.")


if __name__ == "__main__":
    main()
