# Class-level evidence and the CUDA runner

## Research question

Do matched federated model configurations differ in how much class recall changes under the existing untargeted conditions, and do server-side flags track those changes? Keep the prediction and detector outcomes separate. A client can be flagged with no change in model predictions. A drop in class recall alone cannot establish a targeted redirection or a model backdoor.

## What the label counts support

The [frozen HPA split](https://github.com/AimDj16/AI-Security-DataHub/blob/f6bd1540801b49d30a98de21a1981d0378be963d/docs/methodology/normalisation-qualification.md#L1170-L1192) has 147,701 training rows and 21,110 development rows. The table is in [schema order](https://github.com/AimDj16/AI-Security-DataHub/blob/f6bd1540801b49d30a98de21a1981d0378be963d/src/datahub/preparation/ton_iot.py#L19-L35). `backdoor` denotes a traffic category. It says nothing about whether a learned model has a backdoor.

| Class | Train | Development | Approximate precision in percentage points |
|---|---:|---:|---:|
| normal | 34,233 | 4,537 | ±1.45 |
| backdoor | 14,118 | 2,179 | ±2.10 |
| ddos | 14,219 | 2,111 | ±2.13 |
| dos | 14,256 | 2,115 | ±2.13 |
| injection | 14,228 | 2,117 | ±2.13 |
| mitm | 744 | 113 | ±9.07 |
| password | 13,992 | 2,006 | ±2.19 |
| ransomware | 13,935 | 1,953 | ±2.22 |
| scanning | 13,995 | 1,997 | ±2.19 |
| xss | 13,981 | 1,982 | ±2.20 |

Precision is a planning calculation for a single proportion at 50% under independent sampling. The Wilson half-width is 98 / sqrt(n + 1.96²) percentage points. These are neither observed performance intervals nor intervals for paired differences. The [N5 validation](https://github.com/AimDj16/AI-Security-DataHub/blob/f6bd1540801b49d30a98de21a1981d0378be963d/docs/methodology/normalisation-qualification.md#L2345-L2367) found 148,718 distinct transformed groups overall with disjoint train and development partitions. Subtracting [129,660 training groups](https://github.com/AimDj16/AI-Security-DataHub/blob/f6bd1540801b49d30a98de21a1981d0378be963d/docs/methodology/normalisation-qualification.md#L2448-L2481) gives 19,058 development groups. Duplicates limit precision. Even different feature groups may be correlated.

Report all ten classes in schema order. Keep MITM in macro results and report it separately as a low-support estimate. One MITM row changes recall by 0.885 percentage points. Check which classes actually occur in each width group for both seeds and distributions. Avoid selecting a directional hypothesis from the largest observed error among 90 ordered class pairs. That would reuse the evaluation data for selection.

## Run in a separate Windows worktree

From the original repository root in a **new PowerShell window**, use a fresh directory. The running process can keep its original checkout and files. Leave its environment intact.

```powershell
$repo = (Get-Location).Path
$python = Join-Path $repo ".venv\Scripts\python.exe"
$allocation = Join-Path $repo "outputs\benign-e13\allocation.json"
$env:DATA_ROOT = "E:\DataHub"
git fetch origin
if ($LASTEXITCODE -ne 0) { throw "Fetch failed" }
git worktree add --detach ..\MHFL-evidence origin/development/evidence-cuda
if ($LASTEXITCODE -ne 0) { throw "Worktree creation failed" }
Set-Location ..\MHFL-evidence
& $python experiments/benign/class_support.py --root "$env:DATA_ROOT" --allocation "$allocation" --output outputs/class-support.csv
if ($LASTEXITCODE -ne 0) { throw "Support audit failed" }
& $python experiments/benign/run_study.py --device cuda --check
if ($LASTEXITCODE -ne 0) { throw "CUDA preflight failed" }
```

The class audit uses the pinned DataHub train and development partitions and validates the four E1.3 allocations. It needs no training. Each setting repeats the same global totals. Do not sum them across settings. A mixed group contains multiple labels and contributes to each represented class.

The device check performs a forward and backward pass. If the existing environment is CPU-only, create a separate Python 3.12 environment. Install a CUDA build of the repository's pinned PyTorch version compatible with the NVIDIA driver using the [official PyTorch installation guidance](https://pytorch.org/get-started/locally/). Install requirements-datahub.txt, pandas and scikit-learn in that environment, set `$python` to its interpreter and repeat the check. Avoid changing packages under the running experiment.

Run a two-round synthetic check first. For a fresh matched study with the three existing **untargeted** conditions, run the second command. Omit `--attacks` for a clean study only. Choose a fresh output path for every run.

```powershell
& $python experiments/benign/run_study.py --device cuda --synthetic --output outputs/gpu-check
if ($LASTEXITCODE -ne 0) { throw "Synthetic replay failed" }
& $python experiments/benign/run_study.py --device cuda --root "$env:DATA_ROOT" --qualified "$allocation" --attacks --output outputs/gpu-study
if ($LASTEXITCODE -ne 0) { throw "Study failed" }
```

Only the reviewed allocation crosses devices. The runner regenerates the pilot, E1.2 and E1.3 on the selected device, checks exact replays and runs the observer. CPU and GPU arithmetic may differ. Use `--device cpu` for a complete CPU run. CUDA uses full-precision matrix multiplication, deterministic algorithms and unweighted mean negative log likelihood for integer labels. Local training, development inference and loss probes run on the selected device. NumPy aggregation, group summaries and scikit-learn use the CPU. A small MLP can be slower on a GPU. No speedup is assumed.

`environment.json` records the selected hardware and software. Look for `attacks/verified.json` and successful study completion before interpreting the CSV files. With a clean study use `clean/` instead. Detector scoring is separate and optional.

```powershell
& $python experiments/benign/ead_r2.py outputs/gpu-study/attacks outputs/gpu-study/directions --jobs 6
& $python experiments/benign/ead_r2.py outputs/gpu-study/attacks outputs/gpu-study/magnitudes --magnitudes --jobs 6
```

## Analysis plan

* Pair by seed, distribution, control, model width, round and true class. C0 and C1 each evaluate one shared parent at width 32. C2 evaluates three independently aggregated models. Client width and parent width answer different questions.
* Use the mean of within-round differences over rounds 17–32, consistent with the previous screening window. Report round 32 separately. Summarise seeds 42 and 211 individually. Rounds, nested prevalence levels and duplicate feature rows are dependent. Two seeds support exploratory comparisons only.
* In `attacks/class-evidence.csv`, recall drop equals (new errors − recoveries) / class rows. A blank conditional rate means no baseline-correct observations. Each distinct development feature group receives equal weight within its true class in the group columns. These aggregates retain no row IDs or raw predictions.
* Show paired macro F1 drop from `attack-utility.csv` and per-class recall alongside detector recall lift, precision and benign false-positive rates. Detector flags do not enter aggregation in this protocol. A high flag rate does not demonstrate mitigation.
* The earlier CPU run retained aggregate F1 and update evidence only. A class report cannot be reconstructed from those summaries. Synthetic metrics test the wiring only.

## Assessing a prespecified error with independent evidence

For a separately supplied, blinded benchmark, define the error event, evaluation cohort, minimum meaningful change and unrelated-class utility tolerance before inspecting predictions. Exclude examples where the specified error would actually be correct. Retain the same examples in every comparison. Record the exact provenance of model training and panel construction separately.

**Directional errors.** Compare the frequency of a prespecified wrong outcome under a reference and candidate on the same true-class examples. Report both rates, their difference, the number of changes in both directions, and the fraction of reference-correct cases newly showing the event. Check unrelated classes for broad degradation. Even strong directional evidence cannot identify how the training labels were changed without independent records.

**Conditional errors.** Use matched original, independently validated label-preserving variant and benign placebo observations for both models. Compute the candidate-minus-reference difference on variants, then subtract that difference on originals. Repeat for placebo. A comparable placebo effect weakens a specificity claim. For example, if both models' error rates rise by 20 percentage points on variants, the interaction is zero. A large raw variant error rate alone would be misleading. Also check correctness on the original and variant examples. Neither test proves intentional poisoning.

`paired_audit.py` analyses one existing blinded panel at a time. It does not accept traffic, class mappings, model files or transformation instructions. The study runner does not create these external panels. Use unique pseudonymous sample IDs, stable group IDs and codes C (correct), E (specified error) or O (other error). Use the first four columns alone for ordinary paired comparisons. A conditional panel requires all eight columns.

```text
sample,group,reference,candidate,reference_variant,candidate_variant,reference_placebo,candidate_placebo
```

```powershell
& $python experiments/benign/paired_audit.py panel.csv outputs/paired-audit.json
```

Read the event changes and interactions in both `by_row` and `by_group`. Positive differences mean more of the specified error. Rates are fractions. Keep the source data and label definition blinded during analysis. For confirmatory inference, collect independent seeds and use a separately approved evaluation set. Resample matched groups together when estimating within-run uncertainty. The reserved test partition remains untouched.

[BackdoorBench](https://scispace.com/papers/backdoorbench-a-comprehensive-benchmark-of-backdoor-learning-242432ne) motivates standardized comparisons. [FedNoRo](https://scispace.com/papers/fednoro-towards-noise-robust-federated-learning-by-19fd51vk) discusses class imbalance and heterogeneous label noise in federated learning. The paired contrasts here are proposed study measures. Neither paper establishes any ToN-IoT result.

## H0 homogeneous FedAvg

Fresh run_study.py runs now include H0 alongside C0–C2. Use --controls heterogeneous for the original grid. With --attacks the complete grid has 16 clean and 144 affected trajectories. H0 adds four clean and 36 affected trajectories. The earlier E1.3 archive remains unchanged.

H0 trains all 30 clients on the same width-32 model and aggregates by sample count. Each clean round must match the original E1.2 FedAvg norms, client diagnostics and parent F1. The seeded strata determine placement only, preserving client identities across controls. All clients share the full update for directional scoring. Use raw global detection against C0 and C1. Within-width gaps are undefined for H0. C2 has separate fits and is a different comparison. H0 versus C0 changes aggregation as well as local architecture.

To add only H0 to an existing GPU study, use its completed reference directories and the same GPU environment. Choose new output names. For existing CPU references use --device cpu and the original CPU interpreter. Direct replay_r2.py continues to default to the original C0–C2 grid.

```powershell
$d = "outputs/gpu-study"
& $gpuPython experiments/benign/replay_r2.py --device cuda --root "$env:DATA_ROOT" --controls homogeneous --attacks --class-evidence --baseline "$d/benign-observation" --reference "$d/benign-e12" --prior "$d/benign-e13" --output outputs/h0
if ($LASTEXITCODE -ne 0) { throw "H0 failed" }
& $gpuPython experiments/benign/attack_utility.py outputs/h0 outputs/h0-utility.csv
& $gpuPython experiments/benign/ead_r2.py outputs/h0 outputs/h0-directions --jobs 6
& $gpuPython experiments/benign/ead_r2.py outputs/h0 outputs/h0-magnitudes --magnitudes --jobs 6
```
