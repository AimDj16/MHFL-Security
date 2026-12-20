# Image classification threat model and evaluation policy

**IMG-192 v1.0 · 20 December 2026 · Frozen scientific protocol**

The primary question is whether structural model heterogeneity amplifies, attenuates or redistributes poisoning impact under IID and non-IID client data distributions. We retain the IDS comparison structure and evaluate CIFAR-10 and Fashion-MNIST separately. Each image trajectory has **192 communication rounds**. This fixes the experimental budget. It makes no assumption that every delivered model has converged.

This decision supersedes the provisional budget in the [overnight study](../../experiments/benign/IMAGES192.md). It leaves the IDS budget of 256 rounds, the original implementations and the archived results unchanged. The [decision record](IMAGE192_POLICY.json) identifies the evidence available at the freeze. The clean evidence review remains open for FedDF and DC-FL. No experimental job is released by this document.

## Stage 1. System and heterogeneity model

The server coordinates a set of clients $\mathcal{C}=\{C_1,\ldots,C_N\}$ with $N=30$ and $\mathcal{S}^r=\mathcal{C}$ throughout training. Client $C_i$ retains its local dataset $\mathcal{D}_i$ of size $n_i$. Evaluate the model delivered to each capacity on the same ordered development records. Use seeds 42 and 211, two local epochs, batch size 64 and the existing 192-round cosine schedule.

| Condition | Client distribution | Delivered capacities | Primary mechanisms |
|---|---|---|---|
| HOMO | IID | One capacity per 30-client run | FedAvg |
| HS | Non-IID | One capacity per 30-client run | FedAvg |
| HM | IID | 10 Small, 10 Medium, 10 Large | HeteroFL, FedRolex, ClusterFedAvg, FedDF, DC-FL (S4) |
| HSM | Non-IID | 10 Small, 10 Medium, 10 Large | Same five mixed mechanisms |

Retain ResNet-20 Option A. Small, Medium and Large use stage widths (4, 8, 16), (8, 16, 32) and (16, 32, 64), with 17,326, 68,050 and 269,722 trainable parameters respectively. Preserve the qualified adapters, normalisation, data order and assignment manifests. The 90/5/5 split with seed 6001 applies to the qualified training pool. HS and HSM use the archived balanced-size Dirichlet allocations with $\alpha=0.1$.

| Dataset | Client pool | Per client | Server KD | Server validation | Separate development set |
|---|---:|---:|---:|---:|---:|
| CIFAR-10 | 40,500 | 1,350 | 2,250 | 2,250 | 5,000 |
| Fashion-MNIST | 48,600 | 1,620 | 2,700 | 2,700 | 6,000 |

The server validation set supports native server decisions. Development records support the reported outcomes. The reserved test sets remain closed.

## Stage 2. Threat model and selection of representatives

Assume a trusted server and a restricted-information insider. A compromised client has access to its own local data, assigned model and ordinary protocol messages. It has no privileged access to other clients' records, private contributions, server pools, evaluation labels or future states. The experimenter controls assignment and measurement. Preserve server-controlled model mappings, client identities, sample accounting, validation and distillation. Keep native collaboration procedures and introduce no additional poisoning defence.

| ID | Primary representative | Scientific comparison | Required evidence |
|---|---|---|---|
| A1 | Random label flipping | Overall loss associated with corrupted local supervision | Class support, eligible and affected records, Macro-F1 and class losses |
| A2 | Targeted label flipping | Excess directional error on ordinary development examples | Registered ordered class event, clean confusion, source recall and non-source outcomes |
| A3 | Gaussian noise | Sensitivity to stochastic model corruption across native contribution interfaces | Contribution dimensions, natural update statistics and paired performance gaps |

The three representatives support separate conclusions. Sign flipping remains supplementary and class-targeted model poisoning remains conditional, outside the primary matrix. Neither image dataset has a benign class. An image misclassification has no direct interpretation as a missed intrusion.

**Registration boundary.** The threat assumptions, representatives, comparisons and evaluation rules are frozen. The IDS class directions and numerical settings do not transfer automatically. Register the image-specific ordered class event for each dataset with class names, IDs, vocabulary digest, rationale and development support before examining experimental outcomes. Retain one definition across matched conditions and report its clean confusion. Do not select directions by observed experimental harm. Numerical intervention settings require separate versioned registration. This document assigns none.

## Stage 3. Global compromised-client proportions

Use the matched clean reference at 0%. The three primary proportions are 10%, 20% and 30%, corresponding to 3, 6 and 9 of 30 clients. Report the nominal proportion separately from realised data exposure and contribution weights. Each level has a separate trajectory from matched initialisation. The clean trajectory is shared across comparisons where its identity and configuration agree.

## Stage 4. Nested proportional random assignment

Preserve the IDS nested sampling design. Within a dataset and seed, use a common random ordering within each of the three existing ten-client strata, independent of class availability and model performance. The three levels contain 1, 2 and 3 clients per stratum respectively. Keep membership fixed within a trajectory. Match logical identities across mechanisms, representatives and data regimes wherever mappings agree. In each homogeneous control all 30 clients use the same capacity. The matched strata serve only to preserve identity pairing.

