# MHFL-Security

Does structural model heterogeneity change how often benign clients are flagged by server-side anomaly detection? This repository contains the experimental protocol and a first diagnostic for federated intrusion detection.

## MH-00 · Windows setup

Use Python 3.12, Git and an account with read access to the dependency repositories. From the root of a fresh checkout in PowerShell, run

```powershell
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements-datahub.txt
& $python -m pip check
& $python check.py
```

For synthetic checks alone, requirements.txt suffices. The check runs five unit tests, then repeats eight two-round synthetic configurations on CPU and compares their logs byte for byte. No workstation data or GPU is required. Direct research dependencies are pinned. Record pip freeze for the real environment.

## MH-01 and MH-02 · Read-only qualification

Set DATA_ROOT to the existing storage root containing processed/ton-iot/hpa-v1-r0-n5-float32-v1. Keep the data outside Git. From the repository root, run

```powershell
if (-not $env:DATA_ROOT) { throw "Set DATA_ROOT to the DataHub storage root" }
& $python experiments/benign/pilot.py outputs/qualification-observation --root "$env:DATA_ROOT"
```

The DataHub adapter checks the manifest and reads train and development only. Inspect outputs/qualification-observation/allocation.json. Review class counts across clients and width groups before proceeding. No training occurs here. Existing output directories are never reused.

## MH-03 and MH-04 · Paired feasibility screen

Read the [protocol and decision criteria](experiments/benign/README.md) first. Its commands use the experiment directory as the working directory. If using the qualification above, supply the absolute path to its allocation.json when training. Real training requires the same allocation as the supplied report.

The pilot compares FedAvg with FedRolex in paper mode. The first diagnostic flags a fixed fraction offline using norm and RMS. It cannot establish poisoning detection performance. Neither the reserved test set nor a paid compute service is used.

Migrated from [FedAggHub PR #13](https://github.com/AimDj16/FedAggHub/pull/13). Aggregation remains in FedAggHub. Dataset handling remains in AI-Security-DataHub.

## Untargeted poisoning experiments

See the [attack protocol and commands](experiments/benign/ATTACKS.md) for separate label-flipping, Gaussian-noise and sign-flipping training runs and paired detector evaluation.

## CUDA and class-level evidence

The [workstation guide and research protocol](experiments/benign/EVIDENCE.md) covers the read-only ToN-IoT class audit, fresh CPU or NVIDIA CUDA runs, matched recall changes and interpretation of independent blinded evaluation panels.
