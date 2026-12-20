# E4.4 | Clean IDS model heterogeneity on PC02

Run from a dedicated checkout of development/clean-ids-e44. In Windows PowerShell use the E4 training interpreter if its path is available.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\experiments\benign\run_e44_pc02.ps1 -PythonExe $python
```

Omit -PythonExe to search local environments. The launcher checks Python, NumPy, Torch, FedAggHub and CUDA against E4 run.json. No installation or external drive is needed. Keep the E4-Optimisation-20261216-171602.zip archive under the user MHFL-results folder. Its SHA-256 is pinned before and after training. Only the qualified train and development partitions under D:\ResearchData\DataHub are loaded by the original N5 adapters. Do not change Windows accounts during execution. Sleep or logout can interrupt the queue.

## Design

Both datasets use 30 clients with full participation, seeds 42 and 211, SGD at 0.05, batch size 128, and 192 rounds. Every round starts a fresh local optimiser. Match the selected IID allocation for HM and the original balanced observation-level Dirichlet alpha 0.1 allocation for HSM. Verify all eight archive manifests and initial development confusion matrices before training. Keep ten clients at each of the original M3 width fractions, assigned by the same seeded permutation for both methods and allocations.

| Dataset | Policy | Local epochs | Small | Medium | Full |
| --- | --- | ---: | --- | --- | --- |
| ToN-IoT | A4 epochs5 | 5 | 32, 16 | 64, 32 | 128, 64 |
| 5G-NIDD | A0 base | 1 | 8 | 16 | 32 |

Each tier retains the complete input and output label order. Use the installed FedAggHub dev8 HeteroFL static prefix or FedRolex paper convention at step one. Validate input, output and bias indices on every layer at every round. Use the mapped parameter aggregators with uniform means over contributing clients and all classes. No separate local scaling, class masking or BN modifications are added. The comparison isolates the library mapping strategies under the common MLP training protocol. For A4, 192 rounds cover 1.5 first-layer rotations and three second-layer rotations. Full clients cover all coordinates every round, but the smaller tiers do not have equal accumulated first-layer exposure. Avoid attributing the full FedAvg contrast to width alone.

## Execution and recovery

Before each trajectory compare grouped training within each tier with serial clients on three reference rounds. Use the E4 tolerances and replay the union of failed clients serially. Verify corrected outputs and skip redundant grouped work for entirely serial tiers. The three-round check does not prove equivalence at every later round. Data and local training stay on CUDA and mapped aggregation runs on the CPU. Record whole-device power, utilisation, memory, temperature and energy coverage, including separate qualification sessions. Review replay counts when interpreting runtime.

Use -Preflight for verification only. A normal invocation includes preflight. For a partial queue append -Resume followed by the printed E44-IDS-yyyyMMdd-HHmmss-fff folder name without the parent path. Use the same checkout, user, cache and environment. Checkpoints are atomic per round. The launcher skips completed archives on resume. Keep the original E4 archive for all continuations.

A complete run contains 16 histories and 3,088 checkpoints. comparison.csv reports global scores and delta_pp relative to matched E4 FedAvg. paired.csv gives the signed FedRolex minus HeteroFL macro-F1 difference over rounds 161 to 192 per seed in percentage points. Review global.csv, per_class.csv, windows.csv, class_changes.csv, training_energy.csv and the per-round client diagnostics. The ZIP contains an internal checksum inventory. The external digest, ZIP and console logs are copied to the local OneDriveCommercial folder when available. Verify cloud synchronisation separately.

CPU validation from experiments/benign uses python -m unittest test_ids_matrix test_optimise test_clean_matrix test_gpu_clients and python ids_matrix.py NEW_OUTPUT --smoke. The latter uses generated data for two rounds and never reads the workstation cache.
