> RC-03B.1 preserves the historical protocol below. The production launcher is disabled here. See tools/rc03b1/README.md.

# Image classification | Clean FedDF and DC-FL S4

The two jobs extend the Images192 matrix. They use the integrated IDS tier_server.aggregate and FedAggHub 2a8bec72d33fe835b2f3c56e4e175a8232dd6927 (dev9) in a process-local installation. The original image references used dev8. Both PC01 CIFAR-10 replay seeds must still match over rounds 0–3. This checks the shared local path. It does not qualify the KD algorithms by itself.

| PC | Method | Conditions | Data | Seeds |
|---|---|---|---|---|
| PC03 | FedDF | HM, HSM | CIFAR-10, Fashion-MNIST | 42, 211 |
| PC04 | DCFL-S4 | HM, HSM | CIFAR-10, Fashion-MNIST | 42, 211 |

Run run_kd192.ps1 with -Revision set to the full checkout SHA from a clean checkout. Repeat the same revision to resume. The launcher shares the earlier study lock, checks GPU processes and the original overnight archive against the collection digest, and creates ImagesKD192-v1-PC03 or ImagesKD192-v1-PC04 under MHFL-results. Each job has eight trajectories, 1,544 round records including initialisation, 24 capacity histories and 312 FP32 logit snapshots. Preserve the working folders, transcripts, verified ZIPs, SHA256 sidecars and separate D-drive backups. A scheduled Windows restart may still interrupt training.

## Common protocol

Each round uses all 30 clients, ten per capacity. ResNet-20 Option A widths are 4, 8 and 16. Local training retains two epochs, batch 64 and the 192-round cosine schedule. The 90/5/5 development-training allocation uses seed 6001. Check both PC01 partition digests and the four non-IID allocation digests. Fit normalisation on client rows alone. HSM uses alpha 0.1. The held-out development set measures delivered utility. The reserved test split remains closed.

The image-specific adaptation recalibrates Batch Normalisation from 1,024 unlabelled KD inputs in four batches, sampled without replacement with the seed tuple (seed,6001,817). FedDF teachers and DC-FL tier averages and candidates use this calibration before server scoring. Only named parameters pass between rounds. The existing client-pool calibration remains in place for reporting all delivered models. Server and development measurements therefore use distinct calibration pools.

FedDF uses a sample-weighted initialisation per capacity and the mean logits of all 30 teachers, temperature 1, a single shuffled pass over KD inputs in batches of 256, Adam at 0.001 with cosine decay and gradient clipping. No validation labels enter FedDF. DC-FL S4 uses three weighted tier averages. Server-validation accuracy selects one teacher with ties resolved in tier order. Each other tier receives three KD passes at temperature 3 and retains the candidate if validation accuracy holds or improves. Keep server.json for each case. Its decision details support auditing teacher selection and retained candidates independently of development performance.

Use the primary delivered macro-F1 over rounds 161–192 for each seed and capacity. Report the last 64 rounds as sensitivity analysis. The two methods run on different hosts. Exact prefix replay reduces uncertainty but cannot rule out every machine effect. CPU tests use synthetic images and include interrupted versus uninterrupted round 2. The launcher repeats round 1 on each actual trajectory. A failed check stops the job.

## FedRolex investigation

Run python rolex_phase.py FOLDER on the compact PC02 and PC04–08 packages, and python -m unittest test_rolex_cycle test_night192 for structural checks. The diagnostic compares rounds 65–128 and 129–192 after separately removing a linear trend per cycle. Correlations are descriptive. Adjacent phases overlap, and rounds are not independent replicates.

| Small HSM | FedRolex last 32 (%) | FedRolex last 64 (%) | HeteroFL last 64 (%) | ClusterFedAvg last 64 (%) | FedRolex rounds with at least one unpredicted class, last 64 pooled across seeds |
|---|---:|---:|---:|---:|---:|
| CIFAR-10 | 16.30 | 16.05 | 42.64 | 43.98 | 111/128 |
| Fashion-MNIST | 40.52 | 39.82 | 66.59 | 70.87 | 112/128 |

For Small HM, phase correlations for seeds 42 and 211 are 0.777 and 0.818 on CIFAR-10 and 0.765 and 0.769 on Fashion-MNIST. For Small HSM they fall to 0.531 and 0.658, and 0.524 and 0.438 respectively. The gap persists over the full cycle. Full-width logits agree within tolerance on a fixed synthetic parent across all 64 phases. This does not establish narrow-model correctness on learned weights. The recorded round r evaluates the next dispatch phase r modulo 64 after training phase (r−1) modulo 64.

Next diagnostic using the original PC02 and PC04 checkpoints: hold the round-192 parent fixed, reproduce phase 0 first, then evaluate all 64 phases on development data, holding calibration indices fixed. Compare phases 63 and 0 and repeat with a second calibration sample to distinguish phase sensitivity from calibration sensitivity. Do not substitute this diagnostic for the primary endpoint.

## Evaluation readiness

Retain the IDS policy as a separate reference. Pair clean runs by dataset, condition, capacity, seed, allocation, training schedule and evaluation convention. Report per-class support, zero predictions and clean errors before interpreting any changes. For the image budget, windows 65–96 and 161–192 differ by 96 rounds, hence 32 phases modulo 64. They are not phase-aligned. Full-cycle windows 33–96 and 129–192 cover each phase once and can supplement the primary endpoint. Document any timing decision separately. Keep 192 rounds fixed without claiming convergence. No attack procedures or reserved-test evaluation are included.
