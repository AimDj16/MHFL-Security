# E6.0-A | Image partition and clean HOMO baselines

Run run_image_e60a_pc01.ps1 -LaunchStamp yyyyMMdd-HHmmss-fff with the timestamp of the E511 launcher checkout. Use a separate PowerShell session on PC01. Dependencies install in an isolated temporary directory. CPU preflight tests run immediately. The exclusive queue lock releases on process exit. Leave both sessions open and PC01 awake.

The queue requires the timestamped E5.11 checkout, its transcript and the unique E511-Capacity directory from that launch interval. It waits for the launcher and training workers to exit. It checks the PASS log, outer and internal SHA-256, E5.11 producer commit, all four replay decisions, 2,316 round filenames and the per-seed and paired summaries. It honours the E5.11 technical pass without imposing performance thresholds. Missing or ambiguous evidence stops the queue. It does not repair or write earlier results.

## Design

Build exactly one partition per dataset from the locked DataHub training split. Fixed partition seed 6001 is independent of training seeds. Stratify by class, keep exact pixel duplicates together across roles and fill the remaining quotas with singletons. Preserve source IDs, positions, class counts, original development membership and sensitivity flags. Save the manifest hash in every allocation. Reserved test excluded.

| Dataset | Client pool | Server KD | Server validation | Development | Per client | Local steps per round |
|---|---:|---:|---:|---:|---:|---:|
| CIFAR-10 | 40500 | 2250 | 2250 | 5000 | 1350 | 44 |
| Fashion-MNIST | 48600 | 2700 | 2700 | 6000 | 1620 | 52 |

Use the pinned adapter to validate original membership and normalisation. Recompute channel population mean and standard deviation on client pixels only, before padding, from uint8 via the same adapter. The original adapter statistics are for provenance only. Neither server role is used for training, calibration or model selection here. Preserve the E5.10 32-pixel input policy. The evaluator recalibrates BN on 1,024 fixed client-pool rows per seed and dataset. This assumes evaluator access to these training inputs.

Train fresh Large ResNet-20 Option A with FedAvg under IID with 30 clients, 10 per matching stratum, full participation, seeds 42 and 211, batch 64, two epochs, SGD with momentum 0.9, weight decay 0.0005 and the unchanged 192-round cosine schedule starting at 0.05. Width is 16/32/64 for all clients. E5.11 is an execution prerequisite only. No model weights are imported.

## Evidence

Primary outcome is mean development macro-F1 over rounds 161 to 192. Delivered and global scores coincide because every client receives the same model. Record both primary and without-flags scopes, accuracy, worst class, per-round and per-class results, GPU telemetry and 772 round files. Retain full parameters at the E5 retention rounds and latest checkpoint. Only resume the same output with the printed -Resume command after an interruption. The source digest, configuration, environment and round contexts must match. If the queue stops before run.json, relaunch without -Resume. Output ZIP and sidecar are published separately from earlier evidence.
