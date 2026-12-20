"""Isolated 96-round image attack-dose qualification, never a primary study."""

import argparse
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
import shutil
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[4]
PLAN = ROOT / "configs/studies/images/IMG-DOSE-QUAL-v1.json"
HOSTS = {"STU-CZC623738D": ("PC02", "cifar10"),
         "STU-CZC623738R": ("PC07", "fashion-mnist")}
SEEDS = (17, 29)
WINDOW = range(65, 97)


def load_plan() -> dict:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    policy = ROOT / "docs/methodology/IMAGE192_POLICY.md"
    event = ROOT / plan["a2_event_registration"]
    if (plan["id"] != "IMG-DOSE-QUAL-v1" or
            plan["status"] != "REGISTERED_EXPLORATORY_NOT_CONFIRMATORY" or
            sha256(policy.read_bytes()).hexdigest() != plan["policy_sha256"] or
            sha256(event.read_bytes()).hexdigest() != plan["a2_event_registration_sha256"] or
            json.loads(event.read_text())["status"] != "EVENT_FROZEN_DOSE_UNREGISTERED" or
            plan["qualification_seeds"] != list(SEEDS) or
            plan["confirmatory_seeds"] != [42, 211] or
            plan["condition"] != "HOMO" or plan["mechanism"] != "FedAvg" or
            plan["width"] != 8 or plan["compromised_client_percent"] != 20 or
            plan["training_rounds"] != 96 or plan["primary_window"] != [65, 96]):
        raise ValueError("Changed image dose qualification registration")
    grid = plan["dose_grid"]
    if any(grid[key] != [0.25, 0.5, 1.0] for key in
           ("A1_fraction_of_all_compromised_client_rows",
            "A2_fraction_of_source_rows", "A3_rms_multiplier")):
        raise ValueError("Changed qualification dose grid")
    for dataset in plan["datasets"]:
        ref = plan["a3_reference"][dataset + "_rms"]
        values = plan["a3_reference"]["absolute_sigma"][dataset]
        if any(not math.isclose(value, ref * dose, rel_tol=1e-10)
               for value, dose in zip(values, grid["A3_rms_multiplier"], strict=True)):
            raise ValueError("Changed A3 sigma calculation")
    return plan


def effect(clean: list[dict], attacked: list[dict], kind: str,
           source: int | None = None, target: int | None = None) -> float:
    """Signed pp effect in the prespecified 32-round exposure window."""
    if len(clean) != 97 or len(attacked) != 97:
        raise ValueError("Qualification needs round 0 through 96")
    def value(history, round_index):
        model = history[round_index]["models"]["8"]["primary"]
        if kind == "A2":
            row = model["confusion"][source]
            n = sum(row)
            if n <= 0:
                raise ValueError("Missing A2 source support")
            return row[target] / n
        return model["macro_f1"]
    if kind not in ("A1", "A2", "A3"):
        raise ValueError("Unknown representative")
    gaps = [(value(attacked, r) - value(clean, r)) if kind == "A2" else
            (value(clean, r) - value(attacked, r)) for r in WINDOW]
    if not all(math.isfinite(v) for v in gaps):
        raise ValueError("Nonfinite qualification effect")
    return 100 * sum(gaps) / len(gaps)


def select_doses(rows: list[dict]) -> dict:
    """Smallest dose with four positive cells and mean effect >= 5 pp."""
    if len(rows) != 36:
        raise ValueError("Expected all 36 attack pilot cells")
    decisions = {}
    for kind in ("A1", "A2", "A3"):
        eligible = []
        for dose in (0.25, 0.5, 1.0):
            cells = [r for r in rows if r["kind"] == kind and r["dose"] == dose]
            expected = {(d, s) for d in ("cifar10", "fashion-mnist") for s in SEEDS}
            if {(r["dataset"], r["seed"]) for r in cells} != expected or len(cells) != 4:
                raise ValueError("Incomplete or duplicate pilot cells")
            values = [r["effect_pp"] for r in cells]
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in values):
                raise ValueError("Nonfinite pilot effect")
            if all(v > 0 for v in values) and sum(values) / 4 >= 5:
                eligible.append(dose)
        decisions[kind] = min(eligible) if eligible else None
    return decisions


