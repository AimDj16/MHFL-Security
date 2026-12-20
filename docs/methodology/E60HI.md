# E6.0-H and E6.0-I | Frozen IDS training policy and clean reference

The IDS training budget is fixed at 256 communication rounds. The completed clean reference exists only after the PC02 runner reports archive verification. This is a development study. No reserved test data or poisoning is used.

## Policy

Use SGD with learning rate 0.05 and batch size 128. Use one local epoch for 5G-NIDD (hidden width 32) and five for ToN-IoT (hidden widths 128 and 64). Keep the original 90/5/5 training partition for clients, unlabelled distillation and labelled server validation. All 30 clients participate. The heterogeneous groups contain ten clients each at quarter, half and full width. Reuse original client allocations, seeds 42 and 211 and Dirichlet alpha 0.1 for HS and HSM. Defence is disabled.

FedAvg supplies HOMO and HS. HeteroFL, FedRolex, ClusterFedAvg, FedDF and DCFL-S4 supply HM and HSM. The six methods yield 12 configurations per dataset and seed. Use the archived initialisation, policy and tier decisions as applicable. Preserve the 192- and 384-round sensitivity evidence separately. The budget balances compute and rotation coverage and does not imply convergence.

The primary measure is development Macro-F1 averaged over checkpoints 225 through 256. Shared models are evaluated once. For heterogeneous models use the client-weighted mean over the delivered models, equivalent here to equal tier weighting. Parent metrics are diagnostic. Report the final 32-position 5G-NIDD or 128-position ToN-IoT FedRolex rotation separately. Position t uses the next dispatch map, including the virtual dispatch after round 256. The two seeds provide descriptive paired comparisons.

## Reproduction on PC02

Run experiments/benign/run_e60hi.ps1 in a child Windows PowerShell. The base environment and input paths are inherited from E6.0-G. Keep the E6.0-E and E6.0-G ZIPs and all eight pinned dependencies in MHFL-results. No input archive is rewritten. Use a clean checkout. The wrapper checks versions and installs only an isolated copy of FedAggHub dev9 alongside the existing dev8 environment.

The 14 E6.0-G trajectories contribute checkpoints 0 through 256. For the remaining 34, replay rounds 190 through 192 from checkpoint 189 in temporary storage. Compare stored arrays byte for byte and scientific records exactly, excluding elapsed time and peak memory. The shared runners restore stored RNG states. The tier runner has no archived RNG state. All 34 gates must pass before extension. No fallback retraining. Continue rounds 193 through 256, totalling 2,176 additional rounds excluding replay. If interrupted, use the same checkout and append -Resume E60HI-yyyyMMdd-HHmmss-fff with the actual printed run name. The gates repeat and contiguous extension checkpoints are reused.

## Evidence

E6.0-I replays all 48 trajectories, checks archived confusions and reconstructs them from predictions. Require identical E6.0-E prediction arrays through 192, plus E6.0-G arrays through 256 where available. Require matched allocation digests for HOMO/HM and HS/HSM and common initialisation per seed and dataset. An inconsistent result stops publication.

The output ZIP includes policy.json, run.json, verification.json, 34 gate receipts, 12,336 checkpoints, development labels and source IDs, per-round predictions, class and tier statistics, exposure records where applicable, and two CSVs. Original per-trajectory manifests retain the source horizon of 192 for checkpoint identity. The enclosing policy and run files specify the 256-round horizon. Retain original telemetry archives for cost analysis. Reused jobs do not incur new training costs. Do not treat extension logs as full training costs.

summary.csv contains one row per trajectory. means.csv contains 24 two-seed means. Macro-F1 is a fraction and gain_pp is a percentage-point difference. Local accuracy is a prior-shift estimate. The ZIP contains SHA256.json and an adjacent ZIP digest is verified by PowerShell. Archive creation is local to PC02. GitHub contains code and methodology only.
