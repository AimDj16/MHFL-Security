"""Launch the paired Fashion-MNIST study with the existing lab CUDA interpreter."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def main():
    root = Path(__file__).resolve().parent
    os.chdir(root)
    scripts = root / "experiments" / "benign"
    sys.path.insert(0, str(scripts))
    from fashion_p1 import BASE, check_reference
    check_reference(BASE, False)

    def run(*args, **kwargs):
        subprocess.run([sys.executable, *args], check=True, **kwargs)

    run(scripts / "run_study.py", "--device", "cuda", "--check")
    results = Path.home() / "MHFL-results" / time.strftime("fashion-p1-%Y%m%d-%H%M%S")
    results.mkdir(parents=True, exist_ok=False)
    print("New results directory:", results, flush=True)
    # Only the imports of the shared benchmark modules need these extra packages.
    with tempfile.TemporaryDirectory(prefix="fashion-p1-") as deps:
        run("-m", "pip", "install", "--only-binary=:all:", "--no-deps", "--target", deps,
            "scikit-learn==1.8.0", "scipy==1.17.0", "joblib==1.5.3", "threadpoolctl==3.6.0")
        with (results / "environment.txt").open("x") as dest:
            run("-m", "pip", "freeze", stdout=dest)
            run("-m", "pip", "freeze", "--path", deps, stdout=dest)
        run(scripts / "fashion_p1.py", "--deps", deps, "--output", results / "fashion-p1")
    print("Benchmark complete:", results / "fashion-p1.zip")


if __name__ == "__main__":
    main()
