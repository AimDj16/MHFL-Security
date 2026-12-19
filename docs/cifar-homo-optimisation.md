# E5.2B | CIFAR-10 clean FedAvg optimisation sensitivity

Run on PC01 in a separate checkout of development/cifar-homo-optimisation.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\experiments\benign\run_e52b_pc01.ps1
```

Keep E52-HOMO-20261216-192200-620.zip in the user MHFL-results directory. Its SHA-256 is pinned in both launchers. Read the original O0 records directly from this archive and verify the checksum before and after training. All new outputs use a unique E52B-CIFAR directory. Append -Resume followed by the printed directory name without its parent path to resume an interrupted queue. The runner checks the run context and contiguous checkpoints. The local OneDriveCommercial copy is verified separately from cloud synchronisation.

## Design

Keep the [E5.2](image-homo-192.md) C7 model, normalisation, IID partitions, 30 fully participating clients, 192 rounds, cosine learning rate, augmentation, SGD and training-only BN recalibration. Use seeds 42 and 211 and evaluate development only, retaining the paired sensitivity analysis. No Fashion-MNIST runs or reserved data are needed.

| Setting | Batch | Local epochs | Steps per client per round | Examples per client per round |
| --- | ---: | ---: | ---: | ---: |
| O0 archived | 256 | 1 | 6 | 1500 |
| O1 | 128 | 1 | 12 | 1500 |
| O2 | 64 | 1 | 24 | 1500 |
| O3 | 256 | 2 | 12 | 3000 |

Keep partial batches. Pair the first epoch order and augmentation across settings. The second O3 epoch uses separate deterministic draws and a new permutation. Retain momentum within both local epochs, resetting at the start of each round. Each contribution retains weight 1500, including O3. Changing batch size also changes BN statistics and the number of optimiser steps. O1 and O3 match in step count but differ in example exposure. The comparisons cannot isolate the causal effect of momentum.

Compare initial parameters, predictions, both confusion matrices, calibration positions and ownership against E5.2. Subsequent training is expected to differ. Benchmark one, two and four independent CUDA streams per trajectory after warm-up. Select the fastest measured policy with exact agreement in round-one client weights and losses against one stream. Retain CPU aggregation, deterministic kernels, atomic recovery, milestone weights and whole-device GPU telemetry. Inspect timings before claiming acceleration.

## Analysis

Use the mean of development macro-F1 over rounds 161 to 192. Subtract the matched O0 value per seed and report changes in percentage points. Review both seeds, within-window SD, worst class by mean F1, sensitivity results, time and energy before selecting a setting. With two seeds the estimates are exploratory. The previously proposed 80% target is a local planning criterion.

The archive includes six new trajectories with 1,158 round records. Combined reports contain eight trajectories including both archived O0 runs. overview.csv averages primary results over seeds. paired.csv contains 16 seed and scope comparisons. compute_s is summed round compute time excluding initialisation and file writing. gpu.csv includes the original O0 sessions for comparison. Exclude O0 when accounting for new energy. Raw O0 checkpoints remain in the original verified ZIP.