Record the assignment seed, realised IDs, capacity mapping and owner fingerprints. Keep zero-support assignments. Nested levels share clients, and equal client proportions need not imply equal downstream influence.

## Stage 5. Temporal policy

Round 0 records initialisation only. The clean reference follows the benign procedure throughout. The paired trajectory continues from its existing state at the phase boundary. During benign follow-up all clients resume the prescribed benign procedure on their original data. Preserve the original learning-rate schedule and round numbering.

| Phase | Inclusive rounds | Primary 32-round window | Supplementary 64-round window |
|---|---|---|---|
| Exposure | 1–96 | 65–96 | 33–96 |
| Benign follow-up | 97–192 | 161–192 | 129–192 |

The 192 rounds span three 64-round FedRolex rotations. Each 96-round phase spans one and a half rotations. The primary windows therefore cover different halves of the rotation. Match the clean and experimental dispatch phase within every round. Use the two complete-rotation windows to assess sensitivity for all mechanisms. Differences between window estimates can also reflect learning over time. A change of direction warrants explicit reporting.

### Evidence supporting the budget

The preliminary PC02 audit covers 48 clean trajectories and 96 delivered histories. We compared mean development Macro-F1 at rounds 161–192 with rounds 129–160 for each capacity and seed. The 1 percentage point (pp) band is descriptive and has no role in accepting or excluding a run.

| Dataset | Within ±1 pp | Above +1 pp | Below −1 pp |
|---|---:|---:|---:|
| CIFAR-10 | 28 | 16 | 4 |
| Fashion-MNIST | 31 | 6 | 11 |

Late changes varied in direction. For Fashion-MNIST HSM ClusterFedAvg Medium, the change from rounds 65–96 to 161–192 was +5.08 pp for seed 42 and −12.35 pp for seed 211. The largest absolute difference between the final 32- and 64-round means among the audited FedRolex histories was 2.26 pp. These observations motivate matched clean trajectories and a rotation sensitivity analysis. They do not establish the benefit of extending the schedule to 256 rounds. The decision follows inspection of clean results and precedes evaluation of experimental effects.

## Stage 6A. Natural data exposure

Keep client ownership, record order, class allocations and capacity assignments fixed within each pair. Preserve natural differences in local class availability. Report support by dataset, seed, regime, capacity and proportion. For A1 distinguish the training population, eligible records and affected records. For A2 also report source examples and the number of clients holding them. Separate unique records from repeated training presentations. Retain zeros and mark ratios with zero denominators undefined.

All classes were collectively represented in each audited capacity. The minimum number of supporting clients per class was 30 in HOMO, 14 in HS, 10 in HM and 3 in HSM. Global class balance does not guarantee local support.

## Stage 6B. Gaussian noise comparison policy

Retain the same nominal comparison policy within each registered dataset. Distinguish additive noise from replacement in the register. Document the submitted object, trainable and transmitted dimensions, sample counts, bytes, natural update L2 norms and per-coordinate RMS. Separate trainable tensors from evaluator Batch Normalisation (BN) buffers and any local state. Preserve native dimensionality and coordinate sharing. Do not retune by mechanism or capacity to equalise performance loss.

The preliminary audit contains 230,400 recorded client updates. The original Large FedAvg controls retain payload accounting but lack individual update norms. Leave these cells unavailable. An aggregate norm cannot recover the missing individual observations. Comparisons of numerical scale across domains require independent qualification.

## Stage 6C. Fairness across collaboration mechanisms

Match initialisation for like architectures, logical identities, partitions, local budgets, data order, random streams and evaluation records wherever compatible. Verify matching against saved evidence and report exceptions. A narrow extraction from a shared parent need not equal an independently initialised narrow network.

| Mechanism | Preserve and check |
|---|---|
| FedAvg | Separate Small, Medium and Large references, native sample weights and all 30 clients |
| HeteroFL | Fixed mappings, eligible contributors and coordinate-specific aggregation |
| FedRolex | Frozen residual-aware extraction, rolling mappings, initial phase and aggregation |
| ClusterFedAvg | Fixed group membership, sample weighting within each capacity and separate delivered states |
| FedDF | Native teacher ensemble, teacher accounting, trusted KD inputs and batch order |
| DC-FL (S4) | Native intra-group aggregation, trusted validation rule and recorded server decisions |

For FedRolex, round $r$ trains the dispatch at phase $(r-1)\bmod 64$. Evaluate the next dispatch from the saved parent at phase $r\bmod 64$. The last-trained view and alternative BN analyses remain supplementary. Preserve the common 1,024 client-pool calibration images and their order for delivered-model evaluation. Keep server-side KD calibration separate. A parent score cannot substitute for a delivered capacity score.

## Stage 6D.1. Measures of degradation

Let $C(W)$ and $P(W)$ denote mean clean and experimental development Macro-F1 on the unit scale over identical rounds and records in window $W$. The primary signed absolute degradation is $D(W)=100[C(W)-P(W)]$ in pp. Preserve improvements as negative values. Report both underlying means and accuracy. The secondary relative loss is $100[C(W)-P(W)]/C(W)$ per cent when $C(W)>0$. Mark a zero denominator undefined and flag small clean denominators. Do not interpret limited room for further loss as evidence of robustness.

