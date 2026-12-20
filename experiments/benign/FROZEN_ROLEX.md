# FedRolex frozen-parent and Batch Normalisation audit

Run run_frozen_rolex.ps1 -Revision FULL_SHA in Windows PowerShell from a clean checkout. PC02 uses the original HSM archive. PC04 uses HM. The launcher waits for the shared image lock and stops on an unrelated active compute job. Never terminate another experiment to run this audit. Repeat with the same revision after interruption. The worker verifies the source ZIP, its sidecar, internal manifest, runtime, allocations and partition fingerprints. Original source revision 435596148b115f3740ce124b27e3ec6df4dbf869. The audit uses the original FedAggHub dev8 in an isolated import path.

## Design

Each workstation has four trained round-192 parents, one for each pairing of CIFAR-10 or Fashion-MNIST with seed 42 or 211. Keep each parent fixed and use the original Option A extraction function for phases 0 through 63 at widths 4, 8 and 16. Use phase 0 first because training step 191 used phase 63 and the saved evaluation uses 192 modulo 64. Require exact reproduction of saved development predictions, FP32 logits and BN buffers for all three widths under the original calibration. Stop on any discrepancy. Compare phase 63 with 0 on the same parent. This is a counterfactual extraction, not an estimate of the gain from one more round.

Reset BN statistics for each view and arm. Use cumulative batch statistics, batches of 256 and no augmentation, gradients, parameter updates or server selection. Preserve the original client-only permutation with seed tuple (study seed, 817). Use the first 1,024 positions for the reference, the next 1,024 for a disjoint replicate, and the first 4,096 for an expanded calibration. Reuse these exact indices across phases and widths. Neither the KD nor validation pool is used for BN. The reserved test split is excluded. The original development labels are used only for scoring.

## Diagnostics

RolexBN-v1-PC02.zip and RolexBN-v1-PC04.zip contain summary.csv (72 rows each), phase.csv (4,608 rows each), calibration positions and phase-level predictions with internal checksums. Phase files contain predictions only plus the parent signature and phase number. Compare the primary scope with the exclusion of flagged examples. Report the two seeds individually. Summarise across seeds only after computing paired diagnostics.

* The standard deviation across phases is in macro-F1 percentage points. Large is the full-width control. Check it first for permutation or numerical drift.
* Within each phase compare each alternate calibration against the original. Report signed change, mean and maximum absolute change and prediction disagreement. Count phases with at least one unpredicted class.
* A low mean over all phases indicates a deficit that persists after averaging the rotation. High phase variability with small paired BN changes suggests extraction sensitivity. Improvements under expanded calibration suggest sensitivity to the calibration procedure. A single disjoint replicate cannot establish a sampling distribution.
* This is a post-training diagnostic. Phase and calibration can interact. Results cannot identify all effects of training dynamics or establish convergence. Phases are dependent and do not constitute independent experimental seeds. Preserve the original endpoints regardless of these diagnostics.

CPU reproduction test: set AUDIT_PHASES=64 and run python -m unittest test_frozen_rolex test_night192 test_night_gpu. This uses synthetic inputs and includes a deliberately altered reference. The real phase-zero gate runs separately on each workstation.
