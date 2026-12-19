# E6.0-B | Image HS controls on PC03

Run run_image_e60b_pc03.ps1 in a dedicated PowerShell process. Stop any accidental PC03 E6.0-A duplicate in its original window first. Leave PC01 running. The worker shares the local lock with the PC03 HOMO launcher and never reads or writes its output directory. It refuses a fresh start when the HS result directory already exists. Only resume this checkout with the printed -Resume command. Original experiments and the pinned DataHub files remain separate.

## Pairing

PC01 reference E60A-Images-20261218-162642-870 was launched from c6c2ef17de9f62c67a3067e6ee71941a7c7a44b7. Regenerate both partition JSON files with the same builder as E6.0-A, including source IDs, client-derived normalisation, transformed array hashes, class counts, sensitivity flags and development membership. Before GPU replay or training, verify SHA-256 against the PC01 log.

| Dataset | PC01 manifest SHA-256 |
|---|---|
| CIFAR-10 | 211109293ee60a1b263a28b43fc849b49193a82c61d5ea5afde6d8161e585407 |
| Fashion-MNIST | e2df51fc930c489fd79121aa4cdaf4b37fff8205413f233a5bf7d90939a55c99 |

Seed 6001 fixes the 90/5/5 roles across both seeds. No KD, server validation or reserved test examples enter local training or BN calibration. Preserve the original calibration membership, 30-client matching strata and full-width ResNet-20. The manifest check verifies the common pool. Client ownership must differ from IID.

Use the existing image severity policy in image_matrix.py and severity.allocate_alpha. For each training seed draw class-wise Dirichlet proportions with concentration 0.1, fit margins for 100 sweeps and complete the integer allocation with the original residual fill. Check exact class totals and equal sample counts, IPF margin error at most one and mean client total variation above 0.1. Record realised distributions, source-relative owners, matching strata, client diagnostics and allocation hashes for subsequent paired comparisons. Preserve this ownership for the matching HSM condition.

## Training and evidence

Repeat the two PC01 CIFAR-10 E5.8 prefix checks through round 3. This checks host reproducibility on the earlier reference only. Train four fresh HS FedAvg trajectories on the aligned E6 client pools, with seeds 42 and 211, 30 clients, 192 rounds, 2 local epochs, batch 64 and unchanged cosine schedule, SGD, augmentation and evaluator BN policy. There are 1,350 samples per CIFAR-10 client and 1,620 per Fashion-MNIST client. Each client receives the same model, so delivered and global metrics coincide. The primary endpoint is mean development macro-F1 over rounds 161 to 192.

Retain partition_verification.json, pc01_replay.json, ownership.json, severity.csv, allocation.json per case, baseline.csv, primary and sensitivity metrics, per-class and GPU summaries, and 772 round records. Recheck the partition and handoff before creating the internal SHA-256 manifest and verified ZIP with its own checksum. Archive processing never replaces prior experiment ZIPs.