def analyse(archives: list[Path]) -> dict:
    """Verify the two complete pilot archives before applying the frozen rule."""
    if len(archives) != 2:
        raise ValueError("Expected PC02 and PC07 archives")
    plan = load_plan()
    combined = []
    seen = set()
    for path in archives:
        h = sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
                h.update(block)
        actual = h.hexdigest()
        if actual != path.with_suffix(path.suffix + ".sha256").read_text().strip().lower():
            raise ValueError("Archive sidecar mismatch: " + str(path))
        with ZipFile(path) as z:
            inventory = json.loads(z.read("SHA256.json"))
            if (set(z.namelist()) != set(inventory) | {"SHA256.json"} or
                    any(sha256(z.read(name)).hexdigest() != digest
                        for name, digest in inventory.items())):
                raise ValueError("Archive inventory mismatch: " + str(path))
            run = json.loads(z.read("run.json"))
            complete = json.loads(z.read("complete.json"))
            rows = json.loads(z.read("pilot_effects.json"))
            pc = run["workstation"]
            dataset = run["dataset"]
            expected_cases = {
                f"{dataset}-{seed}-HOMO-FedAvg-w8-{suffix}"
                for seed in SEEDS for suffix in
                ("clean", *(f"{kind}-dose{index}" for kind in ("A1", "A2", "A3")
                             for index in (1, 2, 3)))
            }
            expected_checkpoints = {
                f"{case}/round-{r:03}.npz"
                for case in expected_cases for r in range(97)
            }
            if (pc not in ("PC02", "PC07") or pc in seen or
                    dataset != ("cifar10" if pc == "PC02" else "fashion-mnist") or
                    run["registration_sha256"] != sha256(PLAN.read_bytes()).hexdigest() or
                    run["datahub"] != plan["datahub_commit"] or
                    run["fedagghub_commit"] != plan["fedagghub_commit"] or
                    complete["registration_sha256"] != run["registration_sha256"] or
                    complete["checkpoints"] != 1940 or set(complete["cases"]) != expected_cases or
                    {n for n in inventory if n.endswith(".npz")} != expected_checkpoints or
                    len(rows) != 18 or any(r["dataset"] != dataset for r in rows)):
                raise ValueError("Incomplete or wrong pilot archive: " + str(path))
            seen.add(pc)
            combined.extend(rows)
    return dict(registration=plan["id"], archives=[str(p) for p in archives],
                selected_doses=select_doses(combined), pilot_effects=combined)


