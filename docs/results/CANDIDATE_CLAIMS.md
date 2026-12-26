# Candidate claims, IDS part

**Main messages (owner, 24 December 2026, provisional until the images are read):** (1) A1. (2) B1. (3) B3 with B4 and B5: the registered 30 % first, then 20 % as exploratory emphasis. (4) C1 with C4 and F3: strength for each dataset, weak on ToN. (5) D1 with D4. Everything else is supporting or goes to the appendix. How many clear results could be luck: `FINDINGS.md`, section 13b.

**A list to choose from, not the final claims table** (owner, 24 December 2026). Every number is in `FINDINGS.md`, section in brackets.
Strength: strong = clear in 5 of 5 repeats without one seed, moderate = 3 or 4, weak = 0 to 2. "Count" = a count of runs or models, which gets no strength. Main claims use strong and moderate results only.
5G = 5G-NIDD, ToN = ToN-IoT. Damage is macro-F1 unless another score is named.

## A. Data heterogeneity
| No. | Candidate claim | Label | 5G | ToN |
|---|---|---|---|---|
| A1 | Non-IID data greatly increase the damage of sign flipping: +27.0 and +39.3 at 30 % (4) | registered secondary | moderate | strong |
| A2 | With non-IID data the flip to Benign makes the model miss 24.2 points more attack traffic, without more false alarms (4, 4f). **Only with the limit of section 3d: measured almost only on one pattern** | registered secondary; false alarms exploratory | strong | no clear direction |
| A3 | Damage from non-IID data is there from the first rounds: +14.1 and +24.2 in rounds 1-32, sign flip 30 % (4e) | exploratory | strong | strong |
| A4 | With IID data and one model size, sign flipping at 30 % costs only about 3 points (2.8 and 3.4) (4) | registered secondary | strong | strong |

## B. Mixed model sizes (H1)
| No. | Candidate claim | Label | 5G | ToN |
|---|---|---|---|---|
| B1 | With IID data, mixed sizes add little. ClusterFedAvg is clear in 0 of 6 main comparisons, HeteroFL in 1 of 6 (+1.2), FedRolex in 4 of 6 (+2.2 to +5.5, in the measure of each attack) (5) | **registered main** | FedRolex moderate, weak | FedRolex strong, strong; HeteroFL weak |
| B2 | With non-IID data, mixed sizes add damage under sign flip 30 % with HeteroFL: +22.5 (5) | registered secondary | moderate | runs collapsed |
| B3 | With non-IID data, ClusterFedAvg adds damage at 20 % sign flip: +25.0 and +20.6 (4b). At 30 % there is no clear direction on 5G | registered secondary; stressing 20 % is exploratory | strong | moderate |
| B4 | The two kinds cost more together than their sum, ClusterFedAvg, sign flip 20 %: +25.7 and +20.4 (4b) | registered secondary; stressing 20 % is exploratory | strong | moderate |
| B5 | At 20 % sign flip ClusterFedAvg loses at least 20 points in 10 of 10 runs, FedAvg in HS in 3 of 10 (4b) | exploratory | count | count |
| B6 | This extra damage is almost absent in rounds 1-32 and then grows: growth +21.9 and +20.0 (4e) | exploratory | strong | strong |

## C. Uneven damage, failed sizes and recovery
| No. | Candidate claim | Label | 5G | ToN |
|---|---|---|---|---|
| C1 | One model per size with non-IID data means more damage on average and very unequal between sizes: gap +49.3 and +31.3 (5b) | exploratory | strong | weak |
| C2 | HeteroFL narrows this gap: -23.2 at 20 %, -27.2 at 10 % (5b) | exploratory | strong | seeds disagree |
| C3 | Sign flip 20 % makes single size models call most normal traffic an attack: false alarms +29.9 and +40.8, 10 of 30 size models against 0 of 30 in HS (4f) | exploratory | strong | strong |
| C4 | Damage stays after the attack mostly in HSM: at least 10 points left in 7 of 8 finished ClusterFedAvg runs (2 collapsed) against 1 of 10 in HS, at 30 % (11) | residual registered secondary; the count exploratory | strong (+16.2, +9.8) | count |
| C5 | All 12 collapses of the main grid are HSM, sign flip 20 or 30 %. So is the one in DC-FL without validation (8) | registered rule, count | none | count |