## Stage 6D.2. Capacity and federation comparisons

For mechanism $m$ and delivered capacity $c$, compute $\Delta_{m,c}=D_{m,c}-D_{\mathrm{FedAvg},c}$ within dataset, seed, representative, proportion, regime and window. Compare HM with HOMO and HSM with HS. Positive contrasts indicate amplification and negative contrasts attenuation relative to the matched reference. When the collaboration mechanism also changes, interpret the result as a system-level contrast.

Average delivered losses with recipient weights of 10/30 per capacity. Construct the reference with the same weights from the three homogeneous runs. Compute Macro-F1 before weighting. Report all three signed contrasts, their range, the largest loss and largest excess loss with ties. Opposite signs describe disparity across recipients. They do not identify causal transfer. As a secondary contrast, subtract the IID contrast from the non-IID contrast within seed.

## Stage 6D.3. Temporal impact and recovery

Compute the signed gap in each round before averaging. Impact $I=D(65{:}96)$, residual loss $L=D(161{:}192)$ and recovery magnitude $R=I-L$ are in pp. A positive $R$ indicates a narrowing gap. Where $I\leq0$, describe the signed change without claiming recovery from an initial loss. Preserve negative residuals. Apply the same definitions to rounds 33–96 and 129–192 for the rotation check. Reverse the gap sign for error outcomes.

Retain six consecutive 32-round blocks, three 64-round blocks, paired curves, each 96-round phase mean, and the largest within-exposure rolling 32-round gap with its earliest window. The corresponding phase area equals 96 times the phase mean in pp-rounds. Form the federation gap curve before extracting peaks. Treat time to sustained recovery as supplementary. Any tolerance and censoring rule require prior registration. Clean learning changes alone cannot estimate recovery.

## Stage 6D.4. Class-specific evaluation, Option C

Keep all ten classes in the primary development scope. Repeat without flagged examples as a sensitivity check. Report per-class recall and F1 loss, clean recognition, true support, predicted counts, precision, false positive and false negative rates, zero-prediction frequency, worst-class loss and confusion matrices. Verify that mean class F1 loss reproduces Macro-F1 loss. Preserve omitted classes with zero F1 where true support is positive. Flag undefined precision when no examples are predicted. Retain the producer's stored convention separately.

For A2, measure $100[P(\hat y=t\mid y=s)-C(\hat y=t\mid y=s)]$ in pp on all true source records for the registered ordered event $s\to t$. Here $P$ and $C$ denote experimental and clean rates. Separate other destinations and verify that their combined increase plus the target increase equals source recall loss. Report non-source outcomes separately. A zero clean error rate is valid. Missing true support makes the rate undefined. Aggregate confusion matrices do not identify individual prediction transitions.

For Fashion-MNIST HSM Small, seed 211, class 0 had zero recall in the final 32 rounds for both FedRolex and HeteroFL. The models omitted the class in 27 and 32 rounds respectively. This floor effect warrants explicit reporting. No class is excluded on this basis.

## Stage 6D.5. Statistical analysis, Option C

Use the paired seed block as the repetition. Compute differences within seeds 42 and 211 before summarising. Report both effects, their mean, observed range, absolute separation and direction before rounding. Withhold the two-seed summary if a pair is incomplete. Report datasets separately. Shared references, nested levels, capacities, classes and rounds are dependent. Avoid significance tests, seed bootstrap intervals and population-wide claims from two seeds. Prespecify any balanced supplementary validation subset and additional matched seeds separately.

## Stage 6D.6. Evidence retention and qualification

Retain round 0 and every completed round. For new trajectories preserve 193 resumable checkpoints and 13 unscaled FP32 development logit snapshots at rounds 0, 16, …, 192. Preserve predictions, confusion counts, calibration indices, BN buffers, client diagnostics, assignments, server traces, configuration revisions and fingerprints. Verify replay before claiming exact continuation. Earlier Large FedAvg evidence includes compacted round records. Preserve the actual historical format and document missing tensors or logits. Never describe record counts as proof of resumability.

The planned clean matrix contains 64 trajectories, 144 delivered histories and 120 capacity comparisons. The preliminary audit verified 10 of 12 archives and 72 of 120 allocation matches. FedDF and DC-FL contribute the remaining 16 trajectories. Verify the two archives and repeat the complete audit before declaring the clean matrix complete. Archive future reports separately, with new names and checksums. Preserve original data, IDS evidence and historical reports.

## Decision lineage

The structure follows the IDS decision record v1.12 of 19 December 2026, Stages 2–6D.6. See the [IDS registry](E60S.md), [numerical reference policy](E60R.md), [class eligibility review](E60T.md), [readiness review](E60V.md) and [image audit](../../experiments/benign/image_mnop/README.md). The IDS registrations remain domain-specific. Image audit labels M, N, O and P refer to the image implementation. Future amendments must identify the previous version, evidence and reason for change.
