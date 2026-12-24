# Findings of the poisoning study

**Last update: 24 December 2026.** One place for every result, to write the paper from. The IDS part is complete. Images are running.

Each finding says how it was obtained:
- **Registered**: question, measure and rule were fixed before the results were opened.
- **Exploratory**: chosen after seeing results. The paper must say so.

Unless stated otherwise: 30 % attackers, rounds 65-96, five seeds, percentage points (pp), 95 % t interval over seeds. "Clear" means that all five seeds agree in sign and the interval excludes zero. Otherwise the text says "no clear direction".

Conditions: **HOM** (HOMO in the code) same data and same size; **HS** data differ; **HM** sizes differ; **HSM** both differ.

---

## 1. The story in five sentences

1. Statistical heterogeneity is the main factor that increases poisoning damage, above all for sign flipping.
2. Model-size heterogeneity adds little when clients have similar data. Combined with non-IID data it can add damage and make training collapse.
3. When clients are split by size, each model has ten contributors instead of 30. With non-IID data, 20 % sign-flipping attackers are then enough for large damage. Attackers can also own almost all of one class inside a group, which is the likely reason for the collapses.
4. Poisoning makes clients unequal: with non-IID data a few honest clients lose almost everything while the average hides it.
5. Server distillation spreads the damage evenly over the sizes, but can erase a class completely.

## 2. Runs

| Part | Runs | State |
|---|---:|---|
| IDS main grid | 1,920 | Complete: 1,908 finished, 12 collapsed |
| IDS boosted flip | 160 | Complete, no collapse |
| IDS DC-FL without validation | 80 | Running |
| Images | 1,720 | Running |

## 3. Clean performance (registered)

Macro-F1 (%), mean of sizes and seeds.

| | 5G-NIDD | ToN-IoT |
|---|---:|---:|
| HOM FedAvg | 92.9 | 93.5 |
| HM HeteroFL / FedRolex / ClusterFedAvg | 90.9 / **78.1** / 92.5 | 93.2 / **70.4** / 93.4 |
| HM FedDF / DC-FL | 94.2 / 96.2 | 93.6 / 93.7 |
| HS FedAvg | 89.3 | 82.8 |
| HSM HeteroFL / FedRolex / ClusterFedAvg | 77.5 / 64.5 / 72.8 | 75.9 / 55.6 / 76.2 |
| HSM FedDF / DC-FL | 88.6 / 79.3 | 79.7 / 78.2 |

- FedRolex is 15 to 23 pp below FedAvg in HM without any attack. Report it separately.
- Three clean models call 50 % or more of the source class Benign: 5G-NIDD seed 509 Small (HOM FedAvg and HM ClusterFedAvg) and seed 42 Medium (HSM ClusterFedAvg). They stay in, and the mean without that seed is also given.

## 4. What heterogeneity does to each attack

Damage in pp. HM and HSM average HeteroFL, FedRolex and ClusterFedAvg. Figure: `fig_main_heterogeneity.png`.

| Attack | Dataset | HOM | HM | HS | HSM |
|---|---|---:|---:|---:|---:|
| Sign flip | 5G-NIDD | 2.8 | 4.3 | 29.8 | 40.3 |
| | ToN-IoT | 3.4 | 6.1 | 42.7 | about 50, 6 of 15 runs collapsed |
| Random flip | 5G-NIDD | 5.9 | 8.3 | 18.3 | 21.1 |
| | ToN-IoT | 10.3 | 9.8 | 5.9 | 11.6 |
| Flip to Benign (evasion) | 5G-NIDD | 5.1 | 12.2 | 29.3 | 23.4 |
| | ToN-IoT | 0.3 | 1.1 | 2.4 | 3.6 |
| Boosted flip (evasion) | 5G-NIDD | 53.6 | 51.5 | 51.7 | 42.8 |
| | ToN-IoT | 12.0 | 10.7 | 8.1 | 7.4 |

**HS minus HOM, FedAvg** (secondary question, registered):
- Sign flip: **+27.0 [5.9, 48.1]** on 5G-NIDD and **+39.3 [30.3, 48.4]** on ToN-IoT, both clear.
- Flip to Benign: +24.2 [11.2, 37.1] on 5G-NIDD, clear. ToN-IoT no clear direction.
- Random flip: no clear direction on either dataset.

