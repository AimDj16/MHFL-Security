# IDS attacked runs

Registration: `configs/studies/ids/IDS-ATTACKS-v1.json` (design frozen by the study owner on 2026-12-21; confirmatory execution and the Gaussian multiplier are still open).
Worker: `experiments/benign/ids_attacked.py`. Launcher: `experiments/benign/run_ids_attacked.ps1`. Tests: `test_ids_attacked.py`.

## What it does

One trajectory per call, 256 rounds, 30 clients, using the frozen clean IDS training code unchanged.

* Label attacks (random and targeted flip, fraction 1.0) swap the label array the clients train on during rounds 1 to 96 only, then restore it for the 160 recovery rounds.
* Gaussian noise (fixed absolute sigma) and sign flipping replace an attacked client's submitted weights just before aggregation, during rounds 1 to 96 only.
* The attacked clients come from the one selector used for images (`image_v1`), over the three width tiers, so the same clients are attacked in every condition of a dataset and seed.
* `--cell clean` is exactly the clean call (no wrapper), so the control uses the same code path as an attacked run.

Cells: `clean`, `label_random-P`, `label_targeted-P`, `sign_flip-P`, `gaussian-P-mM` with P in 10, 20, 30 and M in 0.25, 0.5, 1.0 (pilot seeds only until a multiplier is registered).

Built methods: FedAvg (HOMO, HS), HeteroFL and FedRolex (HM, HSM). ClusterFedAvg, FedDF and DCFL-S4 run through a separate training loop and are refused until that loop is wrapped.

## Targeted flip

One direction per dataset, registered before any attacked result: 5G-NIDD UDPFlood to SYNFlood; ToN-IoT ddos to dos. The worker refuses a run whose class names do not match the registered ids. Fraction 1.0 relabels every source-class row held by an attacked client, which is the strongest flip available at a given client share (smaller fractions relabel a subset of those rows). The number of source rows an attacked client actually holds depends on the partition, so `attack.json` records the realised count per client. `rounds.csv` reports source recall and the source-to-target rate every round.

## Environment and the paired control

The clean archive was produced on PC02's software (Python 3.14.6, NumPy 2.3.5, torch 2.14.1+cu130). The other workstations differ, so the worker does not demand those versions, and records its own. Floating-point results on a GPU can depend on the library versions and kernels, so agreement with the PC02 archive is measured, not assumed:

1. Setup must match the archive exactly on allocation, initialisation, class list, settings and manifest. That is a hash comparison and does not depend on the training library.
2. A clean control run is compared with the archive at rounds 0, 1, 2, 3, 10, 32, 96, 128, 192 and 256 (weights and macro-F1, printed as `ARCHIVE COMPARISON` and stored in `archive-comparison.json`).
3. Attacked runs are interpreted against the clean control from the same PC and environment, not against the archive.

If a control reproduces the archive bit for bit, the archive can be used as the control for that environment. If it drifts, the within-environment control is the comparison, and the size of the drift is reported.

## Open items

* Clean controls for the confirmatory seeds on each machine used, and for pilot seeds 17 and 29.
* Registering the Gaussian multiplier (pilot) and the reference rule and window.
* Wrapping the tier-method loop (ClusterFedAvg, FedDF, DCFL-S4).
* Setting `confirmatory_execution_authorised` to true, which is the study owner's decision.
