# Image classification policy, amendment v1.1

**IMG-192 v1.1 · 22 December 2026 · Agreed by the study owner · Amends [v1.0](IMAGE192_POLICY.md)**

v1.0 stays unchanged in the repository. Everything not named here still follows v1.0: the threat model, 192 rounds, attack rounds 1–96, impact window 65–96, residual window 161–192, client data, no defence, development data only, reserved test set closed. The machine-readable record is [`IMG-POLICY-v1.1.json`](../../configs/studies/images/IMG-POLICY-v1.1.json).

## What was known when this was written

- **Seen:** all clean results for seeds 42 and 211 (table from `tools/ids/image_clean_check.py`), the IDS attack-strength pilot, and the run status of the IDS grid.
- **Not read for this amendment:** any result of the image pilot IMG-PILOT-v2 (seeds 17 and 29), which was still running.
- **Exists already:** random label flipping on HOMO FedAvg, seeds 42 and 211 (`A1-100-HOMO-Attack-v2`), run under v1.0. Only file lists and a check that repeated weights agree across PCs were used. Its damage was not read for this amendment.
- Rules 5 to 7 below were chosen after seeing clean results. The paper must say so.

## Changes

| # | v1.0 | v1.1 | Reason |
|---|---|---|---|
| 1 | Three attacks; sign flip supplementary | **Sign flip is a fourth main attack (A4)** | It is a standard strong attack under plain averaging, it harmed the IDS pilot model, and it makes the image and IDS designs match |
| 2 | Every attack at 10, 20 and 30% | **A1 and A4 at 10, 20, 30%. A2 and A3 at 30% only** | Computing time. The main comparison is at 30%. Same cells as the IDS grid |
| 3 | Seeds 42 and 211 | **Seeds 42, 211, 307, 509, 701** | Two seeds cannot separate an effect from seed variation, above all in HSM |
| 4 | Doses and noise not assigned | A1 and A2 change every eligible row of an attacked client. A3 noise follows the client's model width | See Settings |
| 5 | HM and HSM equal | **HM against HOMO is the main image result. HSM against HS is always reported, as the second and noisier result** | Clean seed gaps in rounds 65–96 average 0.7 pp (HM) and 7.0 pp (HSM) on CIFAR-10, 0.5 and 3.6 pp on Fashion-MNIST |
| 6 | Small denominators flagged | **Weak-cell rule** | A model with little to lose can look robust |
| 7 | Relative loss secondary | **Reported beside every absolute loss** | Same reason |
| 8 | No rule for runs that break down | **Collapse rule**, images and IDS | See below |
| 9 | Balanced attackers only | **Placement test added as supplementary** | See below |

This also replaces the sentence in IMG-PILOT-v2 that the pilot decides which attacks get three shares. The cells are now fixed whatever the pilot shows. The pilot still sets the Gaussian multiplier and reports attack strength.

## Hypotheses

The two IDS hypotheses apply to images unchanged. Both are two-sided and both are reported whatever the results.

- **H1, model heterogeneity:** damage of HeteroFL, FedRolex and ClusterFedAvg minus damage of same-size FedAvg.
- **H2, server training on trusted data:** damage of FedDF and DC-FL (S4) minus damage of ClusterFedAvg.

Main setting: 30% of clients, rounds 65–96, clean minus attacked in the same seed, each dataset and method separately, the three sizes with equal weight. Main measure: macro-F1 drop for A1, A3 and A4, and the increase in the source-to-target rate for A2.

## Settings

| Attack | Setting |
|---|---|
| A1 random flip | Every row of an attacked client gets a random wrong label, fixed for the run |
| A2 targeted flip | Every source row: CIFAR-10 automobile to truck, Fashion-MNIST Pullover to Coat (IMG-A2-EVENT-v1) |
| A3 Gaussian noise | Added noise with sigma = multiplier × clean HOMO update RMS at that client's width (IMG-SIGMA-PER-WIDTH-v1) |
| A4 sign flip | Submission = base − (local − base) |

The A3 multiplier is the smallest pilot level that meets the frozen rule in `A3_SIGMA_PILOT.md`. If none does, the grid uses 64 and reports the cell as a null, as in IDS.

## Seeds and time