**Notes for the text**
- Sign and random flip use the macro-F1 drop, the two flips to Benign use the rise in evasion. Compare conditions within an attack, not heights between attacks.
- The boosted flip looks small on ToN-IoT because evasion counts all attack traffic. Without heterogeneity it hides 94 % of the DDoS traffic.
- Gaussian noise does almost nothing. The targeted flip between attack classes costs less than 4 pp on average, but moves about 20 % more DDoS traffic to DoS on ToN-IoT when the data differ.

## 4b. Do the two kinds add up? And the attacker share (registered secondary, first values)

**Extra damage beyond adding the two kinds:** (HSM - HS) - (HM - HOM), 30 %. Zero means that they simply add up.

| Attack | Dataset | HeteroFL | FedRolex | ClusterFedAvg |
|---|---|---|---|---|
| Sign flip | 5G-NIDD | **+20.5 [4.5, 36.5]** | -7.4 [-19.0, 4.1] | +13.8 [-11.4, 39.0] |
| Random flip | 5G-NIDD | +7.1 [-9.1, 23.3] | -6.7 [-20.8, 7.4] | +0.9 [-15.4, 17.2] |
| Random flip | ToN-IoT | **+5.1 [0.4, 9.8]** | **+6.7 [3.1, 10.3]** | +6.6 [1.4, 11.9], one or more seeds disagree |
| Flip to Benign | 5G-NIDD | -4.3 [-29.8, 21.2] | **-29.3 [-45.1, -13.5]** | -5.1 [-23.6, 13.4] |
| Flip to Benign | ToN-IoT | +0.7 [-0.5, 1.9] | -0.3 [-3.3, 2.6] | +0.9 [-0.9, 2.8] |
| Sign flip | ToN-IoT | three seeds only, the others collapsed | same | same |

- Bold is clear. The two kinds strengthen each other in some cases, not in general.
- The FedRolex value for the flip to Benign must be checked against its weak clean model before it is used.
- Boosted flip: only FedRolex on ToN-IoT is clear, +3.4 [0.0, 6.8]. Targeted flip and Gaussian: none.

**Damage at 10 / 20 / 30 % attackers:**

| Attack | Dataset | HOM | HM | HS | HSM |
|---|---|---|---|---|---|
| Sign flip | 5G-NIDD | 1.1 / 2.4 / 2.8 | 0.6 / 2.0 / 4.3 | 2.1 / 5.5 / **29.8** | 8.2 / **20.0** / 40.3 |
| Sign flip | ToN-IoT | 0.5 / 1.3 / 3.4 | 0.8 / 2.5 / 6.1 | 7.6 / 22.6 / 42.7 | 12.0 / 36.1 / 49.6 |
| Random flip | 5G-NIDD | 1.0 / 3.8 / 5.9 | 1.5 / 4.6 / 8.3 | 5.0 / 10.6 / 18.3 | 7.9 / 13.9 / 21.1 |
| Random flip | ToN-IoT | 0.7 / 5.0 / 10.3 | 1.4 / 5.4 / 9.8 | 0.1 / 2.2 / 5.9 | 4.9 / 7.0 / 11.6 |
| Flip to Benign | 5G-NIDD | -2.5 / -1.8 / 5.1 | 3.6 / 5.5 / 12.2 | 13.2 / 21.7 / 29.3 | 10.5 / 17.5 / 23.4 |
| Flip to Benign | ToN-IoT | 0.1 / 0.2 / 0.3 | 0.2 / 0.6 / 1.1 | 0.4 / 1.0 / 2.4 | 1.1 / 1.9 / 3.6 |

- ToN-IoT, HSM, sign flip misses 3 of 15 runs at 20 % and 6 of 15 at 30 %.

**Mixed sizes make fewer attackers enough (sign flip, 20 %, HSM minus HS):**

| | 5G-NIDD | ToN-IoT |
|---|---|---|
| ClusterFedAvg | **+25.0 [17.5, 32.5]** | **+20.6 [5.8, 35.4]** |
| HeteroFL | +16.3 [0.0, 32.7], one seed disagrees | four seeds: 6.9, 5.1, 5.4, 46.2 |
| FedRolex | +2.3 [-7.8, 12.4] | three seeds: -1.7, -11.1, -9.9 |

- Clear for ClusterFedAvg on both datasets. On 5G-NIDD every seed loses 26 to 43 pp, against -2 to 12 pp with one common size.
- ClusterFedAvg trains each size as its own FedAvg group of ten clients. The matching FedAvg run has the same model size and 30 clients. So this difference comes from **splitting the federation**, not from the size of the models.
- With IID data the same split adds almost nothing at 20 %: -0.7 on 5G-NIDD (no clear direction) and +0.2 on ToN-IoT. It needs both.
- FedRolex shows no such increase, but its clean model is weak in HSM.

