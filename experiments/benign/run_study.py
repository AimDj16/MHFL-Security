"""Run fresh, device-matched MHFL references and measure development class recall."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def preflight(device):
    from torch_device import configure_device, cross_entropy
    import numpy as np
    import torch

    target = configure_device(device)
    model = torch.nn.Sequential(torch.nn.Linear(909, 32), torch.nn.ReLU(), torch.nn.Linear(32, 10)).to(target)
    # Exercise forward and backward on the selected device before creating any files.
    x = torch.ones((128, 909), device=target)
    cross_entropy(model(x), torch.arange(128, device=target) % 10).backward()
    grad = model[0].weight.grad
    if grad.device.type != device or not torch.isfinite(grad).all().item():
        raise RuntimeError("Device check failed")
    info = dict(device=device, python=platform.python_version(), torch=torch.__version__,
                numpy=np.__version__, deterministic=torch.are_deterministic_algorithms_enabled())
    if device == "cuda":
        info.update(gpu=torch.cuda.get_device_name(), cuda=torch.version.cuda,
                    compute_capability=torch.cuda.get_device_capability(),
                    cublas_workspace=os.environ.get("CUBLAS_WORKSPACE_CONFIG"))
    print(json.dumps(info, indent=2), flush=True)
    return info


def commands(args):
    """Each dependent stage consumes only references generated in this run."""
    out = args.output.resolve()
    src = ["--synthetic"] if args.synthetic else ["--root", args.root.resolve()]
    device = ["--device", args.device]
    pilot, ref, prior = [out/name for name in ("benign-observation", "benign-e12", "benign-e13")]
    qualification = [] if args.synthetic else ["--qualified", args.qualified.resolve()]
    evidence = out/("attacks" if args.attacks else "clean")
    if not args.synthetic:
        yield ["class_support.py", *src, "--allocation", args.qualified.resolve(),
               "--output", out/"class-support.csv"]
    yield ["pilot.py", pilot, *src, *device, "--train", *qualification]
    if args.synthetic:
        yield ["class_support.py", *src, "--allocation", pilot/"allocation.json",
               "--output", out/"class-support.csv"]
    yield ["run_e12.py", *src, *device, "--baseline", pilot, "--output", ref]
    yield ["run_e13.py", *src, *device, "--baseline", pilot, "--reference", ref, "--output", prior]
    yield ["replay_r2.py", *src, *device, "--baseline", pilot, "--reference", ref,
           "--prior", prior, "--output", evidence, "--class-evidence", "--controls", args.controls,
           *(["--attacks"] if args.attacks else [])]
    if args.attacks:
        yield ["attack_utility.py", evidence, out/"attack-utility.csv"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device", choices=("cuda", "cpu"), required=True)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--check", action="store_true", help="Test the device without loading data")
    src.add_argument("--synthetic", action="store_true")
    src.add_argument("--root", type=Path)
    p.add_argument("--qualified", type=Path, help="Previously reviewed observation allocation.json")
    p.add_argument("--output", type=Path)
    p.add_argument("--controls", choices=("all","heterogeneous"), default="all")
    p.add_argument("--attacks", action="store_true", help="Include the existing untargeted conditions")
    args = p.parse_args()
    if args.check:
        preflight(args.device)
        return
    if not args.output or (args.root and not args.qualified):
        p.error("Provide a fresh --output and, for real data, --qualified PATH")
    if args.output.exists():
        raise FileExistsError("Choose a fresh study directory")
    if args.qualified and args.qualified.resolve().parent in args.output.resolve().parents:
        p.error("Keep results outside the reference directory")
    # Release the preflight CUDA context before launching the training processes.
    check = subprocess.check_output([sys.executable, str(Path(__file__).resolve()),
                                     "--device", args.device, "--check"], text=True)
    print(check, end="", flush=True)
    info = json.loads(check)
    info.update(synthetic=args.synthetic, untargeted=args.attacks)
    if args.root:
        info["allocation_sha256"] = hashlib.sha256(args.qualified.read_bytes()).hexdigest()
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"environment.json").write_text(json.dumps(info, indent=2))
    for script, *options in commands(args):
        print("Running", script, flush=True)
        subprocess.run([sys.executable, str(HERE/script), *options], check=True)
    print("Study complete", args.output)


if __name__ == "__main__":
    main()
