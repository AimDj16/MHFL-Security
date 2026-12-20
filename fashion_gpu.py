"""Windows lab launcher. Run with py -3.14 fashion_gpu.py from the clean worktree."""
import os
from pathlib import Path
import subprocess
import sys
import time
import venv


def main():
    if sys.version_info[:2] != (3,14) or sys.platform != "win32":
        raise RuntimeError("This launcher uses Windows Python 3.14")
    root=Path(__file__).resolve().parent
    os.chdir(root)
    home=Path.home()
    env=home/".mhfl-envs"/"fashion-cu130-2141"
    python=env/"Scripts"/"python.exe"
    if not python.exists():
        venv.create(env,with_pip=True)
    def execute(*args,**kwargs):
        return subprocess.run([str(python),*args],check=True,**kwargs)
    execute("-m","pip","install","numpy==2.3.5")
    execute("-m","pip","install","torch==2.14.1+cu130","--index-url","https://download.pytorch.org/whl/cu130")
    execute("-m","pip","install","--no-deps","fedagghub @ git+https://github.com/AimDj16/FedAggHub.git@cf4a32e9a95160c6771c9bbf145ea925c748fcd6")
    execute("-m","pip","check")
    script="experiments/benign/fashion.py"
    out=home/"MHFL-results"/("fashion-"+time.strftime("%Y%m%d-%H%M%S"))
    out.mkdir(parents=True,exist_ok=False)
    print("Results:",out,flush=True)
    with (out/"environment.txt").open("w") as dest:
        execute("-m","pip","freeze",stdout=dest)
    execute(script,"--device","cuda","--smoke","--output",str(out/"smoke"))
    execute(script,"--device","cuda","--root",os.environ.get("DATA_ROOT",r"E:\DataHub"),
            "--output",str(out/"fashion"))
    print("Benchmark complete:",out/"fashion.zip")


if __name__=="__main__":
    main()
