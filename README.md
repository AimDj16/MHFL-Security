# MHFL-Security

**Framework migration:** The current IDS and image experiment scripts remain
at their original paths. A new package boundary and read-only image parameter
qualification plan are described in the [architecture guide](docs/architecture/README.md),
[qualification guide](docs/operations/qualify-image-parameters.md), and
[module extension guide](docs/operations/add-module.md). The frozen IMG-192
policy and `IMG-A1-100-v1` registration remain authoritative for historical
runs; the new qualification plan does not launch or resume an attack.

MHFL-Security studies poisoning and structural model heterogeneity in
federated intrusion detection and image classification. The older setup below
still documents the IDS pilot; use its linked study protocols for specific
experiments.

| Study | Current authority and status |
|---|---|
| IDS pilot and later IDS studies | [IDS study index](STUDIES.md) and [methodology records](docs/methodology/); retain each study's own readiness decision |
| IMG-192 image studies | [Frozen image policy](docs/methodology/IMAGE192_POLICY.md); 192 rounds and separate A1, A2, A3 representatives |
| A1 100% HOMO first wave | [Frozen registration](docs/methodology/A1_IMAGE_REGISTRATION.json); stopped/partial workstation outputs require inventory before reuse |
| A1/A2/A3 dose qualification | [Executable exploratory registration](configs/studies/images/IMG-DOSE-QUAL-v1.json) and [PC02/PC07 guide](docs/operations/qualify-image-doses.md); no new primary dose registered yet |
| A2 ordered class event | [Event-only registration](configs/studies/images/IMG-A2-EVENT-v1.json): automobile→truck and Pullover→Coat, selected from verified clean evidence before A2 outcomes |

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
