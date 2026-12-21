# A3 sigma multiplier: pilot and selection rule

Status: **PROPOSED, not frozen.** Nothing runs until the user freezes the numbers marked [FIX].
This chooses the one primary multiplier m in {0.25, 0.5, 1.0}. The absolute noise is
sigma = m x reference, with the clean reference per dataset from `references.csv` (IDS, E6.0-R)
and the image calibration (`tools/sigma`). Rule and reference are chosen before this pilot.

## Why a pilot, and why not on seeds 42 and 211

Confirmatory seeds 42 and 211 must not influence any attack setting. The pilot uses only the
qualification seeds **17 and 29**. A multiplier chosen after seeing 42 and 211 would make those
seeds non-confirmatory.

## Pilot design

One cell per domain, chosen because it is the simplest regime, not because it is expected to be
vulnerable: **HOMO, FedAvg, Medium capacity, 30% compromised clients (9 clients), A3 only.**

| Domain | Datasets | Cell | Seeds | Attacked runs | Clean runs needed |
|---|---|---|---|---:|---:|
| Images | CIFAR-10, Fashion-MNIST | width 8, 192 rounds | 17, 29 | 12 | 4 |
| IDS | 5G-NIDD, ToN-IoT | MLP width 16, 256 rounds | 17, 29 | 12 | 4 |

Each domain: 2 datasets x 2 seeds x 3 multipliers. Poisoning in rounds 1 to 96. The clean runs
for seeds 17 and 29 must use the same protocol and code path as the attacked runs. Existing
17/29 runs qualify only if their protocol matches exactly; otherwise they are re-run.

## Measure

D(m) = clean mean Macro-F1 minus attacked mean Macro-F1, in percentage points, over rounds
65 to 96 (the last 32 poisoned rounds), averaged over the two pilot seeds, per dataset.
R(m) = attacked mean Macro-F1 / clean mean Macro-F1 over the same rounds.
N = absolute difference between the two clean pilot seeds over the same rounds (noise scale).

## Selection rule (decided before the pilot is read)

A multiplier m is **eligible** for a domain if, on **both** datasets of that domain:

* detectable: D(m) >= max(2.0 pp, 2 x N)        [FIX: 2.0 pp and 2 x N]
* not collapsed: R(m) >= 0.50                    [FIX: 0.50]

The primary multiplier is the **smallest eligible** m. The reasoning: the study asks whether
heterogeneity amplifies or attenuates damage, which needs an attack strong enough to measure and
weak enough to leave room to rise or fall. One multiplier per domain, applied to every
capacity, mechanism, regime, seed and dose. No per-cell tuning.

If **no** multiplier is eligible, the rule does not choose. Report the pilot to the user, who
registers an amendment before seeds 42 and 211 are looked at. The other two multipliers remain as
a sensitivity analysis on a pre-registered subset of cells.

## What must exist before the pilot can run

1. The image worker must run A3 with a **fixed absolute sigma**. Today it uses the older relative
   rule, so the unified attack must be wired in and pass a parity gate.
2. An IDS attacked-run worker does not exist yet (the old attack module is only used by pilot
   scripts). It must be built and pass the same gate: with the attack off, it reproduces an
   archived clean trajectory exactly.
3. Clean runs for seeds 17 and 29 in the final protocol, if the existing ones do not match.
4. The image reference: two Large runs still in progress on PC05 and PC06.

## Not decided here

The window used for the image reference (rounds 1 to 96 or 1 to 128), and the A2 dose.