Seeds run in the order 42, 211, 307, 509, 701. Seeds 307, 509 and 701 need new clean runs. **Noon on 30 December 2026** is the cutoff for the first draft. The draft reports every seed complete by then, with at least three intended. Seeds still running at the cutoff are finished and added afterwards, so the submitted paper reports all five. Results never decide whether a seed is run, kept or dropped. A method that is behind is shown with its own number of seeds.

Report every seed, the mean, the range and a descriptive 95% t interval over the paired seeds. No significance tests.

## Clean references

The frozen clean runs for 42 and 211 may be paired with attacked runs only after one repeat per method matches its archive exactly on today's PCs. If a method does not match, all its clean runs are repeated.

## Weak cells

A cell is **weak** if the clean macro-F1 of that model size, averaged over rounds 65–96, is below 30% in any seed. Weak cells are reported and stay in every average, with a sensitivity check that leaves them out. Small damage in a weak cell is never described as robustness.

From seeds 42 and 211 these are, all in HSM: CIFAR-10 FedRolex Small and Medium, ClusterFedAvg Small and DC-FL (S4) Large, and Fashion-MNIST FedRolex Small. New seeds can add cells.

## Collapse rule (images and IDS)

A run has **collapsed** if training stops because weights or submissions are no longer finite and a second attempt with the same settings stops in the same round. Any other stop is a technical failure and is repeated.

1. A collapsed run is a result. It is never dropped, replaced or repeated with milder settings.
2. Report how many runs collapsed in each cell, and the round.
3. For the missing rounds give two values. **Low:** the last measured score is carried forward. **High:** macro-F1 is zero (for IDS evasion, every attack is missed).
4. Any average or contrast that contains a collapsed run is shown for both values. For a contrast, take the combinations that give its smallest and largest value. If its sign changes between them, the direction is undecided.

The low value is a cautious assumption, not a proven limit. For IDS this rule was written after two runs were known to have collapsed (ToN-IoT, seed 42, HSM, HeteroFL, sign flip at 20 and 30%, rounds 60 and 50) and before any attacked grid damage was summarised.

## Placement test (supplementary)

Attackers in the main grid are spread equally over the three sizes. Every weight is then averaged over the same share of attackers, whichever clients train it. Park and Joe-Wong (2024, arXiv 2406.09877) argue that mixed models are vulnerable because some weights are averaged over few clients, and that attackers gain by choosing the largest model. The balanced design cannot test that.

- Three attackers (10%), either **all Large** or **all Small**. Compare them with each other and with the balanced 10% runs.
- HM only. HeteroFL, FedRolex and ClusterFedAvg. A1 and A4. Both datasets. Five seeds. 120 runs.
- In HeteroFL the attacker share on weights that only Large clients hold is then 30%, 0% and 10% (balanced). On weights that all clients hold it stays 10%.
- It runs after the main grid and may miss the first draft.

## FedRolex

FedRolex is weak even in HM: 22 pp (CIFAR-10) and 13 pp (Fashion-MNIST) below same-size FedAvg in rounds 65–96, in both seeds. Before its attacked runs, a saved clean model is scored at all 64 rolling positions, to see whether the low score depends on the position evaluated. FedRolex runs last in each seed. The other methods do not wait. The planned measure stays the next dispatch, whatever this check shows, and other views are supplementary.

## Size

| Part | Runs |
|---|---:|
| Attacked: 16 configurations × 2 datasets × 8 cells × 5 seeds | 1,280 |
| New clean: 16 × 2 × 3 seeds | 96 |
| Placement test | 120 |
| **Total, before clean repeats and any reuse of the earlier A1 runs** | **1,496** |

## Must be stated in the paper

- The cell reduction was made for computing time.
- HM was made the main image result after the clean results were seen.
- With balanced attackers, H1 does not test the vulnerability argued by Park and Joe-Wong. The placement test does.
- In HS and HSM the number of changed rows varies between seeds and sizes. Report the real counts.
- No defence is used. Large noise would probably be noticed by a size check.

## Not authorised by this document

The image grid code does not exist yet. FedDF and DC-FL (S4) still need an attack hook, and noise by client width is not in the image code. The grid starts only after those parts pass their tests.
