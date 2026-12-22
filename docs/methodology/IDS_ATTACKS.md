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

## Targeted-flip direction pilot (written 2026-12-21, before any pilot run)

The registered targeted direction sends UDPFlood to SYNFlood (5G-NIDD) and ddos to dos (ToN-IoT). In smoke tests on seed 17 the argmax conversion stayed at zero at 30 percent of clients. The study owner agreed to test, on pilot seeds only, whether sending the source class to Benign/normal converts where the same-family direction does not.

The rule is in `configs/studies/ids/IDS-TARGET-DIRECTION-PILOT-v1.json`: seeds 17 and 29, HOMO and HS, FedAvg, 30 percent, both directions, both datasets (16 runs). A direction converts when the mean source-to-target rate over rounds 65-96 is at least 1.0 percentage point in all four seed-by-condition runs. The outcome decides whether Benign is registered as an additional direction. Threshold, window, seeds and levels may not change after any result is read. Cell name: `label_toward_benign-30`, refused on confirmatory seeds and at 10 or 20 percent.

Evaluate with `tools/ids/pilot_direction.py` on the folder of archives. The Benign and normal class ids (0 in both datasets) are checked against each dataset vocabulary at run time, so a wrong name stops the run.

## Tier methods (ClusterFedAvg, FedDF, DCFL-S4)

`experiments/benign/ids_tier_attacked.py` mirrors the clean `tier_matrix.one` loop. Three things differ, and each is a no-op without an attack: the working label array is swapped before a round's local training, attacked clients' submissions are replaced before aggregation, and a client record carries `sent_l2` when its update was changed. Setup, qualification, server inputs and checkpoint format are the clean pipeline's own code.

Status: unverified against the archive. The loop is unit-tested with fakes only (labels swapped inside the window and restored after it, submissions replaced for members only, clean path unchanged). A same-PC clean control for each tier method must reproduce the archive checkpoints before any attacked tier run is trusted. Per-round conversion for tier methods is the mean over the three tier models.

## Toward-Benign direction registered (2026-12-22)

The rule in `IDS-TARGET-DIRECTION-PILOT-v1.json` was applied to the 16 pilot archives. Toward-Benign met the rule on both datasets (every run at least 1.0 pp, rounds 65-96); the registered directions did not and stay as the reported null. It is now an additional primary direction at 10, 20 and 30 percent. Confirmatory execution is still unauthorised. Caveats recorded in `IDS-ATTACKS-v1.json`: strong seed dependence on 5G-NIDD (about 6 to 91 pp), a narrow pass on ToN-IoT, and no clean baseline inside the rule.

## Confirmatory grid (IDS-GRID-v1, 2026-12-22)

Design: `configs/studies/ids/IDS-GRID-v1.json`. Runner: `experiments/benign/run_ids_grid.ps1` and `ids_grid.py`. 1,920 runs: two datasets, five seeds, sixteen configurations and twelve cells (changed on 22 December from 2,240 before any attacked run; the reasons and the pilot numbers are in the JSON). The homogeneous references exist at Small, Medium and Large because Stage 6D.2 compares each delivered capacity with FedAvg at the same capacity. Small and Medium follow E6.0-K: the matched full initialisation is sliced once and that model is then trained by all clients.

HeteroFL and FedRolex checkpoints hold only the parent. After training, the Small, Medium and Large submodels of the next dispatch are extracted from every checkpoint and scored on the development set, which is the convention of `evidence.replay`. `delivered.jsonl.gz` holds every delivered model of every round. In `rounds.csv`, `macro_f1` is the equal-weight mean over delivered capacities; earlier pilot files of HeteroFL and FedRolex held the parent there.

FedAggHub is pinned to dev9 (`2a8bec7`) for the grid. It adds only the DC-FL modules to dev8 (`6e49f2c`), and the tier methods cannot be imported without them.

Attacked cells stay locked until `confirmatory_execution_authorised` is true, and Gaussian cells also until the multiplier is registered.
