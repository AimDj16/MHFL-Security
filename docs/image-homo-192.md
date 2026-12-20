# E5.2 | Clean image convergence on PC01

Use a separate checkout of development/image-homo-192. Run from its root in Windows PowerShell.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\experiments\benign\run_e52_pc01.ps1
```

The only prior result required is PC01-Images-20261216-190856-080.zip under the user MHFL-results directory. The runner checks its pinned SHA-256 before and after execution. The DataHub interpreter, registered processed images and handoff stay on D as in [E5.1](image-benign-pc01.md). Dependencies use a separate installation target. Keep the original archive in place throughout the run.

## Protocol

Four independent trajectories use Fashion-MNIST and CIFAR-10 with seeds 42 and 211. Each starts from the E5.1 initialisation, then runs 192 rounds of sample-weighted FedAggHub FedAvg with all 30 IID clients at width 64. Use one local epoch, C7 augmentation, batch size 256, fresh local SGD with momentum 0.9 and weight decay 0.0005, and learning rate 0.025 times (1 + cos(pi r / 192)) for zero-based r from 0 to 191. Round 0 is the untrained evaluation. There is no early stopping or test access.

As in E5.1, BN affine parameters participate in aggregation. Running statistics remain local and reset each round. Evaluation recalibrates the master on four fixed training-only batches of 256, an assumption of pooled simulator access. Keep all development observations in primary metrics and separately report the same predictions without flagged observations.

## Execution controls

Benchmark the E5.1 sequential path against independent single-client kernels on one, two and four CUDA streams. Each candidate stages the global parameters once, prepares deterministic orders and draws together, and batches transfers back to NumPy. After warm-up, only candidates matching all first-round client weights and losses exactly can beat the serial fallback. One timing is indicative. Replay rounds 0 through 3 against archived global parameters, predictions and both confusion matrices. A mismatch stops execution. This verifies the prefix only. Review execution.json before claiming acceleration. GPU samples measure the entire device. Qualification and training are separate, including session coverage after a restart.

## Evidence

Every new run has a unique E52-HOMO folder, log, ZIP and SHA-256 sidecar. Check the verified local OneDriveCommercial copy and confirm cloud sync separately. A clean run produces 772 round records, 1,544 metric rows, 15,440 class rows and eight summaries. Each round retains client diagnostics, predictions and confusion matrices. Full weights are retained at rounds 0 to 3, 20, 32, 50, 64, 96, 128, 160, 192 and each multiple of 16. During training the latest complete state always remains available. The programme only compacts its own preceding non-milestone state after a successful atomic checkpoint.

For an interruption, append -Resume E52-HOMO-yyyyMMdd-HHmmss-fff to the command, substituting the exact printed folder name. Keep the same checkout and environment. An existing completed ZIP skips training. Review telemetry for gaps after interruptions.

Report final development accuracy and macro-F1, mean and population SD of macro-F1 across rounds 161 to 192, and the signed change in percentage points from the preceding 32-round window. Inspect per-class recall and F1. Round-to-round SD measures temporal variation within one seed. It does not quantify uncertainty across seeds. The round budget is fixed for this clean comparison and does not imply convergence.