**Why FedRolex shows -29.3 for the flip to Benign on 5G-NIDD:** HS, HM and HSM all end near 33 to 35 % hidden attack traffic, whereas HOM ends near 12 %. The effects do not add because each alone already reaches that level. It is not protection.

## 4c. Does one seed decide? (exploratory check, `tools/ids/ids_robustness.py`)

Each clear result was repeated five times, each time without one seed. This is strict, because four seeds give wider intervals.

| Strength | Results |
|---|---|
| **Strong, 5 of 5** | HS more than HOM: sign flip ToN-IoT (20 and 30 %), flip to Benign 5G-NIDD (10, 20, 30 %). HSM more than HS: sign flip 20 % ClusterFedAvg 5G-NIDD. HM: FedRolex with sign flip and flip to Benign, ToN-IoT. FedDF and DC-FL with random flip, ToN-IoT. DC-FL with random flip, 5G-NIDD |
| **Moderate, 3 or 4 of 5** | HS more than HOM: sign flip 30 % 5G-NIDD (3). HSM more than HS: HeteroFL sign flip 30 % 5G-NIDD (4), ClusterFedAvg sign flip 20 % ToN-IoT (3). HM: FedRolex sign flip 5G-NIDD (3) |
| **Weak, 1 or 2 of 5** | HSM more than HS: random flip 30 % ToN-IoT, all three methods (1 each). HM: FedRolex random flip 5G-NIDD (1), HeteroFL sign flip ToN-IoT (1). FedDF random flip (2) and DC-FL sign flip (2), 5G-NIDD. Combined effect: HeteroFL sign flip 5G-NIDD (2) |

Use the strong and moderate results for the main claims. Mention the weak ones with care.


## 5. H1: mixed sizes against the same size (registered)

Damage minus damage of FedAvg of the same size. Figure: `fig2_h1_hm.png`.

**HM against HOM (main comparison):**

| | Clear increase | Values |
|---|---|---|
| FedRolex | 4 of 6 | 5G-NIDD random +5.5 [1.0, 10.0], sign +2.6 [0.9, 4.3]; ToN-IoT sign +4.1 [1.6, 6.6], Benign +2.2 [1.9, 2.5] |
| HeteroFL | 1 of 6 | ToN-IoT sign +1.2 [0.1, 2.3] |
| ClusterFedAvg | 0 of 6 | for example 5G-NIDD sign -0.0 [-1.2, 1.2] |

No comparison shows a clear decrease.

**HSM against HS (secondary):**
- 5G-NIDD sign flip, HeteroFL: **+22.5 [7.2, 37.9]**, clear.
- ToN-IoT random flip: HeteroFL +5.5, FedRolex +4.5, ClusterFedAvg +6.9, all clear.
- ToN-IoT sign flip: runs collapsed, see section 8.
- The other comparisons have no clear direction and wide intervals.

**Write:** mixed sizes add little under IID data and can add damage under non-IID data. **Do not write** that there is no difference between HS and HSM.

## 6. Who pays, by model size

Figures: `fig_size_iid.png` (paper), `fig_size_noniid.png` (appendix). Damage per size is registered as secondary; the comparison Small minus Large is exploratory.

IID data, clear differences:

| Attack, dataset | Method | Small | Large |
|---|---|---:|---:|
| Random flip, ToN-IoT | FedAvg, one size at a time | 15.9 | 6.3 |
| Random flip, ToN-IoT | ClusterFedAvg | 16.2 | 6.2 |
| Random flip, 5G-NIDD | HeteroFL | 11.8 | 1.5 |
| Sign flip, 5G-NIDD | HeteroFL | 8.8 | 1.8 |
| Sign flip, 5G-NIDD | FedRolex | 8.0 | 1.5 |
| Sign flip, ToN-IoT | FedRolex | 8.8 | 3.3 |
| Sign flip, ToN-IoT | FedAvg, one size at a time | 4.4 | 2.5 |
| Random flip, ToN-IoT | FedRolex | 3.9 | **11.1** |

- Small usually pays most. It also happens with FedAvg, so small models are more fragile in themselves.
- FedDF and DC-FL give nearly equal damage to all sizes. That is fairer, not always smaller.
- With non-IID data only 1 of 24 comparisons is clear. Which data a client has matters more than its size.

