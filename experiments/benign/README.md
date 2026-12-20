# Benign feasibility pilot · proposed five-day limit, no paid compute

Question: under matched data allocations, does width predict which benign clients a simple update detector would flag? This first screen cannot establish causality, defence effectiveness or novelty. No attacks or filtering. Never read the reserved test set.

## Workstation replay

Use Python 3.12 with NumPy and CPU PyTorch. Install the pinned dependencies as described in the repository README. Run from this directory. Use the parent of the processed directory as DATA_ROOT. Keep output outside the repositories. Each invocation requires a new output directory.

```powershell
python test_pilot.py
python pilot.py smoke --synthetic --train
python analyse.py smoke
python pilot.py qualification --root "$env:DATA_ROOT"
```

Inspect qualification/allocation.json before proceeding. Check class counts, rare class concentration by stratum, and that Group 0/1/2 does not systematically predict class composition across seeds. Stop for unexpected concentration. The checksum-pinned DataHub N5 loader verifies train and development artefacts, including disjoint source and transformed group IDs. Uses all 909 input features and ten classes.

Only after qualification, on university hardware within the time limit:

```powershell
python pilot.py benign --root "$env:DATA_ROOT" --train --qualified qualification/allocation.json
python analyse.py benign
```

Synthetic mode checks wiring for two rounds using random data. Discard its scores.

## Protocol fixed before inspecting real outcomes

* Seeds 42 and 211 × near-IID and constrained non-IID × FedAvg and FedRolex = eight trajectories. All 30 clients participate. Same training rows, initial parent and minibatch order within pairs. Hashes verify assignments and initial weights. FedAvg uses three random placebo groups of ten. FedRolex uses those groups for widths 8, 16 and 32 with paper-mode rotation.
* The default --allocation-policy observation assigns each training row once. Stratified IID shuffles rows within class and cycles through a seeded client order. Require all classes, maximum client TV at most 0.005 and each class count differing by at most one between clients. This controls labels only. Identical transformed features may span clients. Review shared_feature_groups and rows_in_shared_groups.
* For sensitivity analysis use --allocation-policy group for qualification and training in separate fresh directories. This preserves the original greedy assignment including first-index ties. Treat this as a group-constrained baseline. Regenerate old reports because the schema changed.
* Both policies fit non-IID Dirichlet targets (alpha 0.5) to class totals and balanced sizes. Require client sizes within one row, baseline mean TV at most 0.05 and skew mean TV at least 0.10 higher. Inspect client_tv and stratum_counts even when these checks pass.
* One hidden ReLU layer, cross-entropy, SGD 0.05, one epoch, batch 128. Run 32 rounds for one rotation. Report full-parent development macro-F1. Stop interpretation if the last four rounds' mean fails to exceed initial macro-F1 in any run or updates are nonfinite.
* Offline only, rank update L2 norm and its dimension-adjusted counterpart (RMS). Flag the top 10% with fractional ties. This forces three expected flags per round. Only their distribution across strata is informative. This is a diagnostic, not EAD-FL. Save per-client summaries only. Directional and functional replay will need additional instrumentation.
* Primary screen: compare the large-minus-small flag-rate gap over rounds 17–32 against the corresponding FedAvg placebo gap. Examine the middle group too. Advance to matched local checks if the difference has a consistent direction and absolute size of at least 0.10 in both seeds within a distribution. Repeat for RMS. Thresholds are proposed practical screens, not significance tests. Report each seed separately.
* If only raw norm triggers the screen, investigate dimensionality first. If neither triggers, pause expansion. If RMS persists, use matched local checks with the same clients, examples and parent checkpoint across widths before attributing differences to architecture. FedAvg versus FedRolex changes aggregation too. Two seeds are exploratory. No subsequent experiments are automatically scheduled.

## E1.2 benign diagnostic replay

From the repository root, run `python experiments/benign/run_e12.py --root E:\DataHub`.
Defaults read outputs/benign-observation and create outputs/benign-e12 plus its ZIP.
Use --output with a fresh path for retries. The runner checks the allocation,
all eight parsed trajectories and baseline file hashes before archiving.
Run `python experiments/benign/test_e12.py` for a synthetic paired replay.

Each diagnostics JSONL records the selected hidden indices and development
macro-F1 of each extracted model before local training. Client losses are
mean cross-entropy on the same full local training partition for the parent,
extracted model and trained model. No test data or extra optimiser steps are used.
The CSV reports medians by round and actual width. Extraction loss gap is
pre-training submodel loss minus parent loss. Local loss drop is pre minus
post. Relative norm divides by the starting submodel norm. Hidden and head
norms combine weight and bias in quadrature. Compare the initial round and
rounds 17–32 separately for each seed and distribution. Full-width extraction
is a negative control for the loss gap. Width and rolling schedule remain
coupled, so associations cannot identify the causal effect of rotation.

## E1.3 paired benign controls

Run from repository root with the original environment and both completed log directories present.

```powershell
python experiments/benign/run_e13.py --root E:\DataHub
```

Inputs default to outputs/benign-observation and outputs/benign-e12. The runner
checks their allocations, trajectories and diagnostic mappings. It requires a
fresh outputs/benign-e13 directory and ZIP path. Use --output to choose another
fresh path. The synthetic integration test is experiments/benign/test_e13.py.

* C0 replays the assigned FedRolex clients and checks recorded norms, client diagnostics and post-round parent development F1 against E1.2. Only assigned updates enter aggregation.
* C1 fixes the prefix indices via the FedAggHub HeteroFL mapper. This keeps a shared parent and mapped aggregation. Rotation and the resulting parameter coverage change together.
* C2 initialises three independent models from the same first-round prefixes. Each receives sample-weighted FedAvg from its ten assigned clients every round. The extraction gap is undefined. Each independent model has fewer contributing clients and different data coverage than the shared parent.
* C3 evaluates every C0 client at widths 8, 16 and 32 with identical example order, starting from the same rolling parent. Two extra fits per client are discarded. The paired CSV subtracts width 32 from each narrower width. This is a local comparison conditional on the C0 trajectory.

Use widths.csv for the median raw norm, local losses, pre-training development
F1 and top-three flag rates within each assigned width. Compare the mean
small-minus-large norm gap over rounds 17–32 separately per seed and distribution.
Use C0 versus C1 for rotation, C1 versus C2 for shared training and C3-matched.csv
for within-client differences. Retain rounds 1–8 for the early comparison.
Inspect losses alongside norms. Treat seeds as replication units. Neither clients
nor rounds provide independent replications of the full training procedure.
No test data are loaded. All 30 clients participate in every round.
