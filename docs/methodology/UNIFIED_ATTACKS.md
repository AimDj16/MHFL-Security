# Unified attack interface · draft v0

**Status: implemented and tested; selector and flip fraction decided; window and Gaussian rule open; not registered; not wired into any worker.**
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
3. **Window: open.** Recommended `[0, 96)`: it matches the registered image
   schedule (poisoned rounds 1 to 96, recovery after) and the existing analysis
   (impact over rounds 65 to 96, residual over the last 32). `study_spec` makes
   it a required argument. For IDS runs of 256 rounds, report recovery at matched
   rounds after cessation, not only at the end.
4. **Gaussian rule: open.** Recommended: one fixed absolute sigma per dataset,
   set as a registered multiplier of the median clean per-client update RMS and
   never retuned by capacity or mechanism, as `qualify-image-parameters.md`
   proposes. Record the realised sigma-to-update ratio per cell.

## Not done yet

Workers (`night192.py` and the IDS runners) still call the old modules. Switching
them should be a separate change, gated by a run that reproduces an existing
clean-versus-attack trajectory under the matching legacy profile.
