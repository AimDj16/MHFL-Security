# PC01 clean image qualification

Run from a dedicated checkout of development/image-benign-pc01 on STU-CZC6237384.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\experiments\benign\run_image_pc01.ps1
```

The child process uses the CUDA Python interpreter in D:\Research\DataHub\.venv and installs FedAggHub 6e49f2cc529520fed37ecca4af634550af3148ca into a separate target. It requires Git, network access for installation and nvidia-smi. No HDD, IDS archives or changes to the DataHub environment are required.

## Data and evidence

DataHub development/pac-fl-datasets at b21a0917906e8bc97ca92642addfe00afa2fab49 must be checked out in D:\Research\DataHub. The runner checks the IDQP-05AB handoff.json digest 663c8c426e1f234879da1bbcda87d9a0aa591cf317fed9bcfd5d9e69e3637b90 and both adapter digests. The pinned adapter verifies the seven registered files per dataset, source membership, labels and normalised NCHW float32 bytes before training. Only train and development are requested. Fashion-MNIST uses 54,000/6,000 and CIFAR-10 uses 45,000/5,000. No new split or normalisation fit takes place. The primary evaluation retains all development rows. Sensitivity metrics use the same predictions with the flagged rows excluded.

## Paired design

Each dataset uses seeds 42 and 211. All 30 clients train every round with equal sample counts. The IID allocation is shared by HOMO and HM. HS and HSM share the balanced observation-level Dirichlet allocation at alpha 0.5 from the IDS clean matrix. Record realised TV, JS divergence, entropy, dominant fraction, missing classes and tier histograms. Do not assume equal severity across datasets.

| Condition | Allocation | Local widths | Method |
| --- | --- | --- | --- |
| HOMO | IID | 64 | FedAvg |
| HS | skew | 64 | FedAvg |
| HM | IID | 16, 32, 48 | FedRolex paper |
| HSM | skew | 16, 32, 48 | FedRolex paper |

The master width is 64 throughout. The three tiers have ten clients each, paired across HM and HSM. Tier labels in the allocation file are hypothetical strata for homogeneous runs. The model contrast includes both width and aggregation changes. No client trains the full master under HM or HSM. Three rounds cannot establish coverage or convergence. In particular, the hidden layer has 512 outputs and the rolling index advances by one per round. Even 192 rounds need a coordinate coverage audit before scientific comparison.

C7 comes from DataHub run_images_idqp04c. The 1x1 classifier is represented as a matrix and the flattened hidden input is mapped in whole 4x4 channel blocks. Convolution and BN affine parameters share the same output indices. The local optimiser resets each round. Use one epoch, batch 256, reflection crop and horizontal flip, SGD momentum 0.9, weight decay 0.0005 and the first three steps of a 192-round cosine schedule starting at 0.05. These are pilot choices. C7 is a central reference, not a federated training result.

## Batch normalisation

Clients compute independent mini-batch statistics. Running means, variances and counters are reset locally and excluded from uploads. The simulator recalibrates the master before every evaluation using four fixed batches of 256 training examples drawn without replacement per seed. This uses pooled training inputs and assumes simulator access. It is unsuitable as evidence of a server with no access to training data. Only affine parameters are distributed. The calibration positions are saved to reconstruct evaluation from checkpoints.

## Execution and acceptance

GPU training uses deterministic PyTorch operations with TF32 disabled. NumPy aggregation runs on the CPU. Each trajectory benchmarks serial execution against groups of two and five on the first local epoch. The comparison uses parameter atol 1e-5, rtol 1e-4 and loss atol and rtol 1e-4. Failed clients replay serially. The fastest passing measured policy is reused. A single timing and first-round agreement do not establish a speedup or numerical equivalence throughout training. GPU power samples include other workloads. Inspect coverage and raw errors before quoting energy.

Require 16 trajectories, 64 checkpoints including initial states, 128 summary rows and 1,280 class rows. Review allocation hashes, execution choices, replay counts, GPU sessions and development confusion matrices before approving longer runs. Checkpoints include trainable state, development predictions and client diagnostics. Images are excluded. The ZIP contains a verified per-file SHA256 manifest. Preserve the local ZIP, checksum and console log under the user MHFL-results folder. The launcher verifies copies in the local OneDriveCommercial MHFL-Security experiments directory when available. Confirm remote synchronisation separately.

For interrupted runs append -Resume followed by the original PC01-Images-yyyyMMdd-HHmmss-fff directory name to the launch command. Completed ZIPs skip training. Partial runs require unchanged context and contiguous checkpoints. Preserve failed outputs and start a fresh run if integrity checks fail.
