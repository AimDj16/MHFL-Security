# Study scope and paper plan

**23 December 2026. Branch `feature/unified-attacks`. Draft due for the supervisor meeting on 5 January 2027.**

This page is a summary. If it disagrees with a registration file in `configs/studies`, the registration file is right.
No damage result of an attacked grid run had been read when this page was written.

## Question

Does model-size heterogeneity amplify, reduce or redistribute the damage of poisoning attacks in federated learning, compared with same-size FedAvg on the same data with the same attackers?

## Scope

- 4 datasets: 5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST
- 4 conditions: HOMO, HS, HM, HSM
- 16 configurations of condition and method
- 5 seeds: 42, 211, 307, 509, 701. Pilot seeds 17 and 29 are never reported as results
- 30 clients, all taking part in every round. Attack rounds 1 to 96
- No poisoning defence

| Part | IDS runs | Image runs |
|---|---:|---:|
| Main grid, clean runs included | 1920 | 1440 |
| Boosted targeted flip | 160 | 160 |
| Attacker placement | 0 | 120 |
| **Total** | **2080** | **1720** |

Total: **3800 runs**, pilots not counted.

## Attacks

| Attack | Type | Objective | Attackers |
|---|---|---|---|
| Random label flip | Data | Untargeted | 10, 20, 30% |
| Targeted label flip | Data | Targeted | 30% |
| Targeted flip toward Benign (IDS only) | Data | Targeted | 10, 20, 30% |
| Sign flip | Model | Untargeted | 10, 20, 30% |
| Gaussian noise | Model | Untargeted | 30% |
| Boosted targeted flip (supplementary) | Data and model | Targeted | 30% |

## Added to the first plan

1. Seeds 307, 509 and 701, to separate an effect from seed variation.
2. Sign flip became a main attack. It was supplementary.
3. Targeted flip toward Benign for IDS, the evasion case.
4. Placement test: attackers all Large or all Small.
5. Boosted targeted flip. Policy v1.0 of 20 December listed class-targeted model poisoning as conditional. It was activated on 23 December.

## Boosted targeted flip

Attacked clients train on the targeted labels, then enlarge their update:

    submitted = received + g * (trained - received),   g = 1 / attacker share = 100 / 30 = 3.33

- Labels: automobile to truck, Pullover to Coat, UDPFlood to Benign (5G-NIDD), ddos to normal (ToN-IoT).
- The factor comes from the design and is not tuned. With equal client weights, the mean attacker update gets a total weight of 1 instead of 0.3.
- Same clients, labels, seeds and clean runs as the unboosted flip, so the difference is the effect of the boost.
- Honest behaviour from round 97.
- Registration: `configs/studies/attacks/TARGETED-MODEL-POISONING-v1.json`. Code: `experiments/benign/boosting.py` and `BoostedTarget` in `experiments/benign/image_grid_worker.py`.

Limits to state in the paper: some attackers in non-IID data may hold no source-class row and then boost an honest update, and a check on update size would probably notice the attack.

### Sources

This is an adapted known attack, not a new one.

| Paper | Used for |
|---|---|
| Bhagoji et al., Analyzing Federated Learning through an Adversarial Lens, ICML 2019, arXiv 1811.12470 | Main source: explicit boosting with factor 1 / attacker share. One attacker, chosen samples, no trigger |
| Bagdasaryan et al., How To Backdoor Federated Learning, AISTATS 2020, arXiv 1807.00459 | Same scaling (model replacement). Their attack is a backdoor |
| Partner in Crime: Boosting Targeted Poisoning Attacks against Federated Learning, 2024, arXiv 2407.09958 | Closest: source-to-target labels with a boosted update as a baseline. **To read before citing** |

## Out of scope

- **Backdoor attacks: future work.** They need a trigger suited to each data type, including triggers that stay valid in network traffic, and a separate evaluation on triggered inputs. How a trigger survives partial aggregation and distillation across model sizes needs its own study.
- **Defences: future work.** This study first measures the attacks without a defence.

## Paper status

| Section | Can be written now | Still needed |
|---|---|---|
| System and threat models, attacks | Yes, drafted | Review, new citation |
| Experimental methodology | Yes | Corrections, for example the FedDF server learning rate is 0.001 |
| Measures, hypotheses, statistics | Yes | To write from the registrations |
| Collapse, weak-cell and placement rules | Yes | To write from the registrations |
| Results structure, empty tables and figures | Yes | Numbers |
| Results text | No | Finished runs and analysis |
| Discussion, abstract, conclusion | No | Results |

## Expected dates

| Runs | Expected |
|---|---|
| IDS main grid | Night of 23 to 24 December |
| Image main grid | About 26 December |
| Boosted flip and placement test | About 27 to 28 December |
| Cutoff for the first draft | 30 December, noon |

## Open points

- [ ] Ask the supervisor: open the reserved test set once, at the very end?
- [ ] First boosted run on a real GPU (PC02)
- [ ] Read the attack section of arXiv 2407.09958
- [ ] IDS analysis code, tested before the results are opened
- [ ] No more experiments before the draft