## 7. Poisoning makes honest clients unequal (exploratory)

Accuracy of the received model on each honest client's own data, sign flip. Mean of the three worst of 21 honest clients. HM and HSM average all five methods. Figure: `fig7_honest_clients.png`.

| | 5G-NIDD before | under attack | ToN-IoT before | under attack |
|---|---:|---:|---:|---:|
| HOM | 96 | 96 | 97 | 95 |
| HM | 94 | 93 | 91 | 85 |
| HS | 92 | **41** | 75 | **16** |
| HSM | 83 | **27** | 60 | **11** |

- The drop is clear in HS and HSM on both datasets. Collapsed runs are left out, so HSM on ToN-IoT is optimistic.
- Part of the inequality is natural: clients with different data cannot all suffer alike.
- Updates of honest clients spread further apart under sign flip when both differ (relative spread about doubles, clear on both datasets). Label attacks do not show this.

## 8. Collapses

**Fact (registered rule, IDS-COLLAPSE-v1):** 12 of 1,920 main runs collapsed. All are ToN-IoT, HSM, sign flip at 20 or 30 %. That is 12 of the 50 runs of this kind. The matching 30 same-size runs (HS) had none.

**Which size explodes first** (exploratory, `tools/ids/collapse_origin.py`):

| Seed | First | Runs |
|---|---|---|
| 211 | Small | ClusterFedAvg, DC-FL, FedDF twice |
| 42 | Large | ClusterFedAvg, HeteroFL twice |
| 701 | Large | HeteroFL |

- It is not the Large model as such: Small and Large four times each. FedRolex (4 runs) cannot be judged because its parts change owner every round.
- With separate models only one size explodes. The others were normal when the run stopped.
- With HeteroFL the outer part, trained by the ten Large clients, explodes first and the shared parts follow within a few rounds. Weight sharing carries the collapse to the other sizes.

**Likely cause** (exploratory, `tools/ids/collapse_cause.py`): attackers own almost all of one important class in that group.

| Seed, group | Class | Rows in group | Attackers own (30 %) | (20 %) |
|---|---|---:|---:|---:|
| 42 Large | password | 5,733 | 99 % | 99 % |
| 211 Small | injection | 5,382 | 99 % | 95 % |
| 701 Large | ransomware | 4,531 | 96 % | 96 % |

- One simpler measure covers both: attacker rows minus honest rows of a class. The three groups that exploded rank first, second and third of the 15 size groups, at 30 % (5,618, 5,274, 4,169; next 3,565) and at 20 % (5,618, 4,844, 4,169; next 2,825). It uses the three classes per group that the check printed, and was also chosen after seeing the data. This is the measure used for the image prediction.
- Among all 30 clients, attackers never own more than 73 % of a class with at least 1,000 rows on ToN-IoT.
- First guess "more than 50 %" was wrong: every ToN-IoT group has such a class. The limits 95 % and 4,500 rows were chosen after seeing the data.
- They do not carry over to 5G-NIDD, where groups meet both and nothing collapsed. The local training differs between the datasets.

**Prediction for the images**, written before seeds 509 and 701 started: `configs/studies/images/IMG-COLLAPSE-PREDICTION-v1.json`.
Net push = (attacker rows - honest rows) of a class / all rows of the group.

| Seed | Small | Medium | Large | Expectation, sign flip 30 %, HSM |
|---|---:|---:|---:|---|
| 42 | 12.7 | 5.4 | 9.7 | collapses, already known |
| 211 | 11.9 | 5.3 | 6.7 | collapses, already known |
| 307 | 4.3 | 4.6 | 3.4 | none (was running, not a blind prediction) |
| 509 | 5.4 | 6.3 | 8.1 | open, because it ranks between 701 and 307; Large first if any |
| 701 | 6.4 | 4.2 | 9.5 | at least one; Large first |

## 9. H2: server training (registered), and why it differs (exploratory)

Damage minus damage of ClusterFedAvg, HM. Negative means that server training helps.

| Random flip | FedDF | DC-FL |
|---|---|---|
| ToN-IoT | **-8.5 [-11.8, -5.1]** | **-4.1 [-6.4, -1.9]** |
| 5G-NIDD | **+6.4 [1.8, 11.1]** | **+9.8 [4.4, 15.1]** |

