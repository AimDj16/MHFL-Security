# Unified attack interface · draft v0

**Status: implemented and tested; not registered; not wired into any worker.**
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

## Decisions needed before registering a new study

These are scientific choices, so the code has no defaults for them.

1. **Selector.** Keeping each domain's current selector preserves comparability
   with existing IDS and image results. A single selector makes new runs
   comparable across domains but breaks that continuity.
2. **Window.** `[0, 96)` for a 192-round run matches the image policy and enables
   the recovery analysis for every attack. `null` means poisoning never stops.
3. **Gaussian rule.** A fixed registered σ keeps the dose the same across model
   widths. A relative σ scales with each client's own update, so the dose varies
   with capacity, which is the factor under study.
4. **Flip fraction.** The primary image A1 uses 1.0 and IDS label flipping is
   always 1.0. Keep 1.0 unless a different value is registered first.

## Not done yet

Workers (`night192.py` and the IDS runners) still call the old modules. Switching
them should be a separate change, gated by a run that reproduces an existing
clean-versus-attack trajectory under the matching legacy profile.