def run(args) -> None:
    import numpy as np
    import torch
    import fedagghub

    sys.path.insert(0, str(ROOT / "experiments/benign"))
    import image_fl as f
    import night192 as night
    from image_e60a import immutable, prepare
    from image_attacks import ImageAttack

    plan = load_plan()
    host = platform.node().upper()
    if host not in HOSTS:
        raise ValueError("Dose qualification is assigned only to PC02 and PC07")
    pc, dataset = HOSTS[host]
    if args.out.name != "IMG-DOSE-QUAL-v1-" + pc:
        raise ValueError("Wrong isolated qualification output name")
    if (f.git(args.repo, "rev-parse", "HEAD") != plan["datahub_commit"] or
            os.environ.get("DOSE_FED_PIN") != plan["fedagghub_commit"] or
            f.git(ROOT, "status", "--porcelain", "--untracked-files=no") or
            torch.cuda.device_count() != 1 or
            shutil.disk_usage(args.out.parent).free < 12 * 1024 ** 3):
        raise ValueError("Unqualified code, dependencies, CUDA or free disk")
    folder, doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    if args.out.with_suffix(".zip").exists():
        raise ValueError("Qualification archive already exists; inspect it separately")
    args.out.mkdir(exist_ok=True)
    event = json.loads((ROOT / plan["a2_event_registration"]).read_text())["events"][dataset]
    env = dict(registration=plan["id"], registration_sha256=sha256(PLAN.read_bytes()).hexdigest(),
               a2_event_sha256=plan["a2_event_registration_sha256"], dataset=dataset,
               workstation=pc, hostname=host, method="FedAvg", mode="HOMO", width=8,
               clients=30, participation=30, compromised_client_percent=20,
               rounds=96, seeds=list(SEEDS), split_seed=6001, split=[90, 5, 5],
               epochs=2, batch=64, datahub=f.DH, handoff=f.LOCK,
               fedagghub_commit=plan["fedagghub_commit"], fedagghub=fedagghub.__version__,
               torch=str(torch.__version__), numpy=np.__version__, gpu=torch.cuda.get_device_name(0),
               commit=f.git(ROOT, "rev-parse", "HEAD"), exploratory=True,
               reserved_test_accessed=False)
    immutable(args.out / "run.json", env)
    cpu, _ = prepare(args, folder, doc, dataset, None)
    adapter = f.read(args.out / (dataset + "-adapter.json"))
    vocabulary = json.dumps(adapter["classes"], ensure_ascii=False,
                            separators=(",", ":")).encode("utf-8")
    if sha256(vocabulary).hexdigest() != event["class_names_sha256"]:
        raise ValueError("A2 event vocabulary differs from qualified DataHub adapter")
    labels = cpu[1]
    partition = f.read(args.out / (dataset + "-partition.json"))
    source_ids = np.asarray(partition["roles"]["client_training"]["source_ids"])
    data = tuple(torch.tensor(a, device="cuda") for a in cpu[:3]) + cpu[3:]
    rows, cases = [], []
    for seed in SEEDS:
        owner, allocation = f.assignment(labels, seed, False, .5)
        counts = np.bincount(10 * owner + labels, minlength=300).reshape(30, 10)
        if not np.all(counts == len(labels) // 300):
            raise ValueError("IID client class balance changed")
        strata = np.random.default_rng([seed, 90]).permutation(np.repeat(np.arange(3), 10))
        cal = np.random.default_rng([seed, 817]).permutation(len(labels))[:1024]
        mark = dict(owner=owner, allocation=allocation["allocation"], counts=counts,
                    widths=[64] * 30, stage_channels=[16, 32, 64], matching_strata=strata,
                    partition_sha256=f.digest(args.out / (dataset + "-partition.json")),
                    calibration_positions=cal, calibration_ids=source_ids[cal])
        mark, widths, groups = night.ownership(dataset, seed, "HOMO", labels, mark, 8)
        clean_name = f"{dataset}-{seed}-HOMO-FedAvg-w8-clean"
        clean = night.trajectory(args.out / clean_name, seed, data, mark, widths, groups, env, limit=96)
        cases.append(clean_name)
        for kind in ("A1", "A2", "A3"):
            for index, dose in enumerate((0.25, 0.5, 1.0)):
                config = dict(kind=kind, percent=20)
                if kind in ("A1", "A2"):
                    config["fraction"] = dose
                if kind == "A2":
                    config.update(source=event["source_id"], target=event["target_id"])
                if kind == "A3":
                    config.update(mode="additive",
                                  sigma=plan["a3_reference"]["absolute_sigma"][dataset][index])
                attack = ImageAttack(config, mark["owner"], mark["matching_strata"], labels, seed)
                name = f"{dataset}-{seed}-HOMO-FedAvg-w8-{kind}-dose{index+1}"
                history = night.trajectory(args.out / name, seed, data, mark, widths, groups,
                                           env, limit=96, attack=attack)
                rows.append(dict(dataset=dataset, seed=seed, kind=kind, dose=dose,
                                 config=config, case=name, clean_case=clean_name,
                                 effect_pp=effect(clean, history, kind,
                                                  event["source_id"], event["target_id"])))
                cases.append(name)
                print("VERIFIED QUALIFICATION", name, len(cases), "/20", flush=True)
    if len(cases) != 20 or len(list(args.out.glob("*/round-*.npz"))) != 20 * 97:
        raise ValueError("Incomplete dose qualification")
    immutable(args.out / "pilot_effects.json", rows)
    immutable(args.out / "complete.json", dict(cases=cases, checkpoints=20 * 97,
                                               registration_sha256=env["registration_sha256"]))
    night.archive(args.out, args.out.with_suffix(".zip"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analyse", type=Path, nargs=2, metavar=("PC02_ZIP", "PC07_ZIP"))
    for field in ("repo", "root", "out"):
        parser.add_argument("--" + field, type=Path)
    args = parser.parse_args()
    if args.analyse:
        if any(getattr(args, field) for field in ("repo", "root", "out")):
            parser.error("--analyse is separate from a workstation run")
        print(json.dumps(analyse(args.analyse), indent=2))
    else:
        if not all(getattr(args, field) for field in ("repo", "root", "out")):
            parser.error("--repo, --root and --out are required for a workstation run")
        run(args)


if __name__ == "__main__":
    main()
