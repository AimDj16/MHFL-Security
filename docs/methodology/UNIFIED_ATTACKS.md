# Unified attack interface · draft v0

**Status: implemented and tested; all four settings decided; sigma multiplier, sigma values and A2 events still to register; not registered; not wired into any worker.**
`experiments/benign/unified_attacks.py` adds one interface for the IDS
(`attacks.py`) and image (`image_attacks.py`) interventions. No existing file,
frozen record, result or archive was changed. The module never reads outcomes
and never chooses a dose, window or class direction.

## Why

The two implementations differ in ways that would confound a cross-domain
comparison. Each difference is now an explicit, hashed setting of `AttackSpec`.

| Item | IDS (`attacks.py`) | Image (`image_attacks.py`) | Spec field |
|---|---|---|---|
| Who is attacked | rank stream 202 per width | permutation stream 920 per stratum | `selector` |
| Attack window | all rounds | rounds 0 to 95 only | `window` |
| Gaussian scale | σ = RMS of the client's own update, every round | one registered σ | `sigma_mode`, `sigma`, `scale` |
| Gaussian noise stream | 302, tensors in dict insertion order | 923, tensors sorted by name | `noise_stream`, `key_order` |
| Label rows | stream 301, all rows of affected clients | SHA-256 priority, registered fraction | `row_stream`, `fraction` |
| Classes | 10 hard-coded | 10 hard-coded | `n_classes` |
| Sign flipping | implemented | absent | `kind="sign_flip"` |

## Spec fields

`kind` (`label_random`, `label_targeted`, `gaussian`, `sign_flip`), `percent`
(10, 20 or 30), `selector`, `window` (`null` or `[start, stop)`), plus the
kind-specific fields above. Fields that do not apply to a kind are rejected.
`registration_sha256()` hashes the canonical JSON; register it before any run.
`UnifiedAttack.manifest()` records it with the assignment hashes.

## Legacy profiles

`legacy_spec("legacy-ids" | "legacy-image", kind, percent, **fields)` reproduces
the existing implementations. `test_unified_attacks.py` checks client selection,
flipped labels, affected-row hashes, Gaussian and sign-flip submissions (bit for
bit), window behaviour, validation, determinism and non-mutation against the old
code, and that wrong settings are detected.

## Decisions

1. **Selector: decided.** One selector for IDS and images: the registered image
   one (`image_v1`). Selection depends only on seed, percent and the stratum
   layout, so every domain, mechanism and partition attacks the same clients for
   a given seed. This keeps the registered image A1 trajectories bit-identical.
   `study_spec()` applies it. IDS attacked runs under the old rank stream (202)
   are not comparable with new runs.
2. **Flip fraction: decided.** 1.0 (`study_spec` default).
3. **Window: decided.** Poisoned rounds 0 to 95, then clean (`STUDY_WINDOW`, the
   `study_spec` default). It matches the registered image schedule and the
   existing analysis (impact over rounds 65 to 96, residual over the last 32).
   IDS runs 256 rounds because ToN-IoT was still training at 192 and FedRolex
   needs a full rolling cycle. E6.0-O treats 128 rounds as one cycle, so 256 is
   two cycles and the window ends at phase 96 of the first. Report FedRolex
   results with that phase in mind, and recovery at matched rounds after
   cessation (for example +32, +64, +96), because IDS has 160 recovery rounds
   and images 96. A `[0, 128)` IDS run would be a secondary sensitivity check.
4. **Gaussian rule: decided.** One fixed absolute sigma per dataset
   (`study_spec` rejects the relative mode). Sigma is a registered multiplier of
   the median individual clean client-update RMS (`calibrate_sigma`), computed
   once and never retuned by capacity, mechanism or attacked outcomes. Report
   the realised sigma-to-update ratio per cell (`realised_ratio`). The primary
   multiplier (candidates 0.25, 0.5, 1.0) is still to be registered.

The settings are recorded in
[`ATTACKS-UNIFIED-v1.json`](../../configs/studies/attacks/ATTACKS-UNIFIED-v1.json),
marked `PROPOSED_NOT_EXECUTABLE` until the multiplier, sigma values and A2 events
are filled in.

## Calibrating sigma from the clean runs

`experiments/benign/client_rms_reference.py` is read-only and CPU-only. It reads
the per-client update RMS that the image workers record in every clean
`round-NNN.npz` record and writes a new report directory (`calibration.json`,
`histories.csv`, `SHA256SUMS.txt`); it never overwrites one. Verify the archive
checksums first, because only the `record` entry of each checkpoint is read.

```powershell
python experiments/benign/client_rms_reference.py outputs/sigma-cifar10 `
  --dataset cifar10 --window 1 96 --expect-histories 12 `
  --history cifar10-small-homo-42=<folder> `  # one --history per clean run
  --multipliers 0.25 0.5 1.0
```

It reports two candidate references and the sigma for each multiplier, and chooses
neither:

- `e60r_median_of_round_means`: the frozen IDS E6.0-R rule (per history, the
  temporal median of the round mean RMS; then the median across histories).
- `pooled_individual_median`: the median of all individual client RMS values,
  as `qualify-image-parameters.md` describes.

They give different numbers when a few clients have much larger updates. Use one
rule for both domains and register it. E6.0-R already holds the IDS statistic
(`e60r.py`, `run_e60r.ps1`, Stage 7C.2b, run on PC02 with the pinned archives),
so the IDS values do not need this script. The window is a required argument.
The image worker logs a FedRolex phase of `r % 64`, which suggests a 64-round
image cycle (the IDS cycle is 128); this is unconfirmed, and it means the 96-round
window ends at a different phase in each domain.

## Not done yet

Workers (`night192.py` and the IDS runners) still call the old modules. Switching
them should be a separate change, gated by a run that reproduces an existing
clean-versus-attack trajectory under the matching legacy profile.
