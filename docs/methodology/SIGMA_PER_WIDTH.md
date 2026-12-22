# Gaussian sigma per width (images)

Decided 2026-12-22. Machine-readable record: `configs/studies/images/IMG-SIGMA-PER-WIDTH-v1.json`.

## Why the earlier rule was changed

The agreed rule was one fixed absolute Gaussian standard deviation per dataset. The clean client update RMS
measured on the Large clean re-runs depends strongly on width and, less so, on allocation:

| Dataset | HOMO width 4 | HOMO width 8 | HOMO width 16 | HS / HOMO at the same width |
|---|---:|---:|---:|---|
| CIFAR-10 | 0.01637 | 0.01095 | 0.00675 | about 1.6 to 1.7 |
| Fashion-MNIST | 0.01267 | 0.00762 | 0.00440 | about 1.6 to 1.7 |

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
* The code does not yet look sigma up by width.
* IDS: undecided. Per-tier clean RMS must be checked before the IDS Gaussian pilot.
