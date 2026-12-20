# PC01 clean image matrix, E5.3 to E5.5

Use the separate development/image-clean-matrix checkout on STU-CZC6237384. Run from the repository root.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\experiments\benign\run_e55_pc01.ps1
```

Keep both E52-HOMO-20261216-192200-620.zip and E52B-CIFAR-20261216-200204-192.zip under the user MHFL-results directory. The launcher checks both digests before and after training. Retain the pinned DataHub interpreter, repository and processed data on D. The child process installs the pinned FedAggHub package in a new target. No IDS checkout or external disk is used.

## Qualification

E5.3 replays balanced IID and five observation-level Dirichlet allocations per seed and dataset. Read severity.csv and the corresponding JSON files for client class counts, width assignments, pooled class counts by tier, entropy, JS divergence in bits, missing classes, dominant fraction and TV. Review flags indicate an IPF class-count error exceeding one before residual fill. Only IID and alpha 0.1 enter training. Both must pass allocation checks. The other values are sensitivity diagnostics.

E5.4 checks every mapped axis against the expected static prefix or FedRolex paper rotation by one unit per round. It counts joint output/input coverage with complete spatial kernels, including the 4 by 4 blocks of the hidden layer, BN affine vectors and the classifier. Static maps repeat identically for all 192 rounds. coverage.csv reports uncovered parameter counts and cumulative client contribution frequencies per tensor. The 16/32/48 configuration is diagnostic only. Require zero uncovered parameters in both methods at 16/32/64. Full coverage does not imply equal exposure. In particular 192 rounds cover less than one 512-unit hidden rotation.

## Training and interpretation

Use the original development-only C7 protocol with 30 clients, full participation, one local epoch, SGD and a 192-round cosine schedule. Preserve the E5.2 training-only BN recalibration assumption and sensitivity flags. Fashion-MNIST uses O0 (batch 256) and CIFAR-10 uses O2 (batch 64). For each dataset and seed (42, 211), load the archived HOMO reference and run HS FedAvg, HM HeteroFL, HM FedRolex, HSM HeteroFL and HSM FedRolex. HM matches the archived IID ownership. HS and HSM share alpha 0.1. Ten clients per tier in HM and HSM retain the same assignments across methods. Width 64 replaces width 48 in the top tier, so the E5.1 heterogeneous pilot is not a direct performance comparator.

Check initial weights, predictions and both confusion matrices against the corresponding HOMO run. Key permutations and augmentation by original client ID, including within tiers. Benchmark one, two and four CUDA streams separately by tier. Require exact first-round agreement with single-stream weights and losses. NumPy aggregation runs on the CPU. Inspect gpu.csv and execution.json for measured performance.

Report 3,860 initial and post-round records across 20 new trajectories. metrics.csv and per_class.csv include both evaluation scopes. paired.csv uses rounds 161 to 192 and reports signed percentage-point contrasts, including 100 times (HSM minus HM minus HS plus HOMO). The model contrast also changes aggregation. Use both seeds descriptively. No reserved test access.

Full states follow E5.2 milestone retention. The latest committed state supports recovery. Append -Resume followed by the printed E55-Images folder name to the launch command to continue with the same checkout and environment. Never run two writers on the same output. The final ZIP includes a verified file inventory. Check remote OneDrive sync after the local copy is verified.