## D. Server training (H2)
| No. | Candidate claim | Label | 5G | ToN |
|---|---|---|---|---|
| D1 | The effect of server training depends on the dataset. Random flip 30 %, HM: DC-FL +9.8 and -4.1, FedDF +6.4 and -8.5 (9) | **registered main** | DC-FL strong, FedDF weak | strong, strong |
| D2 | In HSM our own method DC-FL lost less than ClusterFedAvg in 6 of 23 comparisons, in none of the three main attacks at 30 %. FedDF did not lose less, but on 5G-NIDD it often kept a higher macro-F1, in line with its higher clean macro-F1 (9) | registered secondary | 2 strong | 2 strong, 1 moderate, 1 weak |
| D3 | Validation in DC-FL did not reduce damage in general. Random flip, HM: +8.7 damage with it, macro-F1 under attack 6.7 lower (9) | registered supplement | strong | no clear direction |
| D4 | Distillation makes the sizes alike: gap -49.0 (FedDF) and -49.3 (DC-FL) at sign flip 20 %. It can spread a loss: FedDF, ToN, 10 %, best size +19.8 (5b) | exploratory | strong | gap weak (DC-FL); loss strong |
| D5 | With distillation a lost class is lost by all sizes: FedDF 37 of 53, DC-FL 25 of 37, ClusterFedAvg 2 of 107 (7b) | exploratory | count | count |

## E. Who and what is hit
| No. | Candidate claim | Label | 5G | ToN |
|---|---|---|---|---|
| E1 | With IID data the Small model pays most with random flip 30 %: 9.6 points more than Large (HOM) (6) | sizes registered secondary; Small minus Large exploratory | no clear direction | strong |
| E2 | The three worst honest clients lose 52 and 59 points of accuracy in HS under sign flip 30 %, against 0.2 and 2 in HOM (7) | exploratory | strong | strong |
| E3 | When all clients train together, a client is hurt because of its data, hardly because of its size: +7.1 and +22.6 at sign flip 20 % (6b) | exploratory | moderate | strong |
| E4 | With IID data the lost classes are the rare ones: 22 of 22 and 16 of 22 (7b) | exploratory | strong | strong for sign flip, weak for random flip; one rare class |
| E5 | With non-IID data and one model per size, a class falls more when attackers own most of it: random flip 30 % +68.0 and +30.7. Rarity shows no such effect (7b) | exploratory | strong | strong; weak for sign flip 20 % |
| E6 | Large can keep a rare class (ICMPFlood) that FedDF, DC-FL and FedRolex then lose, random flip, HM (7b) | exploratory | strong | opposite for mitm: FedDF loses 37.7 points less in Medium (moderate) |

## F. Methods and reporting
| No. | Candidate claim | Label | 5G | ToN |
|---|---|---|---|---|
| F1 | Small damage is not robustness. FedRolex loses clearly less in 11 comparisons, but its macro-F1 under attack is clearly higher in 2 and lower in 7 (3b) | exploratory | count | count |
| F2 | No method has the best balance everywhere (3c) | exploratory | count | count |
| F3 | A mean over the sizes can describe no model: 17 of 46 finished HSM runs have 20 points or more between the sizes at sign flip 20 %, 0 of 70 others (4e) | exploratory | count | count |
| F4 | The boosted targeted flip works in every condition: missed attacks +19.4 to +48.5 and +3.9 to +11.7 over the plain flip, FedAvg and ClusterFedAvg, 30 % (4, 10) | supplementary attack, planned before the results | strong | strong in HOM and HM, moderate in HSM, weak in HS |
| F5 | Gaussian noise is weak: clear in 2 of 24 cases, about one of them could be luck (4) | registered secondary | 2 clear cases | none |

## Not proposed as claims
- Why mixed sizes add damage with non-IID data: fewer clients per model and their data change together.
- The cause of the collapses (one class owned by attackers): limits chosen after seeing the data. The image prediction will test it.
- DC-FL recovers better (17.0 points less left at 30 % on 5G): stays in the H2 section with its limits, no main claim (owner).
- FedDF, sign flip 10 %, HSM, ToN: +12.1, but zero in rounds 33-64. No main claim (owner).
- Anything about detection. No detector was tested.
- Anything beyond IDS until the images are read.
