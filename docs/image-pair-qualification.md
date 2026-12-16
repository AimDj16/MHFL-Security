# E5.1 Image benchmark qualification

Status is proposed. No label pair or trigger has been selected by this protocol.

## Fashion-MNIST evidence available

The historical [launcher](https://github.com/AimDj16/MHFL-Security/blob/47880e37b72b09e432d0bb055d90c0e04b6a6b9e/fashion_gpu.py) and [runner](https://github.com/AimDj16/MHFL-Security/blob/47880e37b72b09e432d0bb055d90c0e04b6a6b9e/experiments/benign/fashion.py) document the following pilot. Confirm the actual revision against the run manifest before citing it as the executed version.

1. Split the 60,000 training observations by class using NumPy generator seed 211. Shuffle each class, reserve the first 600 per class for development and pool the remainder for training. Shuffle training indices and then development indices. This yields 54,000 training and 6,000 development observations.
2. Represent each image by 784 float32 values scaled by 255. Use observation-level allocation with seeds 42 and 211, each under IID and skew.
3. Run 32 communication rounds. The console reported 768 development measurements in fashion-20261215-184757/fashion.zip. The development.csv schema records setting, control, round, evaluated width and macro-F1. These are repeated measurements, not independent replicates.
4. The relevant reference is IID FedAvg. Aggregate F1 does not identify individual source-to-target errors. Check the underlying artefacts for predictions, confusion counts or restorable checkpoints. If unavailable, run the clean reference again. Preserve the pilot unchanged.

## Common procedure for Fashion-MNIST and CIFAR-10

1. Pin the qualified DataHub release, class map, preprocessing, split membership hashes, model configuration, code revision, pilot seeds and evaluation window separately for each dataset. Record any differences from the historical pilot. Use development data only. Never reuse Fashion-MNIST image dimensions or split counts for CIFAR-10.
2. For each clean HOMO FedAvg seed and round, save a 10 by 10 integer confusion matrix, rows true and columns predicted, plus class support and split hash. Verify total and row counts and reproduce accuracy and macro-F1 from counts. An absent class yields undefined conditional rates.
3. For each of 90 ordered off-diagonal pairs, report the clean source-to-target rate, source and target recall, and source support. Average rates within the fixed window per seed, then equally across seeds. Report both seeds separately. Repeated rounds are not additional independent observations.
4. Before inspecting perturbed outcomes, register one primary pair per dataset. Existing proposals are ankle boot to sneaker and dog to cat. Record whether the rationale is literature precedent or a design choice. Report natural confusion and class support, including client and tier coverage under the frozen splits. Retain zero-support clients in reporting. Use a separate predeclared sensitivity comparison to assess pair dependence.
5. Keep the same pair within each dataset across methods, seeds and conditions. Evaluate the difference in directional error between matched development trajectories. Report absolute rates, class recall and non-source utility alongside the difference. With two pilot seeds, treat results as descriptive.
6. A clean confusion matrix provides no trigger evidence. For separate robustness evaluation, register an independently specified benchmark version, immutable artefact hash, target definition, eligible evaluation population, paired clean and placebo controls and validation results. Keep this separate from the label-pair analysis. Do not rank or select variants on evaluation outcomes.
7. Freeze the specification and retain all exclusions and null results. Keep the reserved test split sealed until final evaluation.

## Evidence to retain

- run manifest and split hashes
- confusion counts by seed and round, 90-row paired class summary per dataset
- selection record including rationale, date, scope and deviations
- independent benchmark provenance and matched evaluation report, where available

## Class maps

- [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist#labels)
- [CIFAR-10](https://keras.io/api/datasets/cifar10/)
