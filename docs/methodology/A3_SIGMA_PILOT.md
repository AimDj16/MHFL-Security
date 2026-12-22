# A3 sigma multiplier: pilot and selection rule

Status: **DESIGN FROZEN BY THE USER on 2026-12-21** with the thresholds below as proposed.
The image sigma reference is still pending (see the last section). Registration:
`configs/studies/images/IMG-A3-PILOT-v1.json`.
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

* detectable: D(m) >= max(2.0 pp, 2 x N)        [frozen: 2.0 pp and 2 x N]
* not collapsed: R(m) >= 0.50                    [frozen: 0.50]

The primary multiplier is the **smallest eligible** m. The reasoning: the study asks whether
heterogeneity amplifies or attenuates damage, which needs an attack strong enough to measure and
weak enough to leave room to rise or fall. One multiplier per domain, applied to every
capacity, mechanism, regime, seed and dose. No per-cell tuning.

If **no** multiplier is eligible, the rule does not choose. Report the pilot to the user, who
registers an amendment before seeds 42 and 211 are looked at. The other two multipliers remain as
a sensitivity analysis on a pre-registered subset of cells.

## What must exist before the pilot can run

1. Images: nothing to wire. The existing image A3 already adds Gaussian noise with a fixed absolute
   sigma in rounds 1 to 96 (this corrects an earlier version of this note). The pilot runner
   `experiments/benign/a3_pilot_images.py` reuses the frozen worker unchanged.
2. An IDS attacked-run worker does not exist yet (the old attack module is only used by pilot
   scripts). It must be built and pass the same gate: with the attack off, it reproduces an
   archived clean trajectory exactly.
3. Clean runs for seeds 17 and 29 in the final protocol, if the existing ones do not match.
4. The image reference: two Large runs still in progress on PC05 and PC06.

## Not decided here

The window used for the image reference (rounds 1 to 96 or 1 to 128), and the A2 dose.

## Running the image pilot (one trajectory per PC)

16 runs: 2 datasets x 2 seeds x 4 cells (clean, m0.25, m0.5, m1.0), one per workstation. Run
`run_a3_pilot_images.ps1 -Revision <sha> -Dataset <d> -Seed <17|29> -Cell <clean|m0.25|m0.5|m1.0>`.
Add `-Preflight` first: it prepares the data and the attack assignment and stops before training.
The clean cells need no sigma and can run now. Attacked cells refuse to start until
`reference_by_dataset`, `reference_rule` and `reference_window` are registered in the JSON.
Whether seeds 17 and 29 work through the frozen data preparation is untested; the preflight checks it.

## IDS amendment 1 (22 December 2026): higher multipliers

First results (HOMO, FedAvg Large, 30 percent, rounds 65-96), clean minus attacked macro-F1 in pp:

| Dataset | Seed | 0.25 | 0.5 | 1.0 |
|---|---:|---:|---:|---:|
| 5G-NIDD | 17 | 0.000 | 0.001 | 0.001 |
| 5G-NIDD | 29 | -0.001 | -0.002 | -0.003 |
| ToN-IoT | 17 | -0.010 | pending | pending |
| ToN-IoT | 29 | 0.000 | pending | pending |

The clean 5G-NIDD seeds differ by 1.012 pp, so the rule asks for at least 2.02 pp there. The rule must hold on both datasets, so none of the three can be chosen whatever ToN-IoT shows. This null is reported in the paper.

A likely reason is averaging. Nine of thirty equally weighted clients add independent noise, so the noise in the aggregate has a standard deviation of sqrt(9)/30 = 0.1 sigma, one tenth of a typical clean client update at multiplier 1.

Multipliers 4, 8, 16, 32 and 64 are added on the same pilot seeds. Thresholds, window and the smallest-eligible choice are unchanged. The amendment was written before any of these runs and before any attacked confirmatory run. Such updates are many times larger than honest ones, so a norm check would probably notice them; the study has no defence, and the paper must say so.

### Amendment 1, 5G-NIDD result

| Seed | 4 | 8 | 16 | 32 | 64 |
|---|---:|---:|---:|---:|---:|
| 17 | 0.032 | 0.105 | 0.158 | 0.104 | pending |
| 29 | 0.004 | -0.011 | 0.194 | 0.176 | -0.068 |

Attack records confirm that the noise was sent in all 96 rounds. At multiplier 64 the submitted updates had a median norm 47 times the honest one (seed 29). Independent noise on 9 of 30 clients therefore does not harm the HOMO model here at any tested level. The noise is not raised further.

### IDS decision (22 December 2026)

5G-NIDD seed 17 at 64 lost 0.374 pp and seed 29 lost -0.068 pp (mean 0.153). All eight levels are complete there and none reaches 2.02 pp, so no multiplier is eligible. By owner amendment the grid keeps one Gaussian cell, 30 percent at multiplier 64, as a reported null and to test whether heterogeneity turns harmless noise harmful. It was fixed while ToN-IoT 16 to 64 was still running.
