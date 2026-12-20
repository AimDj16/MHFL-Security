# Images192 v1 | Clean overnight matrix

This branch extends the image worker at 7b217514de48131042b2eeb63c48b374ac83f137. Keep the IDS, E5, E6.0-A and E6.0-B branches, archives and working directories unchanged. The existing Large controls are references, not additional jobs. This release schedules only the following first queue. No automatic switch to distillation, 256 rounds or reserved evaluation.

| ID | Host | Stage | Allocation | Mechanism | Runs |
|---|---|---|---|---|---:|
| PC01 | STU-CZC6237384 | E6.0-A2 | HOMO | FedAvg Small and Medium | 8 |
| PC02 | STU-CZC623738D | E6.0-D | HSM | FedRolex | 4 |
| PC03 | STU-CZC623738S | E6.0-B2 | HS | FedAvg Small and Medium | 8 |
| PC04 | STU-CZC623738T | E6.0-C | HM | FedRolex | 4 |
| PC05 | STU-CZC623737Z | E6.0-E | HM | HeteroFL | 4 |
| PC06 | STU-CZC6237388 | E6.0-F | HSM | HeteroFL | 4 |
| PC07 | STU-CZC623738R | E6.0-G | HM | ClusterFedAvg | 4 |
| PC08 | STU-CZC623738L | E6.0-H | HSM | ClusterFedAvg | 4 |

40 trajectories, 7,720 checkpoints, 88 delivered histories, 1,144 FP32 arrays. Each mixed trajectory contains all three capacities. PC01 and PC03 each train two separate homogeneous references per dataset and seed. Neither HS nor HSM changes the 90/5/5 split. Use the original development set for evaluation. Every client participates, 30 total. Per-client counts are 1,350 CIFAR-10 and 1,620 Fashion-MNIST. The split seed is 6001. Seeds 42 and 211 pair partitions, membership and client random streams. Dirichlet alpha is 0.1 for HS and HSM. Ten clients per mixed capacity follow E6.0 matching strata 0/1/2 in ascending width. The server KD and validation allocations are excluded.

## Launch and recovery

Use a fresh clone pinned to the approved release SHA. From the root in Windows PowerShell, after checking that SHA, run

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\experiments\benign\run_night192.ps1 -Revision (git rev-parse HEAD)

Run status_night192.ps1 from a separate console for checkpoint counts and the latest log. A working directory by itself does not indicate success. Wait for both PC01 partition matches, the CIFAR-10 seed replays and a real round 1 replay before leaving. The first round includes an extra repeat. A PC03 label during the PC02 transfer is the original helper's historical output. Check the actual host in run.json. PC02 requires the UWE OneDrive transfer ZIP in MHFL-Transfer and uses dedicated image data and a separate virtual environment. Other machines reuse their qualified Python and image inputs. Git and pip access may prompt for sign-in. Finish IDS on PC02 first.

Repeat the identical pinned launch after an interruption. The launcher holds a workstation-local queue lock. It checks for active work and requests Windows system wakefulness where available. It cannot prevent administrative restarts, forced logoff or power loss. Keep the terminal and session open. Automatic checkpoint continuation requires relaunch after a reboot. No machine takes over another host's assignment. Mismatched checkpoints stop the job. Preserve the output and transcript for investigation. Never delete earlier runs to clear a failed check.

Results live in the user's MHFL-results directory under Images192-v1-PCxx. Each run writes a separate transcript outside the result tree. A completed archive is checked on relaunch. New archives are read back by member SHA-256 and get an exclusive checksum sidecar. After final verification a separate hash-checked local copy goes under the D drive ResearchData/MHFL-Image-Backups directory. This copy is on the same workstation. Retain the primary and a separately approved off-machine backup before any cleanup. A backup failure leaves the primary intact. GitHub stores implementation and documentation only.

## ResNet-20 Option A adaptation

The three widths 4/8/16 define stages w, 2w, 4w. Model sizes are 17,326, 68,050 and 269,722 trainable scalars respectively. Batch size 64, two local epochs, SGD momentum 0.9, weight decay 0.0005, cosine peak 0.05 over 192 rounds, one CUDA stream per sequential client group. Retain the E6.0 client IDs when selecting local batches. ClusterFedAvg trains three independent width-specific models with sample weighting within each group. No cross-group exchange. The grouped runs initialise each capacity from its own seeded model.

FedRolex and HeteroFL have one seeded Large parent. These are residual-aware adaptations of FedAggHub, not unmodified sequential maps. Within a stage every identity residual preserves the input channel order. At downsampling a local input index must continue to identify the same parent channel on the copied half of the branch output. The other half selects from the parent's zero-padded half. Select the stem and internal convolution channels from fixed prefixes for HeteroFL or offset t modulo their global width for FedRolex. At each transition append a block from the second half, using the same within-half selection rule. This makes the fixed maps prefixes within each shortcut partition. It avoids moving a copied channel to a zero-padded position. Output labels retain all ten rows. FedAggHub combines overlapping coordinates by contributor mean with all labels and equal client sizes. The 64-round map period comes from the widest internal convolution. Three periods do not imply complete joint input/output coverage. exposure.json reports per-field pair counts and extrema. Spatial kernel indices remain intact.

State r has had r updates. Train round r with dispatch r-1. Evaluate the next delivered views at phase r, including phase zero at initialisation. For the rolling full width this view is a channel permutation of the parent. Parent weights are preserved in canonical order. Full-width equivalence is tested within floating-point tolerance. BN statistics reset on local restore and recalibrate on the same 1,024 client-pool images at evaluation. Save calibrated buffers separately for every delivered model. No client optimiser state survives round boundaries. Sampling and augmentation generators are indexed by seed, logical client, epoch and round. The configuration, model states, recorded client order and current round therefore determine the next update.

## Audit and interpretation

Require matching E6.0-A manifests on both datasets and the PC03 ownership hashes for both HS/HSM seeds. Compare PC01 E5.8 CIFAR-10 rounds 0 through 3 exactly on both seeds. This qualification does not assert 192-round cross-host identity or Fashion-MNIST replay. Check each new trajectory by restoring round zero and repeating the first update. Complete NPZ records contain a checksum over the payload, JSON metadata, parent or cluster model tensors, BN buffers, predictions and every 16 rounds unscaled pre-softmax FP32 outputs. The partition and development JSON files bind row order, labels and flags. Reconstruct delivered parameters with night_maps.dispatch and the saved allocation. Clients have recorded local loss, dimensions and update norms. Wall time includes replay at round one. GPU telemetry covers active training sessions. No inference is run on reserved tests.

For each capacity, scope and seed compute final 32-round accuracy, macro-F1, population SD in percentage points and change from rounds 129 to 160. Include the final 64 rounds and change from the preceding 64 to compare complete rotation windows. Inspect seed-specific and class-level behaviour. The 192-round budget is provisional. The prior HS audit found positive 32-round differences alongside negative late slopes on CIFAR-10 and a late decline on Fashion-MNIST seed 211. Retain these trajectories regardless of observed scores. Final budget and any sensitivity studies require a subsequent review.

## Tests

Run python -m unittest -v test_night192 test_image_e60b test_pc03 test_image_e60a test_resnet_pilot from experiments/benign with E58_HUB set to the pinned DataHub checkout. PC01_E58 optionally points to the original E5.8 ZIP for reference regeneration. The optional smoke_night192.py runs all four methods on synthetic CPU inputs and compares interrupted and continuous state, development predictions and buffers after two updates. Test data are temporary. The Windows launcher repeats the unit tests and applies the runtime and GPU gates on each host.