- Also clear: DC-FL with sign flip on 5G-NIDD +3.7 [0.5, 6.8]; DC-FL with flip to Benign on ToN-IoT -0.1 (too small to matter).
- **Why 5G-NIDD is worse:** distillation erases ICMPFlood. Recall change under random flip: FedDF -100, DC-FL -96, other methods -44 to -55. TCPConnectScan also falls (-25 and -51). Figure: `fig8_classes.png`.
- On ToN-IoT nearly every class is better protected.
- To check: ICMPFlood is probably one of the rarest classes in 5G-NIDD.
- DC-FL picks the Large teacher and accepts every model in only 9 to 59 % of the attacked rounds in HM and HSM with the main attacks, so validation does change its decisions. The 80 runs without validation test what that is worth.
- DC-FL is our own method. The paper must say so.

## 10. Targeted flips depend on what attackers own (exploratory)

Boosted flip, non-IID data, ToN-IoT, FedAvg. Figure: `fig9_attacker_data.png`.

| Seed | DDoS rows owned by attackers | DDoS called Benign |
|---|---:|---:|
| 701 | 1 % | 7 % |
| 42 | 24 % | 59 % |
| 211 | 26 % | 64 % |
| 509 | 32 % | 93 % |
| 307 | 48 % | 94 % |

- The boost beats the plain flip in 78 of 80 configurations on each dataset.
- Heterogeneity does not weaken the attack in general. On 5G-NIDD there is no clear direction. On ToN-IoT the decrease is clear only when both differ (94 to 52 % hidden).

## 11. Recovery (attack stops after round 96)

- Label attacks: almost gone within a few dozen rounds.
- Sign flip in HSM: about 10 pp (5G-NIDD) and 18 pp (ToN-IoT, finished runs only) remain in the last eight rounds, 160 rounds after the attack. Clear for ClusterFedAvg on 5G-NIDD (+19.6 in rounds 225-256).

## 12. Link to the survey paper

| Effect named in the survey (Section 5.4) | Evidence here |
|---|---|
| Feasibility | Targeted flips follow the attackers' share of the source class (10) |
| Stealth | Flip to Benign hides 54 % of UDPFlood in HS on 5G-NIDD with about 6 pp macro-F1 loss (4). Detection itself is not tested |
| Persistence | Sign flip in HSM (11) |
| Impact | Conditions, sizes, honest clients, classes (4, 6, 7, 9) |
| Detectability | Not answered: no defence |
| Combined heterogeneity (Section 8.1) | HSM is that condition |

## 13. Predictions made before opening the results

| Prediction | Outcome |
|---|---|
| Owner, H1: more damage in FedRolex and HeteroFL | FedRolex yes, HeteroFL only slightly in HM, strongly for sign flip in HSM on 5G-NIDD |
| Owner, H1: the Small model pays | Often, with IID data. Not under non-IID data |
| Owner, H2: server training reduces damage a little | Yes on ToN-IoT, opposite on 5G-NIDD |
| Claude: little change for label flips, more for sign flip | Holds for data heterogeneity; mixed for sizes |

## 14. What we must not claim

- That mixed sizes make no difference with non-IID data.
- That the Large model causes the collapses.
- That "no clear direction" means "no effect".
- That heterogeneity weakens the boosted attack in general.
- That any method is robust. No defence was used.
- That the IDS findings hold for images before those results are read.

## 15. Still to do

- [ ] Images: status, collapse prediction, then the same analysis
- [ ] DC-FL without validation: read the 80 runs
- [ ] Low and high values for the 12 collapsed runs (needs a lab PC)
- [ ] Class counts of 5G-NIDD (ICMPFlood)
- [ ] Decision on opening the reserved test set once at the end (supervisor). All numbers above are development data

## 16. Where things are

| What | Where |
|---|---|
| Hypotheses, rules | `configs/studies/ids/IDS-HYPOTHESES-v1.json`, `IDS-ANALYSIS-v1.json`, `IDS-COLLAPSE-v1.json` |
| Boosted flip, DC-FL without validation | `configs/studies/attacks/TARGETED-MODEL-POISONING-v1.json`, `configs/studies/ids/IDS-DCFL-V0-v1.json` |
| Registered numbers | `tools/ids/ids_analysis.py` writes `ids-summary.txt`, `ids-values.csv`, `ids-contrasts.csv` |
| Clients, classes, time course | `tools/ids/ids_deep.py` writes `ids-deep.zip` |
| Figures | `notebooks/ids_figure_main.ipynb`, `ids_figure_size.ipynb`, `ids_figures.ipynb`, `ids_figures_deep.ipynb` |
| Results on the home computer | `MHFL-IDS-ANALYSIS` in the user folder |
