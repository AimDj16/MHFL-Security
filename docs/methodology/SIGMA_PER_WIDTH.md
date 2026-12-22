# Gaussian sigma per width (images and IDS)

Decided 2026-12-22. Machine-readable record: `configs/studies/images/IMG-SIGMA-PER-WIDTH-v1.json`.

## Why the earlier rule was changed

The agreed rule was one fixed absolute Gaussian standard deviation per dataset. The clean client update RMS
measured on the Large clean re-runs depends strongly on width and, less so, on allocation:

| Dataset | HOMO width 4 | HOMO width 8 | HOMO width 16 | HS / HOMO at the same width |
|---|---:|---:|---:|---|
| CIFAR-10 | 0.01637 | 0.01095 | 0.00675 | 1.64, 1.31, 1.08 at widths 4, 8, 16 |
| Fashion-MNIST | 0.01267 | 0.00762 | 0.00440 | 1.72, 1.41, 1.22 at widths 4, 8, 16 |

With the single pooled reference (CIFAR-10 0.01264, Fashion-MNIST 0.00913), sigma at multiplier 1.0 would be roughly
1.7 to 2.1 times the clean update at width 16 and 0.4 to 0.8 times at width 4. In HM and HSM, where the three widths
coexist, any difference in damage between tiers would mix the effect of heterogeneity with unequal relative attack
strength. Scaling sigma to each width removes that confound.

## Rule

sigma(client) = multiplier x R(dataset, width of the client), with R the E6.0-R reference computed from the HOMO FedAvg clean
runs of that width (seeds 42 and 211, rounds 1 to 96). The multiplier is chosen once by the pilot in
`A3_SIGMA_PILOT.md` and is the same for every width.

## What this does not change

* The image A3 pilot runs at width 8 only. Its reference is the width-8 value.
* Label-flip attacks (A1, A2) do not use sigma.
* Reference runs are existing clean runs. No new clean training is needed.

## Limits to state in the paper

* HS and HSM are relatively weaker than HOMO under a HOMO reference.
* The assumption that a HOMO width-w reference matches a width-w client inside a heterogeneous run is untested.
* The image attack code does not yet look sigma up by width (the IDS worker does).

## IDS (decided 2026-12-22)

The same rule applies: sigma(client) = multiplier x R(dataset, width of the client), always from HOMO FedAvg clean runs
(seeds 42 and 211, rounds 1 to 128, from `controls.csv` of the E60R archive). Registered in `IDS-ATTACKS-v1.json`.

| Dataset | Small | Medium | Large | HS / HOMO (Small, Medium, Large) |
|---|---:|---:|---:|---|
| 5G-NIDD (widths 8, 16, 32) | 0.003204 | 0.002065 | 0.001371 | 3.82, 3.90, 4.01 |
| ToN-IoT (first-layer widths 32, 64, 128) | 0.001625 | 0.001145 | 0.000760 | 1.82, 1.68, 1.70 |

It replaces one pooled value per dataset (0.004521 and 0.001464), which mixed HOMO and HS over the three widths.
No Gaussian IDS result had been read when it was replaced.

## Why HOMO and not each configuration's own clean run

Scaling sigma to each configuration's own clean update size would let heterogeneity set the dose. On 5G-NIDD, seed 42, width-8
updates are about 6 times larger under HSM FedRolex than under HM HeteroFL, so a larger effect there could come from more
injected noise rather than from heterogeneity. With the HOMO reference a client of a given width receives the same absolute
noise in every regime. The cost is that the noise is smaller relative to the clean update where clean updates are larger
(about 4 times smaller in 5G-NIDD HS). Report sigma divided by the paired clean RMS for every cell.

## Pilot capacity

`A3_SIGMA_PILOT.md` names Medium capacity (width 16) for the IDS pilot. The IDS worker trains HOMO and HS at the Large
architecture, which is what the study grid uses, so the IDS pilot runs at Large with the Large reference. Recorded before
any pilot result was read. The multipliers, thresholds and selection rule are unchanged.
