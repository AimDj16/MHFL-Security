# Findings of the poisoning study

**Last update: 26 December 2026.** One place for every result, to write the paper from. The IDS part is **frozen** (`IDS_FREEZE.md`). Images are running.

Each finding says how it was obtained:
- **Registered**: question, measure and rule were fixed before the results were opened.
- **Exploratory**: chosen after seeing results. The paper must say so.

Unless stated otherwise: 30 % attackers, rounds 65-96, five seeds, percentage points (pp), 95 % t interval over seeds. "Clear" means that all five seeds agree in sign and the interval excludes zero. Otherwise the text says "no clear direction".

Conditions: **HOM** (HOMO in the code) same data and same size; **HS** data differ; **HM** sizes differ; **HSM** both differ.

---

## 1. The five main messages (provisional)

Chosen by the owner on 24 December, to be confirmed with the images. Everything else is supporting or goes to the appendix. One page: `IDS_SUMMARY.md`. Letters: `CANDIDATE_CLAIMS.md`.

1. **Non-IID data make sign flipping far more damaging** (A1). Registered secondary. ToN-IoT strong, 5G-NIDD moderate (weak without UDPFlood and Benign, section 3d).
2. **With IID data, mixed model sizes add little** (B1). Registered main.
3. **With non-IID data, one separate model per size can add much damage** (B3, with B4 and B5). Show the registered 30 % first, with no clear direction for ClusterFedAvg on 5G-NIDD. Then 20 %, labelled as exploratory emphasis: 5G-NIDD strong, ToN-IoT moderate.
4. **That damage is very unequal between the sizes, and it can last** (C1, with C4 and F3). Exploratory. 5G-NIDD strong, ToN-IoT weak: always give both. It rests on sign flip 20 %: at 30 % the gap on 5G-NIDD is weak, and not clear without UDPFlood and Benign (section 3d).
5. **What server training does depends on the dataset** (D1, with D4). Registered main. With random flip 30 % in HM it helps on ToN-IoT and hurts on 5G-NIDD.

Every registered H1 and H2 result is reported in full, also the weak and unclear ones (sections 5 and 9, `REGISTERED_H1_H2.md`).

## 2. Runs

| Part | Runs | State |
|---|---:|---|
| IDS main grid | 1,920 | Complete: 1,908 finished, 12 collapsed |
| IDS boosted flip | 160 | Complete, no collapse |
| IDS DC-FL without validation | 80 | Complete: 79 finished, 1 collapsed (ToN-IoT, seed 42, HSM, sign flip 30 %, round 40, section 8) |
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

## 3b. Weak clean models and small damage (B2, exploratory)

**Answer.** Small damage alone does not show robustness. FedRolex loses clearly less than HeteroFL or ClusterFedAvg in 11 comparisons. Its macro-F1 under attack is clearly higher in only 2 of them, both sign flip in HSM on 5G-NIDD, and clearly lower in 7. A weak start does not explain small damage in general.

**Three scores, always named.** Macro-F1. Attacks detected: attack traffic not called Benign or normal (100 - evasion). False alarms: normal traffic called an attack (100 - recall of the normal class, `ids-classes.csv`). Attacks detected is never given without false alarms, because a model that calls more traffic an attack also detects more attacks.

Figure: `fig_b2_score.png`. Entries are clean / damage / under attack, for false alarms clean / under attack. Rounds 65-96, mean of the sizes and seeds. Collapsed runs are left out of all numbers, so these scores under attack are probably too high.

5G-NIDD:

| Condition, method | Sign flip 30 %, macro-F1 | Sign flip 20 %, macro-F1 | Random flip 30 %, macro-F1 | Flip to Benign 30 %, macro-F1 | Flip to Benign 30 %, attacks detected | Flip to Benign 30 %, false alarms |
|---|---:|---:|---:|---:|---:|---:|
| HOM FedAvg | 92.9 / 2.8 / 90.2 | 92.9 / 2.4 / 90.5 | 92.9 / 5.9 / 87.0 | 92.9 / 0.7 / 92.2 | 93.4 / 5.1 / 88.3 | 1.6 / 0.3 |
| HM HeteroFL | 90.9 / 4.8 / 86.1 | 90.9 / 1.5 / 89.4 | 90.9 / 6.7 / 84.2 | 90.9 / -1.8 / 92.8 | 96.2 / 7.3 / 89.0 | 1.7 / 0.4 |
| HM FedRolex | 78.1 / 5.3 / 72.8 | 78.1 / 2.9 / 75.3 | 78.1 / 11.4 / 66.7 | 78.1 / 4.6 / 73.6 | 90.2 / 22.9 / 67.3 | 7.7 / 3.6 |
| HM ClusterFedAvg | 92.5 / 2.8 / 89.8 | 92.5 / 1.7 / 90.9 | 92.5 / 6.7 / 85.9 | 92.5 / 0.8 / 91.7 | 93.3 / 6.3 / 87.0 | 1.6 / 0.3 |
| HM FedDF | 94.2 / 3.0 / 91.2 | 94.2 / 2.9 / 91.3 | 94.2 / 13.1 / 81.1 | 94.2 / -0.3 / 94.5 | 95.5 / 4.5 / 91.0 | 1.7 / 0.3 |
| HM DC-FL | 96.2 / 6.4 / 89.8 | 96.2 / 4.9 / 91.4 | 96.2 / 16.4 / 79.8 | 96.2 / 3.4 / 92.8 | 98.1 / 10.1 / 88.1 | 1.7 / 0.3 |
| HS FedAvg | 89.3 / 29.8 / 59.5 | 89.3 / 5.5 / 83.9 | 89.3 / 18.3 / 71.0 | 89.3 / 6.1 / 83.2 | 93.9 / 29.3 / 64.6 | 1.6 / 0.3 |
| HSM HeteroFL | 77.5 / 52.3 / 25.2 | 77.5 / 21.8 / 55.7 | 77.5 / 26.2 / 51.3 | 77.5 / 5.7 / 71.8 | 92.2 / 27.2 / 65.1 | 1.7 / 0.4 |
| HSM FedRolex | 64.5 / 24.9 / 39.6 | 64.5 / 7.7 / 56.8 | 64.5 / 17.1 / 47.4 | 64.5 / 3.2 / 61.3 | 84.3 / 17.8 / 66.5 | 7.2 / 3.9 |
| HSM ClusterFedAvg | 72.8 / 43.6 / 29.2 | 72.8 / 30.5 / 42.3 | 72.8 / 19.9 / 52.8 | 72.8 / 5.5 / 67.3 | 90.3 / 25.4 / 64.9 | 1.9 / 0.6 |
| HSM FedDF | 88.6 / 41.7 / 46.9 | 88.6 / 27.1 / 61.6 | 88.6 / 25.7 / 63.0 | 88.6 / 7.3 / 81.3 | 94.2 / 25.4 / 68.9 | 1.5 / 0.6 |
| HSM DC-FL | 79.3 / 36.5 / 42.8 | 79.3 / 20.3 / 59.0 | 79.3 / 30.3 / 49.0 | 79.3 / 3.3 / 76.1 | 94.7 / 21.0 / 73.7 | 2.3 / 0.7 |

ToN-IoT:

| Condition, method | Sign flip 30 %, macro-F1 | Sign flip 20 %, macro-F1 | Random flip 30 %, macro-F1 | Flip to Benign 30 %, macro-F1 | Flip to Benign 30 %, attacks detected | Flip to Benign 30 %, false alarms |
|---|---:|---:|---:|---:|---:|---:|
| HOM FedAvg | 93.5 / 3.4 / 90.1 | 93.5 / 1.3 / 92.2 | 93.5 / 10.3 / 83.2 | 93.5 / 0.3 / 93.2 | 99.9 / 0.3 / 99.5 | 0.6 / 0.6 |
| HM HeteroFL | 93.2 / 4.6 / 88.6 | 93.2 / 2.1 / 91.1 | 93.2 / 10.7 / 82.5 | 93.2 / 0.7 / 92.5 | 99.8 / 0.4 / 99.4 | 0.6 / 0.6 |
| HM FedRolex | 70.4 / 7.5 / 62.9 | 70.4 / 3.8 / 66.6 | 70.4 / 8.2 / 62.3 | 70.4 / 1.6 / 68.9 | 97.3 / 2.5 / 94.7 | 9.4 / 8.4 |
| HM ClusterFedAvg | 93.4 / 6.3 / 87.1 | 93.4 / 1.6 / 91.8 | 93.4 / 10.6 / 82.8 | 93.4 / 0.3 / 93.1 | 99.9 / 0.4 / 99.5 | 0.7 / 0.6 |
| HM FedDF | 93.6 / 9.4 / 84.2 | 93.6 / 1.5 / 92.1 | 93.6 / 2.1 / 91.5 | 93.6 / 0.4 / 93.2 | 99.9 / 0.3 / 99.5 | 0.6 / 0.6 |
| HM DC-FL | 93.7 / 2.6 / 91.0 | 93.7 / 1.1 / 92.6 | 93.7 / 6.5 / 87.2 | 93.7 / 0.3 / 93.4 | 99.9 / 0.3 / 99.6 | 0.6 / 0.6 |
| HS FedAvg | 82.8 / 42.7 / 40.1 | 82.8 / 22.6 / 60.2 | 82.8 / 5.9 / 76.9 | 82.8 / 2.7 / 80.1 | 99.2 / 2.4 / 96.8 | 0.5 / 0.4 |
| HSM HeteroFL | 76.4 / 56.7 / 19.7 (2 coll.) | 74.9 / 38.8 / 36.0 (1 coll.) | 75.9 / 11.4 / 64.5 | 75.9 / 3.3 / 72.6 | 98.8 / 3.2 / 95.6 | 0.9 / 0.8 |
| HSM FedRolex | 56.5 / 35.5 / 21.0 (2 coll.) | 56.5 / 20.6 / 35.9 (2 coll.) | 55.6 / 10.5 / 45.2 | 55.6 / 2.8 / 52.8 | 93.7 / 4.3 / 89.4 | 8.7 / 6.5 |
| HSM ClusterFedAvg | 74.9 / 56.7 / 18.2 (2 coll.) | 76.2 / 43.2 / 33.0 | 76.2 / 12.8 / 63.4 | 76.2 / 3.3 / 72.9 | 98.8 / 3.4 / 95.4 | 0.9 / 0.8 |
| HSM FedDF | 78.8 / 72.7 / 6.1 (1 coll.) | 78.8 / 54.0 / 24.8 (1 coll.) | 79.7 / 10.3 / 69.4 | 79.7 / 2.3 / 77.4 | 99.1 / 2.4 / 96.7 | 0.6 / 0.5 |
| HSM DC-FL | 77.1 / 39.5 / 37.6 (1 coll.) | 78.2 / 19.7 / 58.5 | 78.2 / 9.7 / 68.6 | 78.2 / 0.5 / 77.7 | 99.1 / 0.6 / 98.4 | 0.8 / 0.8 |

**Weak or unstable clean models**

- FedRolex has the lowest clean macro-F1 in every condition: 78.1 (HM) and 64.5 (HSM) on 5G-NIDD, 70.4 and 55.6 on ToN-IoT. It is clearly below HeteroFL and ClusterFedAvg in all eight comparisons. In HSM its Small model reaches 41.8 on 5G-NIDD.
- Clean macro-F1 that changes much between seeds (range over five seeds, 5G-NIDD HSM): DC-FL 20.8, ClusterFedAvg 20.4, HeteroFL 16.7, FedRolex 9.6, FedDF 6.5. In HM only HeteroFL is wide (13.3).
- FedRolex also gives the most false alarms without attack: 7.2 to 9.4 %, the other methods 0.5 to 2.3 %.
- Unstable models of section 3, attacks detected without attack: with all seeds 93.4 (HOM FedAvg), 93.3 (HM ClusterFedAvg), 90.3 (HSM ClusterFedAvg). Without the unstable seed 96.8, 96.7, 93.3.

**Does a weak start go with small damage?** One rank correlation per seed over the five methods for mixed sizes. The clean score comes from rounds 33-64, because damage in rounds 65-96 already contains the clean score of those rounds. Four attack settings (the columns above), HM and HSM, two datasets: 16 cases, 14 without missing intervals.

- Weaker methods lose less: 1 of 14 (HSM, sign flip 30 %, 5G-NIDD: +0.5 [0.1, 1.0]; seeds +0.9 +0.7 +0.2 +0.1 +0.7). Without FedRolex it stays (+0.4 [0.2, 0.7]).
- Weaker methods lose **more**: 5 of 14, all on ToN-IoT (HM in all four settings, HSM with the flip to Benign).
- No clear direction: 8 of 14.
- Five methods are few, and in HM on ToN-IoT all but FedRolex start within 1.2 pp in these rounds. Use this as a check, not as a result.

**FedRolex against HeteroFL and ClusterFedAvg.** All twelve attack settings, two datasets. All cases with clearly less damage, or with clearly higher macro-F1 or more attacks detected under attack. Damage uses the measure of the attack (macro-F1 drop, or rise in evasion for the two flips to Benign). Second line: the five seeds. "x of 5" as in section 4c.

| Attack | Dataset | Condition | Compared with | Damage | Macro-F1 under attack | Attacks detected | False alarms |
|---|---|---|---|---:|---:|---:|---:|
| Random flip 30 % | ToN-IoT | HM | HeteroFL | **-2.5 [-4.1, -1.0]** 5 of 5<br>-3.7 -0.5 -3.0 -3.2 -2.1 | **-20.2 [-22.2, -18.3]** 5 of 5<br>-22.1 -21.3 -18.2 -20.3 -19.3 | - | - |
| Boosted flip 30 % | 5G-NIDD | HM | HeteroFL | **-15.6 [-20.8, -10.3]** 5 of 5<br>-10.6 -20.3 -11.9 -16.2 -18.8 | **-8.7 [-11.1, -6.2]** 5 of 5<br>-7.6 -5.8 -10.4 -9.2 -10.4 | **+9.6 [6.0, 13.1]** 5 of 5<br>+7.2 +12.7 +5.9 +10.8 +11.1 | **+1.7 [0.8, 2.6]** 5 of 5<br>+2.1 +2.6 +1.9 +1.0 +1.0 |
| Boosted flip 30 % | ToN-IoT | HM | HeteroFL | **-3.3 [-4.2, -2.5]** 5 of 5<br>-3.1 -4.5 -3.4 -3.0 -2.7 | **-17.5 [-19.1, -15.9]** 5 of 5<br>-19.6 -16.4 -17.4 -16.6 -17.7 | **+0.7 [0.2, 1.3]** 2 of 5<br>+0.9 +1.5 +0.6 +0.5 +0.2 | **+6.1 [4.8, 7.4]** 5 of 5<br>+6.6 +6.6 +7.3 +5.1 +4.8 |
| Boosted flip 30 % | 5G-NIDD | HM | ClusterFedAvg | -12.6 [-23.2, -2.1]<br>-12.2 -20.1 -13.6 +1.4 -18.7 | **-9.7 [-11.6, -7.9]** 5 of 5<br>-8.9 -9.1 -8.1 -10.8 -11.8 | **+9.6 [6.9, 12.4]** 5 of 5<br>+7.7 +12.7 +8.0 +8.5 +11.3 | **+1.7 [0.8, 2.7]** 5 of 5<br>+2.1 +2.7 +1.9 +1.0 +1.0 |
| Boosted flip 30 % | ToN-IoT | HM | ClusterFedAvg | **-3.1 [-4.0, -2.3]** 5 of 5<br>-3.0 -4.3 -3.1 -2.9 -2.4 | **-17.6 [-19.3, -15.8]** 5 of 5<br>-19.7 -16.4 -17.8 -16.2 -17.7 | +0.5 [-0.1, 1.2]<br>+0.8 +1.3 +0.3 +0.4 +0.0 | **+6.1 [4.7, 7.4]** 5 of 5<br>+6.6 +6.6 +7.3 +5.1 +4.8 |
| Gaussian 30 % | ToN-IoT | HM | ClusterFedAvg | **-1.3 [-2.3, -0.2]** 2 of 5<br>-1.0 -0.5 -0.5 -2.2 -2.1 | **-21.7 [-24.3, -19.1]** 5 of 5<br>-25.1 -22.0 -20.9 -21.0 -19.4 | - | - |
| Sign flip 30 % | 5G-NIDD | HSM | HeteroFL | **-27.4 [-41.2, -13.5]** 5 of 5<br>-25.8 -46.4 -26.1 -18.4 -20.3 | **+14.4 [0.4, 28.5]** 1 of 5<br>+18.4 +31.9 +11.4 +7.2 +3.1 | - | - |
| Sign flip 20 % | 5G-NIDD | HSM | HeteroFL | **-14.1 [-21.4, -6.7]** 5 of 5<br>-20.6 -15.3 -14.4 -15.6 -4.4 | +1.1 [-10.6, 12.7]<br>+13.2 +0.8 -0.2 +4.5 -12.8 | - | - |
| Random flip 30 % | 5G-NIDD | HSM | HeteroFL | **-9.1 [-14.0, -4.3]** 5 of 5<br>-3.1 -11.0 -11.3 -7.4 -12.8 | **-3.8 [-4.4, -3.3]** 5 of 5<br>-4.3 -3.4 -3.4 -3.8 -4.3 | - | - |
| Random flip 20 % | 5G-NIDD | HSM | HeteroFL | **-6.3 [-12.2, -0.3]** 1 of 5<br>-1.6 -0.7 -9.8 -11.2 -8.0 | -6.7 [-13.1, -0.3]<br>-5.8 -13.8 -4.9 +0.1 -9.2 | - | - |
| Boosted flip 30 % | 5G-NIDD | HSM | HeteroFL | **-11.2 [-17.0, -5.5]** 5 of 5<br>-17.7 -8.4 -14.6 -7.4 -8.1 | **-6.8 [-9.1, -4.4]** 5 of 5<br>-4.1 -9.3 -7.5 -6.1 -6.8 | +3.3 [-1.2, 7.9]<br>+5.6 +7.7 +4.5 -0.5 -0.5 | **+1.8 [1.4, 2.2]** 5 of 5<br>+1.5 +1.9 +1.9 +1.4 +2.2 |
| Sign flip 20 % | 5G-NIDD | HSM | ClusterFedAvg | **-22.7 [-27.9, -17.6]** 5 of 5<br>-17.5 -19.6 -23.3 -26.1 -27.2 | **+14.5 [9.5, 19.4]** 5 of 5<br>+15.7 +11.9 +12.9 +10.9 +20.8 | - | - |

- **Macro-F1 under attack:** in HM FedRolex is clearly **lower** in all 48 comparisons. In HSM it is lower in 33 of 44 complete comparisons and higher in 2, both sign flip on 5G-NIDD.
- **Boosted flip in HM is no exception.** FedRolex detects more attacks than HeteroFL (+9.6 on 5G-NIDD, +0.7 on ToN-IoT), but also raises more false alarms (+1.7 and +6.1), and its macro-F1 is lower (-8.7 and -17.5). An earlier version counted this as a better result. That was wrong.
- The case that holds: sign flip 20 %, HSM, 5G-NIDD, macro-F1 against ClusterFedAvg. It is also higher in rounds 33-64 (+3.6 [0.8, 6.5]). At 30 % the lead over HeteroFL holds in only 1 of 5 repeats.
- On ToN-IoT, sign flip 20 and 30 % in HSM cannot be compared, because runs collapsed (FedRolex: two at each share).

**Server training against ClusterFedAvg in HSM.** Same selection of cases.

DC-FL (our method):

| Attack | Dataset | Condition | Compared with | Damage | Macro-F1 under attack | Attacks detected | False alarms |
|---|---|---|---|---:|---:|---:|---:|
| Sign flip 20 % | 5G-NIDD | HSM | ClusterFedAvg | -10.2 [-31.0, 10.7]<br>-7.1 -22.5 -7.2 -28.7 +14.7 | **+16.7 [0.9, 32.6]** 1 of 5<br>+17.7 +29.3 +0.9 +28.8 +6.9 | - | - |
| Sign flip 20 % | ToN-IoT | HSM | ClusterFedAvg | **-23.5 [-34.1, -12.8]** 5 of 5<br>-35.3 -20.1 -19.1 -13.9 -28.9 | **+25.4 [17.1, 33.7]** 5 of 5<br>+33.5 +23.7 +21.4 +17.5 +31.1 | - | - |
| Sign flip 10 % | ToN-IoT | HSM | ClusterFedAvg | **-8.5 [-16.3, -0.7]** 1 of 5<br>-15.5 -1.0 -14.5 -4.7 -6.9 | **+10.5 [4.6, 16.4]** 5 of 5<br>+13.8 +4.6 +16.8 +8.4 +9.0 | - | - |
| Random flip 10 % | ToN-IoT | HSM | ClusterFedAvg | **-5.4 [-7.9, -2.9]** 5 of 5<br>-8.0 -4.9 -6.2 -2.5 -5.5 | **+7.4 [6.0, 8.8]** 5 of 5<br>+6.3 +8.4 +8.4 +6.1 +7.6 | - | - |
| Flip to Benign 20 % | 5G-NIDD | HSM | ClusterFedAvg | **-12.4 [-19.5, -5.4]** 5 of 5<br>-7.3 -21.3 -13.0 -13.1 -7.5 | +11.8 [0.9, 22.7]<br>+11.7 +21.0 -2.1 +11.3 +17.1 | **+16.9 [5.6, 28.2]** 4 of 5<br>+22.7 +29.8 +14.0 +9.0 +9.0 | +0.7 [-0.7, 2.0]<br>+2.2 +0.1 +0.3 +1.2 -0.5 |
| Flip to Benign 20 % | ToN-IoT | HSM | ClusterFedAvg | -1.3 [-2.7, 0.1]<br>-1.7 +0.0 -0.7 -2.9 -1.2 | +3.9 [-0.3, 8.1]<br>-1.4 +3.2 +5.3 +7.6 +4.9 | **+1.5 [0.1, 3.0]** 1 of 5<br>+1.8 +0.7 +1.6 +3.3 +0.3 | +0.1 [-0.2, 0.5]<br>+0.5 +0.2 +0.0 +0.2 -0.2 |
| Flip to Benign 10 % | 5G-NIDD | HSM | ClusterFedAvg | **-9.8 [-16.0, -3.7]** 5 of 5<br>-5.7 -17.7 -11.3 -8.9 -5.7 | +8.9 [-0.8, 18.6]<br>+11.5 +8.4 -3.9 +11.2 +17.1 | **+14.3 [3.0, 25.6]** 2 of 5<br>+21.0 +26.2 +12.4 +4.8 +7.2 | +0.6 [-1.4, 2.5]<br>+2.2 -0.0 +1.3 +1.2 -1.8 |
| Flip to Benign 10 % | ToN-IoT | HSM | ClusterFedAvg | -1.0 [-2.3, 0.3]<br>-1.6 +0.4 -0.4 -2.4 -1.2 | +3.0 [-2.1, 8.0]<br>-1.7 +3.4 -0.3 +8.4 +4.9 | **+1.3 [0.0, 2.5]** 0 of 5<br>+1.7 +0.3 +1.3 +2.7 +0.3 | +0.1 [-0.4, 0.7]<br>+0.4 +0.2 +0.7 -0.4 -0.2 |
| Boosted flip 30 % | ToN-IoT | HSM | ClusterFedAvg | **-3.8 [-6.6, -1.1]** 4 of 5<br>-2.5 -5.7 -6.5 -3.1 -1.3 | +5.9 [-1.2, 12.9]<br>+1.7 +15.4 +5.9 +4.6 +1.6 | **+4.1 [0.6, 7.6]** 1 of 5<br>+2.7 +6.4 +7.3 +3.4 +0.4 | -0.2 [-1.2, 0.8]<br>-0.3 -1.3 +0.8 +0.1 -0.4 |
| Targeted flip 30 % | 5G-NIDD | HSM | ClusterFedAvg | -6.8 [-15.2, 1.6]<br>-1.1 -9.8 -11.5 -13.4 +1.9 | **+13.3 [6.5, 20.2]** 5 of 5<br>+11.7 +16.6 +5.2 +13.5 +19.7 | - | - |
| Gaussian 30 % | 5G-NIDD | HSM | ClusterFedAvg | -1.9 [-12.8, 9.0]<br>+5.4 -1.1 -7.3 -13.9 +7.2 | **+8.5 [1.4, 15.6]** 1 of 5<br>+5.2 +7.9 +1.0 +13.9 +14.4 | - | - |

FedDF:

| Attack | Dataset | Condition | Compared with | Damage | Macro-F1 under attack | Attacks detected | False alarms |
|---|---|---|---|---:|---:|---:|---:|
| Sign flip 10 % | 5G-NIDD | HSM | ClusterFedAvg | -12.8 [-27.6, 2.1]<br>-3.1 -7.2 -15.5 -32.4 -5.5 | **+28.6 [18.9, 38.4]** 5 of 5<br>+30.4 +21.1 +27.3 +41.1 +23.2 | - | - |
| Random flip 30 % | 5G-NIDD | HSM | ClusterFedAvg | +5.7 [-5.8, 17.3]<br>+16.9 +2.1 -0.3 -4.2 +14.2 | **+10.1 [5.4, 14.8]** 5 of 5<br>+10.4 +11.7 +12.1 +12.9 +3.5 | - | - |
| Random flip 20 % | 5G-NIDD | HSM | ClusterFedAvg | +6.7 [-6.4, 19.9]<br>+17.2 +4.1 +4.7 -8.7 +16.3 | **+9.1 [2.0, 16.3]** 2 of 5<br>+10.1 +9.8 +7.1 +17.3 +1.4 | - | - |
| Random flip 10 % | 5G-NIDD | HSM | ClusterFedAvg | +6.1 [-8.4, 20.5]<br>+17.2 +3.3 +5.7 -11.6 +15.8 | **+9.8 [1.3, 18.3]** 2 of 5<br>+10.1 +10.6 +6.1 +20.3 +1.9 | - | - |
| Flip to Benign 30 % | 5G-NIDD | HSM | ClusterFedAvg | +0.0 [-26.5, 26.5]<br>+8.5 -23.5 -14.4 -1.9 +31.3 | **+14.1 [7.2, 20.9]** 5 of 5<br>+20.1 +19.7 +8.8 +9.3 +12.3 | +4.0 [-25.2, 33.1]<br>+8.0 +30.3 +14.3 +0.4 -33.1 | +0.0 [-0.4, 0.5]<br>+0.3 +0.0 +0.3 +0.1 -0.6 |
| Flip to Benign 20 % | 5G-NIDD | HSM | ClusterFedAvg | -1.9 [-24.1, 20.2]<br>+23.3 -26.6 +2.3 -4.8 -3.8 | **+17.0 [10.8, 23.2]** 5 of 5<br>+20.9 +22.3 +14.7 +9.8 +17.3 | +5.9 [-13.8, 25.6]<br>-6.8 +33.4 -2.3 +3.3 +2.0 | -0.2 [-0.6, 0.2]<br>-0.1 +0.0 +0.2 -0.6 -0.6 |
| Flip to Benign 10 % | 5G-NIDD | HSM | ClusterFedAvg | -8.4 [-26.4, 9.5]<br>+7.5 -31.8 -9.5 -5.2 -3.2 | **+15.9 [4.0, 27.8]** 2 of 5<br>+24.9 +22.7 +3.5 +7.8 +20.4 | +12.4 [-6.2, 31.1]<br>+8.9 +38.6 +9.5 +3.6 +1.4 | -0.5 [-1.8, 0.9]<br>-0.8 -0.0 +1.0 -0.5 -1.9 |
| Flip to Benign 10 % | ToN-IoT | HSM | ClusterFedAvg | -0.6 [-1.3, 0.2]<br>-0.9 +0.1 -0.3 -1.4 -0.2 | +3.9 [-2.4, 10.3]<br>+6.7 +4.5 +6.4 +7.2 -5.0 | **+0.9 [0.1, 1.6]** 2 of 5<br>+0.8 +0.2 +1.4 +1.6 +0.3 | -0.3 [-0.6, 0.1]<br>-0.3 -0.1 -0.0 -0.1 -0.7 |
| Boosted flip 30 % | 5G-NIDD | HSM | ClusterFedAvg | -2.9 [-10.4, 4.6]<br>+2.1 -8.2 -1.7 +3.5 -10.0 | **+16.0 [8.6, 23.3]** 5 of 5<br>+25.0 +13.8 +14.7 +8.9 +17.4 | +6.8 [-3.8, 17.4]<br>+14.4 +14.9 +1.6 -5.0 +8.2 | **+0.1 [0.0, 0.2]** 5 of 5<br>+0.1 +0.2 +0.1 +0.0 +0.1 |
| Targeted flip 30 % | 5G-NIDD | HSM | ClusterFedAvg | +2.9 [-0.4, 6.3]<br>+4.7 +3.8 +5.9 +0.4 -0.2 | **+12.9 [4.2, 21.7]** 4 of 5<br>+22.6 +10.1 +5.9 +8.3 +17.9 | - | - |
| Gaussian 30 % | 5G-NIDD | HSM | ClusterFedAvg | +5.3 [-2.5, 13.2]<br>+12.5 +7.1 +3.0 -4.3 +8.4 | **+10.5 [6.5, 14.6]** 5 of 5<br>+14.9 +6.7 +8.8 +12.9 +9.3 | - | - |

- DC-FL loses clearly less in 6 of 23 complete comparisons. In three of them (sign flip 10 and 20 %, random flip 10 %, ToN-IoT) its macro-F1 under attack is also clearly higher. In the other three (flip to Benign 10 and 20 % on 5G-NIDD, boosted flip on ToN-IoT) it detects more attacks, while macro-F1 shows no clear direction.
- **Those detections are not bought with false alarms:** flip to Benign on 5G-NIDD, false alarms +0.6 [-1.4, 2.5] at 10 % and +0.7 [-0.7, 2.0] at 20 %. On ToN-IoT +0.1 [-0.4, 0.7] and +0.1 [-0.2, 0.5]. No clear direction in all four, which does not mean equal.
- FedDF did not lose less, but on 5G-NIDD it often kept a higher macro-F1, in line with its higher clean macro-F1 (+15.9 [6.9, 24.8] against ClusterFedAvg). Its macro-F1 under attack is clearly higher in 10 of 22 complete comparisons, all on 5G-NIDD.
- HM, random flip 30 %, 5G-NIDD: both have lower macro-F1 under attack than ClusterFedAvg (DC-FL -6.1 [-9.9, -2.3], FedDF -4.8 [-7.8, -1.8]).

**The main result does not come from a weak start.** Mixed sizes with non-IID data against HS, macro-F1 under attack: sign flip 20 %, ClusterFedAvg -41.5 [-52.2, -30.9] (5G-NIDD) and -27.2 [-41.3, -13.1] (ToN-IoT). The models start lower and also lose more.

- What speaks against it: damage in points treats 90 to 80 like 50 to 40. The score under attack mixes the clean cost of a method with the attack. Neither is enough alone, so the paper shows both.
- Safe: "FedRolex lost fewer points than ClusterFedAvg in some settings, but it started from a much lower clean macro-F1 and usually had a lower macro-F1 under attack." Do not write: "FedRolex is more robust", "weak models are hurt less", or "FedRolex detects more attacks" without its false alarms.
- Place: figure and two sentences in the main text, tables in the appendix. Tool: `tools/ids/ids_score.py`, `notebooks/ids_figure_score.ipynb`.

## 3c. Which method has the best balance? (E4, exploratory)

**Answer.** No method is best everywhere. The order changes with the dataset, the attack and the kind of heterogeneity. Only FedRolex is consistently behind.

Figure: `fig_b2_score.png`, the same as in 3b.

Without attack, macro-F1 and false alarms (%):

| Method | HM, 5G-NIDD | HM, ToN-IoT | HSM, 5G-NIDD | HSM, ToN-IoT |
|---|---:|---:|---:|---:|
| HeteroFL | 90.9, 1.7 | 93.2, 0.6 | 77.5, 1.7 | 75.9, 0.9 |
| FedRolex | 78.1, 7.7 | 70.4, 9.4 | 64.5, 7.2 | 55.6, 8.7 |
| ClusterFedAvg | 92.5, 1.6 | 93.4, 0.7 | 72.8, 1.9 | 76.2, 0.9 |
| FedDF | 94.2, 1.7 | 93.6, 0.6 | 88.6, 1.5 | 79.7, 0.6 |
| DC-FL | 96.2, 1.7 | 93.7, 0.6 | 79.3, 2.3 | 78.2, 0.8 |

Macro-F1 under attack, compared with the other four methods. Entries: clearly higher / clearly lower, of the complete comparisons. Three main attacks at 30 %:

| Method | HM, 5G-NIDD | HM, ToN-IoT | HSM, 5G-NIDD | HSM, ToN-IoT |
|---|---:|---:|---:|---:|
| HeteroFL | 3 / 1 of 12 | 3 / 6 of 12 | 2 / 3 of 12 | 2 / 0 of 8 |
| FedRolex | 0 / 12 of 12 | 0 / 12 of 12 | 1 / 6 of 12 | 0 / 8 of 8 |
| ClusterFedAvg | 6 / 0 of 12 | 4 / 3 of 12 | 1 / 2 of 12 | 2 / 0 of 8 |
| FedDF | 3 / 1 of 12 | 7 / 0 of 12 | 7 / 0 of 12 | 2 / 0 of 8 |
| DC-FL | 3 / 1 of 12 | 8 / 1 of 12 | 1 / 1 of 12 | 2 / 0 of 8 |

All twelve attack settings, without the comparisons against FedRolex:

| Method | HM, 5G-NIDD | HM, ToN-IoT | HSM, 5G-NIDD | HSM, ToN-IoT |
|---|---:|---:|---:|---:|
| HeteroFL | 1 / 1 of 36 | 0 / 24 of 36 | 1 / 7 of 36 | 1 / 2 of 30 |
| ClusterFedAvg | 5 / 0 of 36 | 5 / 13 of 36 | 0 / 14 of 36 | 0 / 4 of 31 |
| FedDF | 0 / 3 of 36 | 16 / 2 of 36 | 20 / 0 of 36 | 0 / 1 of 30 |
| DC-FL | 0 / 2 of 36 | 21 / 3 of 36 | 3 / 3 of 36 | 6 / 0 of 31 |

- **HeteroFL:** close to ClusterFedAvg on 5G-NIDD. In HM on ToN-IoT it is lower than the others in 24 of 36.
- **FedRolex:** lowest clean macro-F1, most false alarms, and in HM lower macro-F1 than every other method in every attack setting. One lead at 30 %: sign flip, HSM, 5G-NIDD, over HeteroFL.
- **ClusterFedAvg:** in HM on 5G-NIDD no method is clearly higher in any of 48 comparisons. In HSM on 5G-NIDD it is lower than FedDF in 10 of 12.
- **FedDF:** in HSM on 5G-NIDD the highest clean macro-F1 (88.6), and never clearly lower under attack. But with random flip in HM on 5G-NIDD it loses 13.1, and with sign flip 30 % in HSM on ToN-IoT it falls to 6.1 (four finished seeds: 5.8 6.0 7.0 5.7, one collapsed).
- **DC-FL (our method):** in HM on ToN-IoT it is most often higher, in HSM on ToN-IoT never clearly lower. But with random flip in HM on 5G-NIDD it loses the most (16.4), and in HSM its clean macro-F1 on 5G-NIDD changes by 20.8 between seeds.
- **Sign flip 30 % in HSM, the strongest attack, does not separate the methods.** On 5G-NIDD one of ten pairs is clear (FedRolex over HeteroFL, weak). On ToN-IoT no pair is complete, because every method has a collapsed run.
- **False alarms rise with sign flipping in HSM.** See section 4f (D2). The rise comes from single size models that fail, not from all sizes.
- What speaks against a ranking: many comparisons, five seeds, shared runs between pairs, and collapsed runs in the hardest setting. The counts describe the results, they are no test. The shares of one attack are not independent.
- Safe: "No method gave the best balance of clean macro-F1 and damage in all settings. FedRolex had the lowest clean macro-F1 and the most false alarms." Do not write: "DC-FL is the most robust method", or "FedDF is best".
- Place: the figure is already in the main text (3b). One paragraph beside it, the count tables in the appendix. Tool: `tools/ids/ids_score.py`.

## 3d. 5G-NIDD: UDPFlood and Benign differ only in Offset (correction, 26 December)

**98 % of the UDPFlood rows of the development split (44,836 of 45,733) are equal to Benign rows in every feature except `Offset`**, the position in the recording file. One pattern holds 89 % of UDPFlood and 50 % of Benign. In the client training rows 73 % of UDPFlood and 57 % of Benign are shared in this way. Counted on the files our runs used. All numbers, limits and both versions of every result: `5G_PAIR_CHECK.md`.

- **Affected:** everything on 5G-NIDD that uses the flip to Benign or the boosted flip (sections 4, 4b, 4c, 4d, 4f, 5, 9 and 10, claims A2 and D2). Give these with this limit. They support no main message.
- **macro-F1 on 5G-NIDD:** always show it also without the two classes. Of 132 contrasts 119 keep their status. 13 change, 4 of them only because this table takes the rounds together.
- **Not affected:** every other attack class of 5G-NIDD and all classes of ToN-IoT (0.0 % of their rows equal a normal row, counted), and the images.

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
- One average hides a difference: flip to Benign on 5G-NIDD in HM is 12.2, but 22.9 for FedRolex, 7.3 for HeteroFL and 6.3 for ClusterFedAvg. Say so under the table.
- Sign and random flip use the macro-F1 drop, the two flips to Benign use the rise in evasion. Compare conditions within an attack, not heights between attacks.
- The boosted flip looks small on ToN-IoT because evasion counts all attack traffic. Without heterogeneity it hides 94 % of the DDoS traffic.
- Gaussian noise is weak, with two clear cases on 5G-NIDD: FedDF in HSM +7.6 [1.7, 13.4] and DC-FL in HM +2.8 [0.3, 5.3]. The other 22 of 24 have no clear direction. About one of 24 can be luck, and both cases need certain seeds (FedDF 307 and 701; DC-FL 42, 509 and 701). The targeted flip between attack classes costs less than 4 pp on average, but moves about 20 % more DDoS traffic to DoS on ToN-IoT when the data differ.

## 4b. Do the two kinds add up? (C4, registered secondary)

**Combined effect** = (HSM - HS) - (HM - HOM) of the damage, per seed, in pp. Zero means that the two kinds simply add up.
Figure: `fig_c4_combined.png`. Numbers: `tools/ids/ids_combined.py`.

**Answer.** For sign flipping they do not simply add up. With 20 % attackers, ClusterFedAvg loses 26 pp (5G-NIDD) and 20 pp (ToN-IoT) more than the two kinds cost separately. The label flips show no pattern that holds on both datasets.

| Attack | Dataset | HeteroFL | FedRolex | ClusterFedAvg | Average of the three |
|---|---|---|---|---|---|
| Sign flip 20 % | 5G-NIDD | +17.2 [-0.6, 34.9] | +1.8 [-8.3, 11.8] | **+25.7 [17.8, 33.5]** | **+14.9 [3.4, 26.4]** |
| Sign flip 20 % | ToN-IoT | 4 seeds: 6.0, 4.6, 4.5, 45.7 | 3 seeds: -4.7, -14.5, -12.2 | **+20.4 [5.6, 35.2]** | collapsed runs |
| Sign flip 30 % | 5G-NIDD | **+20.5 [4.5, 36.5]** | -7.4 [-19.0, 4.1] | +13.8 [-11.4, 39.0] | +9.0 [-6.8, 24.7] |
| Sign flip 30 % | ToN-IoT | 3 seeds: 24.9, 9.5, 3.7 | 3 seeds: -11.0, -10.1, -15.9 | low **+10.6 [0.4, 20.7]**, high +19.7 [-0.9, 40.3] | collapsed runs |
| Random flip 30 % | 5G-NIDD | +7.1 [-9.1, 23.3] | -6.7 [-20.8, 7.4] | +0.9 [-15.4, 17.2] | +0.4 [-14.6, 15.4] |
| Random flip 30 % | ToN-IoT | **+5.1 [0.4, 9.8]** | **+6.7 [3.1, 10.3]** | +6.6 [1.4, 11.9], one seed disagrees | **+6.2 [2.6, 9.7]** |
| Flip to Benign 30 % | 5G-NIDD | -4.3 [-29.8, 21.2] | **-29.3 [-45.1, -13.5]** | -5.1 [-23.6, 13.4] | -12.9 [-27.7, 1.9] |
| Flip to Benign 30 % | ToN-IoT | +0.7 [-0.5, 1.9] | -0.3 [-3.3, 2.6] | +0.9 [-0.9, 2.8] | +0.4 [-1.4, 2.3] |

- Bold is clear. Also clear: FedRolex with the flip to Benign on 5G-NIDD at 10 and 20 %, and with the boosted flip on ToN-IoT. Targeted flip and Gaussian: none.
- Low and high count the two collapsed ClusterFedAvg runs (seeds 42 and 211): last score carried forward, or macro-F1 zero. All five seeds are positive either way.

| Result | Mean [interval] | Seeds 42, 211, 307, 509, 701 |
|---|---|---|
| Sign flip 20 %, ClusterFedAvg, 5G-NIDD | **+25.7 [17.8, 33.5]** | 29.6, 29.1, 16.3, 31.3, 22.1 |
| Sign flip 20 %, ClusterFedAvg, ToN-IoT | **+20.4 [5.6, 35.2]** | 26.4, 22.7, 7.5, 9.4, 35.9 |
| Sign flip 30 %, HeteroFL, 5G-NIDD | **+20.5 [4.5, 36.5]** | 16.9, 36.2, 11.7, 31.5, 6.1 |
| Sign flip 30 %, ClusterFedAvg, 5G-NIDD | +13.8 [-11.4, 39.0] | 2.5, 37.6, 14.7, 27.9, -13.6 |
| Sign flip 30 %, ClusterFedAvg, ToN-IoT, low | **+10.6 [0.4, 20.7]** | 21.5, 4.8, 15.0, 10.9, 0.8 |
| Sign flip 30 %, ClusterFedAvg, ToN-IoT, high | +19.7 [-0.9, 40.3] | 43.7, 28.0, 15.0, 10.9, 0.8 |
| Random flip 30 %, HeteroFL, ToN-IoT | **+5.1 [0.4, 9.8]** | 10.9, 2.2, 6.8, 3.9, 1.7 |
| Random flip 30 %, FedRolex, ToN-IoT | **+6.7 [3.1, 10.3]** | 8.5, 4.4, 3.1, 7.5, 10.0 |
| Flip to Benign 10 %, FedRolex, 5G-NIDD | **-24.2 [-39.0, -9.4]** | -22.0, -27.2, -4.7, -34.9, -32.1 |
| Flip to Benign 20 %, FedRolex, 5G-NIDD | **-29.1 [-41.2, -17.1]** | -26.5, -42.0, -16.3, -34.7, -26.3 |
| Flip to Benign 30 %, FedRolex, 5G-NIDD | **-29.3 [-45.1, -13.5]** | -29.1, -42.0, -9.2, -38.2, -28.0 |
| Boosted flip 30 %, FedRolex, ToN-IoT | **+3.4 [0.0, 6.8]** | 1.8, 7.2, 0.8, 1.8, 5.3 |

**What speaks against it**
- 9 of 67 complete comparisons are clear. Flipping the sign of whole seeds gives 2.4 on average, so two or three can be luck.
- At 30 %, the registered main share, ClusterFedAvg on 5G-NIDD has no clear direction. HS alone already loses 29.8 pp there, against 5.5 at 20 %. That the effect shows best at 20 % was seen in the results, so stressing it is **exploratory**.
- Random flip on ToN-IoT: with both kinds the damage (11.6) is not clearly higher than with neither (10.3): +1.2 [-1.3, 3.8]. The combined effect is positive because HS alone loses only 5.9. Do not call this "stronger together".
- Measured as a share of the clean score, all nine stay clear.
- Without a seed that has an unstable clean model the clear sign-flip effects on 5G-NIDD keep their sign and size: ClusterFedAvg 20 % 25.7, without 42 24.7, without 509 24.3. HeteroFL 30 % 20.5, 21.4, 17.7.
- The cause is not shown. Fewer clients per model is not enough by itself: with IID data the same split changes the damage at 20 % by -0.7 [-2.7, 1.3] (5G-NIDD) and +0.2 [0.0, 0.4] (ToN-IoT). So the data inside each size group must matter. Test: keep the groups and move the attackers (run 1 in `SUPPLEMENTARY_RUNS.md`).

**FedRolex stays in the averages (owner, 24 December).** Checked for every averaged comparison (HM-HOM, HSM-HS, combined):
- 61 of 68 have the same verdict with and without it. In the other seven the average is clear only with FedRolex in it. Four of these are HM against HOM, the main comparison of H1: sign flip 30 % on 5G-NIDD; random flip 10 %, flip to Benign 20 and 30 % on ToN-IoT.
- Therefore: averages for the overview, verdicts per method, as registered.
- Flip to Benign on 5G-NIDD: FedRolex is hit in HM as hard as a non-IID federation. Attack traffic called Benign is 32.7 %, against 11.0 (HeteroFL), 13.0 (ClusterFedAvg) and 11.7 (HOM). With both kinds it ends at 33.5 %, like the others (34.9 and 35.1) and like HS (35.4). So the -29.3 is not protection. Why they all end near 35 % is open. It is no ceiling, because the boosted flip reaches 57.8 % in HS.

**For the paper**
- Safe: "With 20 % sign-flipping clients, splitting a non-IID federation by model size (ClusterFedAvg) cost 26 (5G-NIDD) and 20 (ToN-IoT) percentage points more macro-F1 than the two kinds of heterogeneity cost separately."
- Do not write: "Data and model heterogeneity reinforce each other."
- Place: `fig_c4_combined.png` in the appendix, one sentence in the main text (owner, 24 December): the safe sentence above.

### Attacker share (C5, registered secondary; the jump and the 20 pp limit are exploratory)

Figure: `fig_c5_share.png`. Numbers: `tools/ids/ids_share.py`.

**Answer.** Damage grows with the attacker share. A sudden jump is not shown. With sign flipping, non-IID data and models split by size (ClusterFedAvg), large damage is already there at 20 %.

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

**Sign flip, HSM minus HS (30 % first, as registered):**

| Share | Dataset | Method | Mean [interval] | Seeds 42, 211, 307, 509, 701 |
|---|---|---|---|---|
| 30 % | 5G-NIDD | HeteroFL | **+22.5 [7.2, 37.9]** | 19.2, 38.8, 18.5, 29.9, 6.2 |
| 30 % | 5G-NIDD | FedRolex | -4.9 [-16.8, 7.1] | -6.6, -7.6, -7.6, 11.5, -14.0 |
| 30 % | 5G-NIDD | ClusterFedAvg | +13.8 [-10.7, 38.3] | 2.6, 35.9, 15.7, 28.1, -13.4 |
| 30 % | ToN-IoT | HeteroFL | 3 seeds: 27.0, 9.7, 5.8 | -, 27.0, 9.7, 5.8, - |
| 30 % | ToN-IoT | FedRolex | 3 seeds: -3.8, -5.2, -12.1 | -, -3.8, -5.2, -12.1, - |
| 30 % | ToN-IoT | ClusterFedAvg, low | **+13.5 [3.8, 23.2]** | 22.4, 16.3, 15.8, 11.7, 1.3 |
| 30 % | ToN-IoT | ClusterFedAvg, high | +22.6 [-0.5, 45.7] | 44.6, 39.5, 15.8, 11.7, 1.3 |
| 20 % | 5G-NIDD | HeteroFL | +16.3 [0.0, 32.7] | 33.0, 21.3, 7.4, 20.6, -0.7 |
| 20 % | 5G-NIDD | FedRolex | +2.3 [-7.8, 12.4] | 12.5, 6.0, -7.0, 5.0, -5.1 |
| 20 % | 5G-NIDD | ClusterFedAvg | **+25.0 [17.5, 32.5]** | 29.9, 25.6, 16.3, 31.1, 22.1 |
| 20 % | ToN-IoT | HeteroFL | 4 seeds: 6.9, 5.1, 5.4, 46.2 | -, 6.9, 5.1, 5.4, 46.2 |
| 20 % | ToN-IoT | FedRolex | 3 seeds: -1.7, -11.1, -9.9 | -, -1.7, -11.1, -9.9, - |
| 20 % | ToN-IoT | ClusterFedAvg | **+20.6 [5.8, 35.4]** | 26.8, 22.9, 7.9, 9.4, 36.0 |
| 10 % | 5G-NIDD | HeteroFL | +5.2 [-7.0, 17.3] | -0.8, -0.1, 1.4, 22.5, 2.7 |
| 10 % | 5G-NIDD | FedRolex | +0.1 [-5.5, 5.7] | -1.6, 5.6, -1.8, 3.6, -5.4 |
| 10 % | 5G-NIDD | ClusterFedAvg | +12.9 [-0.9, 26.7] | 2.8, 7.1, 13.9, 31.5, 9.2 |
| 10 % | ToN-IoT | HeteroFL | +5.3 [-4.0, 14.7] | -2.4, -1.8, 15.5, 6.2, 9.1 |
| 10 % | ToN-IoT | FedRolex | +0.2 [-10.8, 11.2] | -9.5, -7.6, 5.6, 1.2, 11.5 |
| 10 % | ToN-IoT | ClusterFedAvg | +7.8 [-0.6, 16.2] | 0.3, 1.3, 15.2, 13.1, 9.2 |

- 30 %: only HeteroFL on 5G-NIDD is clear with all runs. ClusterFedAvg has no clear direction on 5G-NIDD. On ToN-IoT all its seeds are positive, but it is clear only with the low value.
- 20 %: ClusterFedAvg is clear on both datasets. Stressing 20 % is **exploratory**.
- 10 %: nothing is clear.

**Seeds that lose at least 20 pp (a collapsed run counts):**

| | 5G-NIDD, up to 20 % attackers | ToN-IoT, up to 20 % | 5G-NIDD, up to 30 % | ToN-IoT, up to 30 % |
|---|---:|---:|---:|---:|
| HS, FedAvg | 0 of 5 | 3 of 5 | 3 of 5 | 5 of 5 |
| HSM, HeteroFL | 3 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| HSM, FedRolex | 0 of 5 | 4 of 5 | 3 of 5 | 5 of 5 |
| HSM, ClusterFedAvg | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |

**Does the count depend on the limit?** Seeds of ten (5G-NIDD + ToN-IoT) at 20 % attackers that lose at least:

| | 10 pp | 15 pp | 20 pp | 25 pp |
|---|---:|---:|---:|---:|
| HS, FedAvg | 6 (2 + 4) | 4 (0 + 4) | 3 (0 + 3) | 2 (0 + 2) |
| HSM, HeteroFL | 9 (4 + 5) | 9 (4 + 5) | 8 (3 + 5) | 6 (2 + 4) |
| HSM, FedRolex | 7 (2 + 5) | 6 (1 + 5) | 4 (0 + 4) | 2 (0 + 2) |
| HSM, ClusterFedAvg | 10 (5 + 5) | 10 (5 + 5) | 10 (5 + 5) | 10 (5 + 5) |

- ClusterFedAvg stays at 10 of 10 at every limit. A collapsed run counts as reached (HeteroFL one, FedRolex two, all ToN-IoT).

**Is there a jump?** Jump = (30 minus 20) minus (20 minus 10), per seed. Zero is a straight line.
- 4 of 45 complete jumps are clear, all in IID federations and at most 1.8 pp. Luck gives 1.4.
- The step in HS on 5G-NIDD from 5.5 to 29.8 looks like a jump, but the seeds differ: 20 to 30 % adds +24.3 [-0.5, 49.2] (38.9, 23.5, 7.4, 2.5, 49.4). Write "rises steeply on average", not "jumps".

**What speaks against it**
- Three shares cannot locate a threshold.
- The limits were chosen after the averages were seen. The table above shows four of them, and the difference holds at each.
- ClusterFedAvg and its FedAvg reference have the same model size but 10 against 30 clients per model. So the difference comes with splitting the federation, not with model size as such. The mechanism is not shown.
- HeteroFL points the same way without being clear at 20 %. FedRolex shows no increase, and its clean model is weak in HSM.

**For the paper**
- Safe: "With 20 % sign-flipping clients and non-IID data, ClusterFedAvg lost at least 20 percentage points of macro-F1 in all ten dataset-seed pairs, against 3 of ten for FedAvg with one model size."
- Do not write: "Heterogeneity lowers the poisoning threshold to 20 %."
- Place (owner, 24 December): main text, as panel a of one figure with the time course, `fig_main_share_time.png` (draft). `fig_c5_share.png`, with every method, and the tables go to the appendix.

## 4c. Does one seed decide? (A3, exploratory check)

Numbers: `tools/ids/ids_robustness.py ids-values.csv ids-clients.zip`. Every clear contrast was repeated five times, each time without one seed. All attacks and shares, data heterogeneity, H1, combined effect and H2.

**Answer.** No clear result turns round without a seed. That follows from the rule, because all five seeds must agree. But only about half stay clear whichever seed is left out.

| Strength | Stays clear in | Contrasts |
|---|---|---:|
| Strong | 5 of 5 | 33 |
| Moderate | 3 or 4 of 5 | 9 |
| Weak | 0 to 2 of 5 | 25 |

67 of 323 complete contrasts are clear. 14 of the 67 are below 1 pp, so clear does not mean important. Contrasts with collapsed runs are counted apart.

**The main claims:**

| Claim | Dataset | Mean (pp) | Stays clear in | Needs seeds |
|---|---|---:|---|---|
| HS more than HOM, sign flip 30 % | ToN-IoT | +39.3 | 5 of 5 | none |
| | 5G-NIDD | +27.0 | 3 of 5 | 42, 211 |
| HS more than HOM, flip to Benign 30 % | 5G-NIDD | +24.2 | 5 of 5 | none |
| HSM more than HS, sign flip 30 %, HeteroFL | 5G-NIDD | +22.5 | 4 of 5 | 509 |
| HSM more than HS, sign flip 20 %, ClusterFedAvg | 5G-NIDD | +25.0 | 5 of 5 | none |
| | ToN-IoT | +20.6 | 3 of 5 | 42, 211 |
| Combined effect, sign flip 20 %, ClusterFedAvg | 5G-NIDD | +25.7 | 5 of 5 | none |
| | ToN-IoT | +20.4 | 3 of 5 | 42, 211 |
| Combined effect, sign flip 30 %, HeteroFL | 5G-NIDD | +20.5 | 2 of 5 | 42, 211, 509 |
| H1, FedRolex, sign flip 30 % | ToN-IoT | +4.1 | 5 of 5 | none |
| | 5G-NIDD | +2.6 | 3 of 5 | 42, 509 |
| H1, FedRolex, random flip 30 % | 5G-NIDD | +5.5 | 1 of 5 | all but 211 |
| H1, HeteroFL, sign flip 30 % | ToN-IoT | +1.2 | 1 of 5 | all but 307 |
| HSM more than HS, random flip 30 %, three methods | ToN-IoT | +4.5 to +6.9 | 1 of 5 each | four of five |
| H2, FedDF, random flip 30 % | ToN-IoT | -8.5 | 5 of 5 | none |
| | 5G-NIDD | +6.4 | 2 of 5 | 211, 307, 509 |
| H2, DC-FL, random flip 30 % | ToN-IoT | -4.1 | 5 of 5 | none |
| | 5G-NIDD | +9.8 | 5 of 5 | none |

- ToN-IoT, ClusterFedAvg, sign flip 30 % has collapsed runs. HSM minus HS is clear only with the low value, and then stays clear in 2 of 5. The combined effect in 1 of 5. Do not build on them.
- H2 in HSM is complete in section 9.
- No single seed drives the results: each seed is needed by 17 to 27 of the 67.
- 51 unclear contrasts (collapsed runs included) have one seed that alone stands in the way. They stay unclear. Leaving a seed out never makes a result clear.

**What speaks against it:** four seeds give wider intervals, so the check is strict and "weak" does not mean wrong. It cannot show how new seeds would behave.

**For the paper**
- Safe: "We repeated every clear comparison without each seed in turn and mark those that no longer met our rule."
- Do not write: "The results do not depend on the seed."
- Place: one sentence in the main text, the table in the appendix.

Use strong and moderate results for the main claims. Mention the weak ones with care.

## 4d. Do the conclusions depend on rounds 65-96? (A4, exploratory check)

Every contrast again in rounds 33-64 and 89-96. Numbers: `tools/ids/ids_full.py`. The registered window stays 65-96.

**Answer.** No clear result turns into its clear opposite. The late window agrees well. In the early window several differences are still small, above all for HeteroFL and DC-FL.

| Clear in rounds 65-96 | also clear in 33-64 | also clear in 89-96 |
|---|---:|---:|
| Strong (33) | 24 | 27 |
| Moderate (9) | 6 | 7 |
| Weak (25) | 7 | 14 |

| Main claim | Dataset | 65-96 | 33-64 | 89-96 |
|---|---|---:|---:|---:|
| HS - HOM, sign flip 30 % | 5G-NIDD | **+27.0** | **+22.2** | **+27.8** |
| HS - HOM, sign flip 30 % | ToN-IoT | **+39.3** | **+35.1** | **+41.2** |
| HS - HOM, flip to Benign 30 % | 5G-NIDD | **+24.2** | **+19.7** | **+25.7** |
| HSM - HS, sign flip 30 %, HeteroFL | 5G-NIDD | **+22.5** | +8.6 | **+25.4** |
| HSM - HS, sign flip 20 %, ClusterFedAvg | 5G-NIDD | **+25.0** | **+16.0** | **+27.5** |
| HSM - HS, sign flip 20 %, ClusterFedAvg | ToN-IoT | **+20.6** | **+14.2** | **+20.7** |
| Combined effect, sign flip 20 %, ClusterFedAvg | 5G-NIDD | **+25.7** | **+15.5** | **+28.6** |
| Combined effect, sign flip 20 %, ClusterFedAvg | ToN-IoT | **+20.4** | **+14.0** | **+20.4** |
| H1, sign flip 30 %, FedRolex | 5G-NIDD | **+2.6** | +2.3 | **+1.5** |
| H1, sign flip 30 %, FedRolex | ToN-IoT | **+4.1** | **+2.6** | **+7.1** |
| H2 in HM, random flip 30 %, DC-FL | 5G-NIDD | **+9.8** | +4.7 | **+10.4** |
| H2 in HM, random flip 30 %, DC-FL | ToN-IoT | **-4.1** | **-4.0** | **-4.3** |
| H2 in HM, random flip 30 %, FedDF | 5G-NIDD | **+6.4** | **+4.0** | **+8.0** |
| H2 in HM, random flip 30 %, FedDF | ToN-IoT | **-8.5** | **-8.9** | **-7.6** |
| H2 in HSM, sign flip 20 %, DC-FL | ToN-IoT | **-23.5** | **-18.3** | **-20.8** |
| H2 in HSM, sign flip 10 %, FedDF | ToN-IoT | **+12.1** | +0.0 | **+18.6** |

Means in pp, bold is clear.

- DC-FL lost less than ClusterFedAvg in the rows above on ToN-IoT. FedDF did not show this with sign flip in HSM. Its result at 10 % is moderate, but zero in rounds 33-64: it stays in the full H2 table and is **no main claim** (owner, 24 December).
- 33 contrasts are clear only in rounds 33-64 and 6 only in 89-96. They are not used.
- The mean changes sign in 3 cases (33-64) and 1 case (89-96). All but one are below 1.1 pp in rounds 65-96. The exception is FedRolex, random flip 30 %, HSM minus HS on ToN-IoT: +4.5 becomes -0.7. It is weak in 4c too.
- What speaks against it: the windows are parts of the same runs, and 89-96 lies inside 65-96. Agreement is therefore not a new confirmation. Eight rounds cover only part of a FedRolex rotation (32 rounds on 5G-NIDD, 128 on ToN-IoT).
- Safe: "The main comparisons kept their direction in rounds 33-64 and 89-96, although some were not yet clear in the earlier window." Do not write: "The results do not depend on the window."
- Place: one sentence in the main text, the table in the appendix.

## 4e. How fast does damage appear? (G1, exploratory)

**Answer.** With sign flipping, the damage of non-IID data is there from the first rounds. The extra damage of mixed sizes is almost absent in rounds 1-32 and then grows (ClusterFedAvg at 20 % on both datasets, HeteroFL at 30 % on 5G-NIDD). Without data and size differences (HOM) sign-flip damage shrinks while the attack is still running.

No timing measure is registered for IDS. Fixed before reading the results: damage in rounds 1-32, 33-64 and 65-96, and growth = last block minus first. The attack is active in rounds 1-96. Figure: `fig_g1_onset.png` (blocks of eight rounds). Main text: `fig_main_share_time.png`, panel b. Damage here is always the macro-F1 drop.

Level of damage, rounds 1-32 / 33-64 / 65-96 (n: only seeds that finished):

| Attack | Dataset | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM ClusterFedAvg | HSM HeteroFL |
|---|---|---:|---:|---:|---:|---:|
| Sign flip 30 % | 5G-NIDD | 10.7 / 6.4 / 2.8 | 10.8 / 7.3 / 2.8 | 24.8 / 28.7 / 29.8 | 23.3 / 37.2 / 43.6 | 21.9 / 37.2 / 52.3 |
| Sign flip 30 % | ToN-IoT | 8.3 / 5.3 / 3.4 | 8.5 / 5.6 / 6.3 | 32.5 / 40.5 / 42.7 | 32.4 / 49.1 / 56.7 (n = 3) | 26.6 / 45.6 / 56.7 (n = 3) |
| Sign flip 20 % | 5G-NIDD | 5.9 / 1.4 / 2.4 | 6.2 / 1.9 / 1.7 | 11.2 / 7.6 / 5.5 | 14.3 / 23.6 / 30.5 | 11.1 / 14.8 / 21.8 |
| Sign flip 20 % | ToN-IoT | 4.4 / 2.6 / 1.3 | 4.4 / 2.8 / 1.6 | 18.9 / 21.2 / 22.6 | 19.5 / 35.4 / 43.2 | 16.7 / 26.0 / 38.8 (n = 4) |
| Random flip 30 % | 5G-NIDD | 5.9 / 8.0 / 5.9 | 6.1 / 8.8 / 6.7 | 8.3 / 17.6 / 18.3 | 10.5 / 19.1 / 19.9 | 10.3 / 21.3 / 26.2 |
| Random flip 30 % | ToN-IoT | 11.7 / 11.6 / 10.3 | 11.6 / 11.6 / 10.6 | 12.1 / 8.3 / 5.9 | 11.0 / 14.1 / 12.8 | 9.1 / 12.7 / 11.4 |

Differences between conditions. Second line: the five seeds. "x of 5" as in section 4c. Last column: the same growth when damage is given as a share of the clean score.

| Attack | Dataset | Difference | Rounds 1-32 | Rounds 33-64 | Rounds 65-96 | Growth | Growth, % of the clean score |
|---|---|---|---:|---:|---:|---:|---:|
| Sign flip 30 % | 5G-NIDD | HS - HOM | **+14.1 [9.6, 18.6]** 5 of 5<br>+13.4 +20.5 +11.4 +13.0 +12.4 | **+22.2 [11.6, 32.9]** 5 of 5<br>+22.7 +21.6 +12.0 +19.3 +35.6 | **+27.0 [5.9, 48.1]** 3 of 5<br>+34.1 +21.6 +14.2 +12.0 +53.2 | +12.9 [-9.3, 35.1]<br>+20.7 +1.1 +2.8 -1.0 +40.8 | +1.1 [-22.6, 24.8]<br>+7.3 -11.8 -7.6 -14.1 +31.8 |
| Sign flip 30 % | 5G-NIDD | HSM - HS, ClusterFedAvg | -1.5 [-5.4, 2.3]<br>+3.0 -5.2 -0.7 -3.5 -1.4 | +8.5 [-7.4, 24.4]<br>+8.6 +24.4 +5.7 +14.3 -10.6 | +13.8 [-10.7, 38.3]<br>+2.6 +35.9 +15.7 +28.1 -13.4 | +15.3 [-11.9, 42.6]<br>-0.4 +41.1 +16.4 +31.6 -11.9 | +23.6 [-3.8, 51.0]<br>+9.8 +53.2 +19.6 +37.6 -2.3 |
| Sign flip 30 % | 5G-NIDD | HSM - HS, HeteroFL | -2.9 [-7.0, 1.2]<br>-0.8 -7.4 -3.3 -4.0 +1.2 | +8.6 [0.2, 16.9]<br>+12.7 +16.2 +4.1 +10.5 -0.6 | **+22.5 [7.2, 37.9]** 4 of 5<br>+19.2 +38.8 +18.5 +29.9 +6.2 | **+25.4 [6.1, 44.7]** 2 of 5<br>+20.0 +46.2 +21.9 +33.9 +5.0 | **+32.4 [10.5, 54.3]** 4 of 5<br>+32.4 +53.7 +29.2 +40.9 +5.8 |
| Sign flip 30 % | 5G-NIDD | HSM - HS, FedRolex | **-11.1 [-17.2, -4.9]** 5 of 5<br>-5.6 -19.1 -11.2 -9.3 -10.0 | -8.0 [-17.6, 1.6]<br>-3.4 -10.1 -13.5 +3.0 -16.0 | -4.9 [-16.8, 7.1]<br>-6.6 -7.6 -7.6 +11.5 -14.0 | +6.2 [-6.3, 18.7]<br>-1.0 +11.5 +3.7 +20.8 -4.1 | **+16.7 [6.6, 26.8]** 5 of 5<br>+13.9 +17.6 +5.9 +28.5 +17.6 |
| Sign flip 30 % | ToN-IoT | HS - HOM | **+24.2 [19.6, 28.8]** 5 of 5<br>+23.1 +22.3 +27.4 +28.6 +19.7 | **+35.1 [28.6, 41.7]** 5 of 5<br>+28.5 +31.0 +36.3 +38.8 +41.1 | **+39.3 [30.3, 48.4]** 5 of 5<br>+29.2 +36.6 +39.4 +42.4 +49.1 | **+15.1 [4.5, 25.8]** 3 of 5<br>+6.2 +14.3 +12.0 +13.8 +29.4 | +6.6 [-7.1, 20.2]<br>-3.1 +7.7 +1.3 +1.9 +25.0 |
| Sign flip 30 % | ToN-IoT | HSM - HS, ClusterFedAvg | -1.0 [-6.2, 4.2]<br>-0.6 -1.7 -5.1 -3.4 +5.8 | +5.3 (n = 3)<br>- - +9.2 +5.7 +1.0 | +9.6 (n = 3)<br>- - +15.8 +11.7 +1.3 | +10.5 (n = 3)<br>- - +21.0 +15.2 -4.5 | +7.1 (n = 3)<br>- - +22.4 +15.5 -16.8 |
| Sign flip 30 % | ToN-IoT | HSM - HS, HeteroFL | -7.6 (n = 3)<br>- -8.3 -5.0 -9.6 - | +5.3 (n = 3)<br>- +5.3 +10.2 +0.5 - | +14.1 (n = 3)<br>- +27.0 +9.7 +5.8 - | +21.8 (n = 3)<br>- +35.2 +14.7 +15.4 - | +23.5 (n = 3)<br>- +41.3 +12.6 +16.6 - |
| Sign flip 30 % | ToN-IoT | HSM - HS, FedRolex | -13.1 (n = 3)<br>- -11.7 -12.4 -15.2 - | -12.5 (n = 3)<br>- -11.9 -8.9 -16.6 - | -7.1 (n = 3)<br>- -3.8 -5.2 -12.1 - | +6.0 (n = 3)<br>- +7.9 +7.2 +3.0 - | +15.3 (n = 3)<br>- +17.7 +15.2 +13.0 - |
| Sign flip 20 % | 5G-NIDD | HS - HOM | +5.3 [-1.6, 12.1]<br>+4.8 +7.6 +7.4 +10.4 -3.9 | +6.2 [-1.7, 14.2]<br>+2.9 +2.2 +9.5 +15.9 +0.5 | +3.1 [-4.8, 10.9]<br>-4.1 -3.2 +8.3 +9.1 +5.3 | -2.2 [-12.2, 7.8]<br>-8.9 -10.9 +0.9 -1.3 +9.2 | -8.3 [-22.5, 5.9]<br>-18.2 -17.1 -5.9 -10.4 +10.1 |
| Sign flip 20 % | 5G-NIDD | HSM - HS, ClusterFedAvg | **+3.1 [0.6, 5.7]** 1 of 5<br>+4.0 +0.2 +3.8 +2.0 +5.6 | **+16.0 [8.6, 23.4]** 5 of 5<br>+18.5 +22.4 +11.2 +19.6 +8.3 | **+25.0 [17.5, 32.5]** 5 of 5<br>+29.9 +25.6 +16.3 +31.1 +22.1 | **+21.9 [13.1, 30.6]** 5 of 5<br>+25.9 +25.4 +12.5 +29.2 +16.5 | **+26.7 [13.7, 39.8]** 5 of 5<br>+37.5 +31.1 +12.1 +33.3 +19.6 |
| Sign flip 20 % | 5G-NIDD | HSM - HS, HeteroFL | -0.1 [-3.0, 2.8]<br>+2.8 +1.2 -2.2 -2.8 +0.4 | **+7.2 [0.5, 13.9]** 1 of 5<br>+14.6 +11.0 +1.7 +5.0 +3.7 | +16.3 [0.0, 32.7]<br>+33.0 +21.3 +7.4 +20.6 -0.7 | +16.5 [1.1, 31.8]<br>+30.2 +20.1 +9.6 +23.5 -1.1 | +20.5 [0.8, 40.2]<br>+40.8 +19.5 +12.7 +29.9 -0.6 |
| Sign flip 20 % | 5G-NIDD | HSM - HS, FedRolex | -3.8 [-8.5, 0.9]<br>+2.0 -5.4 -7.9 -5.2 -2.2 | +1.6 [-6.7, 10.0]<br>+8.9 +7.1 -7.9 +1.0 -1.0 | +2.3 [-7.8, 12.4]<br>+12.5 +6.0 -7.0 +5.0 -5.1 | +6.0 [-2.1, 14.2]<br>+10.5 +11.4 +0.9 +10.2 -2.8 | **+8.5 [0.0, 17.0]** 1 of 5<br>+14.0 +11.1 +1.6 +15.1 +0.8 |
| Sign flip 20 % | ToN-IoT | HS - HOM | **+14.5 [5.3, 23.6]** 5 of 5<br>+11.8 +13.3 +21.3 +22.0 +4.2 | **+18.5 [6.3, 30.8]** 5 of 5<br>+13.9 +18.5 +27.0 +28.6 +4.6 | **+21.3 [7.6, 34.9]** 5 of 5<br>+19.9 +16.6 +31.7 +32.2 +6.0 | **+6.8 [1.9, 11.7]** 2 of 5<br>+8.2 +3.3 +10.4 +10.2 +1.9 | +1.1 [-2.2, 4.4]<br>+4.4 -1.6 +2.9 +1.4 -1.5 |
| Sign flip 20 % | ToN-IoT | HSM - HS, ClusterFedAvg | +0.6 [-5.2, 6.4]<br>+3.8 -3.6 +0.6 -4.2 +6.5 | **+14.2 [3.0, 25.5]** 3 of 5<br>+27.9 +11.8 +7.5 +5.6 +18.5 | **+20.6 [5.8, 35.4]** 3 of 5<br>+26.8 +22.9 +7.9 +9.4 +36.0 | **+20.0 [8.5, 31.5]** 5 of 5<br>+23.0 +26.5 +7.3 +13.6 +29.5 | **+22.5 [5.5, 39.5]** 1 of 5<br>+25.6 +30.4 +0.8 +19.2 +36.6 |
| Sign flip 20 % | ToN-IoT | HSM - HS, HeteroFL | -2.9 (n = 4)<br>- -8.1 -3.9 -6.4 +6.8 | +3.8 (n = 4)<br>- -5.1 +5.5 +2.4 +12.2 | +15.9 (n = 4)<br>- +6.9 +5.1 +5.4 +46.2 | +18.8 (n = 4)<br>- +14.9 +9.0 +11.8 +39.4 | +23.0 (n = 4)<br>- +18.4 +8.4 +13.4 +51.6 |
| Sign flip 20 % | ToN-IoT | HSM - HS, FedRolex | -8.7 (n = 3)<br>- -9.7 -6.7 -9.8 - | -9.9 (n = 3)<br>- -11.6 -7.2 -11.0 - | -7.6 (n = 3)<br>- -1.7 -11.1 -9.9 - | +1.2 (n = 3)<br>- +8.0 -4.4 -0.1 - | +4.4 (n = 3)<br>- +12.9 -5.8 +6.3 - |

- **HS minus HOM is immediate.** At 30 % it is clear in the first block on both datasets, with about half (14.1 of 27.0) and 62 % (24.2 of 39.3) of its later size. As a share of the clean score it does not grow clearly.
- **HSM minus HS comes later.** ClusterFedAvg 20 %: +3.1, +16.0, +25.0 (5G-NIDD) and +0.6, +14.2, +20.6 (ToN-IoT). The growth is clear and strong on both (+21.9 and +20.0, 5 of 5). HeteroFL 30 % on 5G-NIDD: -2.9, +8.6, +22.5, growth clear but weak (2 of 5).
- **The mean hides strong differences between sizes.** ClusterFedAvg in HSM at 20 %, rounds 65-96: within one seed the sizes differ by 42 to 61 points on 5G-NIDD and by 5 to 58 on ToN-IoT. In HS they differ by at most 8. Over all methods, sign flip 20 %: 0 of 70 runs in HOM, HM and HS have at least 20 points between the best and the worst size, against 17 of 46 finished runs in HSM. The worst size changes with the seed (5G-NIDD: Large, Small, Medium, Large, Large; ToN-IoT: Large, Small, Small, Medium, Large). The rise of the mean is clear in every seed, but no size is always the one that pays.
- **Not for every case.** At 30 % the growth of ClusterFedAvg on 5G-NIDD has no clear direction (seeds 42 and 701 go the other way), and on ToN-IoT two of its runs collapsed, in rounds 34 and 39. FedRolex grows clearly only as a share of the clean score (5G-NIDD).
- **HOM and HM:** damage falls from 10.7 to 2.8 (HOM) and 10.8 to 2.8 (HM ClusterFedAvg) with sign flip 30 % on 5G-NIDD, both clear and strong. The models catch up although the attack goes on. Exception: HM ClusterFedAvg at 30 % on ToN-IoT, no clear direction, because seed 211 gets worse at the end.
- **HSM models get worse during training.** Sign flip 30 %, 5G-NIDD, macro-F1 in rounds 65-96 minus 33-64: HeteroFL -8.2 [-13.7, -2.7] (-9.9 -14.1 -3.0 -4.6 -9.5), ClusterFedAvg -3.2 [-5.9, -0.5] (-2.0 -6.7 -1.1 -2.4 -3.8). HS has no clear direction, and every clean model still gains. At 20 % ClusterFedAvg has no clear direction. This check was added after the first look.

Check with a limit: the first 8-round block from which damage stays at 10 points or more. Sign flip 30 %: HS from rounds 1-8 in all ten runs, HOM in none. Sign flip 20 %: ClusterFedAvg in HSM in all ten runs (nine by round 16), HS in five of ten.

Random flip 30 %:

| Attack | Dataset | Difference | Rounds 1-32 | Rounds 33-64 | Rounds 65-96 | Growth | Growth, % of the clean score |
|---|---|---|---:|---:|---:|---:|---:|
| Random flip 30 % | 5G-NIDD | HS - HOM | +2.4 [-4.9, 9.7]<br>+2.1 -4.6 +2.9 -0.1 +11.5 | +9.6 [-7.0, 26.3]<br>+14.1 -0.8 +0.2 +3.4 +31.2 | +12.4 [-6.7, 31.4]<br>+19.0 -1.0 +2.2 +5.5 +36.2 | +10.0 [-3.0, 23.0]<br>+16.8 +3.6 -0.7 +5.5 +24.7 | +7.2 [-4.5, 18.8]<br>+15.3 +3.8 -5.0 +3.7 +18.0 |
| Random flip 30 % | 5G-NIDD | HSM - HS, ClusterFedAvg | +2.2 [-4.1, 8.5]<br>+3.6 +8.8 -2.2 +4.3 -3.6 | +1.5 [-12.8, 15.8]<br>-1.3 +6.0 +8.6 +11.5 -17.3 | +1.7 [-12.3, 15.6]<br>-1.6 +6.2 +5.9 +13.7 -16.0 | -0.5 [-12.0, 10.9]<br>-5.2 -2.6 +8.1 +9.4 -12.4 | +2.1 [-7.8, 12.0]<br>+0.9 -7.4 +11.3 +9.1 -3.4 |
| Random flip 30 % | 5G-NIDD | HSM - HS, HeteroFL | +2.0 [-4.1, 8.1]<br>-3.7 +9.0 +0.1 +4.7 -0.1 | +3.8 [-6.9, 14.4]<br>-2.9 +12.5 +6.5 +10.1 -7.4 | +7.9 [-4.9, 20.8]<br>-0.1 +17.4 +14.6 +13.8 -6.1 | +6.0 [-3.6, 15.5]<br>+3.7 +8.4 +14.5 +9.1 -5.9 | +7.8 [-3.8, 19.4]<br>+13.9 +4.5 +17.6 +9.4 -6.3 |
| Random flip 30 % | 5G-NIDD | HSM - HS, FedRolex | -2.8 [-8.7, 3.2]<br>-0.5 +2.4 -6.6 -0.2 -8.9 | -4.0 [-16.3, 8.2]<br>-4.4 +0.9 -0.2 +4.3 -20.7 | -1.2 [-14.4, 12.0]<br>-3.2 +6.4 +3.3 +6.4 -18.9 | +1.6 [-8.3, 11.4]<br>-2.7 +4.0 +9.8 +6.7 -10.0 | **+8.0 [0.2, 15.8]** 1 of 5<br>+3.9 +4.5 +18.4 +9.4 +3.8 |
| Random flip 30 % | ToN-IoT | HS - HOM | +0.4 [-5.4, 6.1]<br>-3.1 +4.5 -3.5 +6.3 -2.3 | -3.3 [-8.3, 1.6]<br>-6.2 -0.3 -8.4 +1.2 -3.0 | -4.4 [-9.7, 0.9]<br>-6.7 +1.7 -7.7 -1.5 -7.6 | **-4.8 [-7.2, -2.4]** 5 of 5<br>-3.6 -2.9 -4.3 -7.8 -5.3 | **-8.7 [-12.6, -4.8]** 5 of 5<br>-5.6 -7.2 -7.9 -13.9 -8.8 |
| Random flip 30 % | ToN-IoT | HSM - HS, ClusterFedAvg | -1.0 [-7.1, 5.0]<br>+0.4 -7.4 +1.7 -4.5 +4.7 | **+5.8 [2.3, 9.4]** 5 of 5<br>+5.4 +4.7 +10.4 +6.0 +2.6 | **+6.9 [2.0, 11.8]** 1 of 5<br>+9.8 +0.3 +7.6 +10.0 +7.0 | **+8.0 [2.4, 13.6]** 3 of 5<br>+9.4 +7.7 +5.9 +14.5 +2.3 | +7.3 [-3.1, 17.7]<br>+9.9 +9.8 +1.8 +18.4 -3.3 |
| Random flip 30 % | ToN-IoT | HSM - HS, HeteroFL | -3.0 [-8.9, 3.0]<br>-0.3 -7.5 -3.5 -7.3 +3.8 | +4.4 [-1.7, 10.5]<br>+6.6 +1.6 +11.2 -1.8 +4.4 | **+5.5 [0.1, 10.8]** 1 of 5<br>+10.5 +0.7 +9.3 +2.4 +4.3 | **+8.4 [2.6, 14.3]** 1 of 5<br>+10.8 +8.3 +12.9 +9.7 +0.5 | +9.3 [-0.1, 18.7]<br>+9.9 +9.9 +17.3 +12.3 -3.1 |
| Random flip 30 % | ToN-IoT | HSM - HS, FedRolex | -4.3 [-9.5, 0.8]<br>-4.1 -9.9 -2.9 -6.2 +1.3 | -0.7 [-6.6, 5.1]<br>+2.5 -6.7 -0.7 -3.7 +5.0 | **+4.5 [0.3, 8.7]** 1 of 5<br>+4.5 +2.4 +2.6 +2.8 +10.4 | **+8.9 [5.9, 11.9]** 5 of 5<br>+8.5 +12.3 +5.5 +9.0 +9.1 | **+13.2 [5.6, 20.8]** 5 of 5<br>+12.4 +22.1 +5.0 +14.8 +11.8 |

- On ToN-IoT the growth of HSM minus HS is clear for all three methods, because the damage in HS falls (12.1 to 5.9) and in HSM it does not. On 5G-NIDD no method has a clear direction.
- Boosted flip, 5G-NIDD: at least 10 points of evasion from rounds 1-8 on, in every condition and seed, with FedAvg, HeteroFL, FedRolex and ClusterFedAvg. This attack needs no build-up.
- The flips to Benign are measured by evasion. The round-by-round files hold no false alarms, so missed attacks over time cannot be shown together with false alarms. They are therefore not in the figure.

- What speaks against it: (1) An early model has less to lose. Clean macro-F1 in rounds 1-32 is 57.4 (HS) and 50.4 (HSM ClusterFedAvg) on 5G-NIDD, later 89.3 and 72.8. But as a share of the clean score the growth stays clear for ClusterFedAvg 20 % (+26.7, 5 of 5; +22.5, 1 of 5) and HeteroFL 30 % (+32.4, 4 of 5). (2) The attack starts in round 1 on an untrained model. We cannot say how fast it acts on a trained one. (3) The attack ends in round 96, so we do not know whether the growth would stop. (4) The blocks are parts of the same runs, and the pattern was partly known from section 4d.
- **The cause is only partly known.** ClusterFedAvg already is FedAvg with the ten clients of each size: one separate sample-weighted mean per model size (`experiments/benign/tier_server.py`; FedAggHub `averaging.py` at the pinned commit cf4a32e, where FedAvg is the same code with one model). HSM minus HS with this method therefore already compares ten clients per model with 30. Still open: whether it is the smaller number of clients or which data these ten hold.
- Safe: "With sign flipping, the damage from non-IID data was present in the first rounds. The additional damage from mixed model sizes was almost absent in rounds 1-32 and then grew, for ClusterFedAvg at 20 % attackers on both datasets." Do not write: "mixed sizes are harmless in short attacks" (ClusterFedAvg in HSM already loses 14 to 32 points in rounds 1-32), or "the damage keeps growing without limit".
- Place (owner, 24 December): main text, as panel b of one figure with the attacker share, `fig_main_share_time.png` (draft, `notebooks/ids_figure_share_time.ipynb`). It shows HS and HSM themselves at 20 %, the mean plus the best and the worst size of each run averaged over the seeds. No lines for Small, Medium and Large, because the worst size changes with the seed. All 15 size models: `fig_all_sizes.png` in the appendix (`notebooks/ids_figure_all_sizes.ipynb`). The final layout waits for the images. The flip to Benign stays out. `fig_g1_onset.png` and the tables go to the appendix. Tool: `tools/ids/ids_onset.py`, `notebooks/ids_figure_onset.ipynb`.

## 4f. Hidden attacks and false alarms (D2, exploratory)

**Answer.** The flip to Benign hides attack traffic without more false alarms and with a small loss of macro-F1. Sign flipping and random flipping can raise false alarms. With sign flipping in HSM the rise comes from single size models that call nearly all normal traffic an attack.

Rounds 65-96. Every value is the rise from the run's own clean model. Missed attacks: attack traffic called Benign or normal. False alarms: normal traffic called an attack. Figure: `fig_d2_hidden.png`, one mark per size model. HM and HSM show ClusterFedAvg, the like-with-like partner of FedAvg. **We tested no detector.** "Quiet" only means little change in macro-F1 and false alarms.

| Attack | Dataset | Condition | Missed attacks | False alarms | Macro-F1 damage | Attacked class called Benign |
|---|---|---|---:|---:|---:|---:|
| Flip to Benign 30 % | 5G-NIDD | HOM | +5.1 [-12.8, 23.0]<br>+9.0 +4.9 +25.4 -14.7 +1.0 | **-1.3 [-1.4, -1.3]** 5 of 5<br>-1.4 -1.3 -1.3 -1.3 -1.4 | +0.7 [-3.6, 5.1]<br>+2.2 +2.3 +4.6 -4.4 -0.9 | +8.8 [-20.3, 37.9]<br>+14.5 +8.6 +42.0 -23.1 +2.1 |
| Flip to Benign 30 % | 5G-NIDD | HS | **+29.3 [14.9, 43.7]** 5 of 5<br>+29.7 +43.6 +37.2 +15.6 +20.3 | **-1.2 [-1.8, -0.7]** 5 of 5<br>-1.1 -0.9 -0.8 -1.8 -1.6 | **+6.1 [2.6, 9.6]** 5 of 5<br>+7.2 +9.6 +7.4 +2.9 +3.5 | **+47.0 [23.7, 70.3]** 5 of 5<br>+47.1 +70.2 +60.2 +24.6 +32.9 |
| Flip to Benign 30 % | 5G-NIDD | HSM | **+25.4 [4.8, 46.0]** 2 of 5<br>+5.7 +45.1 +38.7 +24.0 +13.3 | **-1.3 [-2.0, -0.7]** 5 of 5<br>-1.1 -0.9 -1.0 -1.6 -2.1 | +5.5 [-0.3, 11.3]<br>+0.6 +12.6 +7.0 +5.1 +2.2 | **+40.2 [6.8, 73.5]** 1 of 5<br>+7.7 +71.9 +62.3 +36.7 +22.2 |
| Flip to Benign 30 % | ToN-IoT | HOM | **+0.3 [0.3, 0.4]** 5 of 5<br>+0.3 +0.4 +0.3 +0.4 +0.3 | -0.0 [-0.0, 0.0]<br>0.0 0.0 0.0 0.0 0.0 | +0.3 [-0.0, 0.7]<br>+0.4 +0.5 +0.6 -0.1 +0.2 | **+2.4 [2.0, 2.7]** 5 of 5<br>+1.9 +2.6 +2.3 +2.4 +2.5 |
| Flip to Benign 30 % | ToN-IoT | HS | +2.4 [-0.0, 4.9]<br>+1.7 +1.5 +5.1 +3.8 +0.1 | -0.1 [-0.1, 0.0]<br>0.0 -0.1 -0.2 0.0 0.0 | +2.7 [-0.7, 6.0]<br>+1.5 +1.2 +7.1 +3.4 +0.2 | +17.4 [-0.2, 35.1]<br>+11.4 +11.4 +35.0 +29.1 +0.3 |
| Flip to Benign 30 % | ToN-IoT | HSM | **+3.4 [0.5, 6.3]** 1 of 5<br>+2.0 +5.2 +5.9 +3.8 +0.2 | -0.1 [-0.3, 0.1]<br>+0.1 -0.2 -0.2 -0.2 0.0 | +3.3 [-0.2, 6.8]<br>+0.5 +4.5 +5.3 +6.1 +0.1 | **+23.1 [2.6, 43.6]** 1 of 5<br>+11.7 +33.0 +42.5 +26.8 +1.5 |
| Flip to Benign 20 % | 5G-NIDD | HOM | -1.8 [-12.6, 9.1]<br>+1.0 +3.5 +3.6 -17.2 +0.3 | **-1.3 [-1.4, -1.3]** 5 of 5<br>-1.4 -1.3 -1.3 -1.3 -1.4 | -1.1 [-4.2, 2.0]<br>+0.7 +0.1 +0.1 -5.4 -0.8 | -2.4 [-20.0, 15.2]<br>+1.4 +6.3 +6.8 -27.3 +0.9 |
| Flip to Benign 20 % | 5G-NIDD | HS | **+21.7 [5.6, 37.9]** 2 of 5<br>+22.3 +40.6 +24.7 +4.9 +16.2 | **-1.2 [-1.8, -0.7]** 5 of 5<br>-1.0 -0.9 -0.8 -1.8 -1.6 | **+4.4 [0.8, 8.1]** 2 of 5<br>+5.0 +8.7 +4.5 +0.7 +3.2 | **+34.9 [8.5, 61.3]** 2 of 5<br>+35.3 +65.6 +40.1 +7.3 +26.1 |
| Flip to Benign 20 % | 5G-NIDD | HSM | +18.7 [-0.6, 38.0]<br>+4.4 +43.2 +24.2 +8.7 +13.0 | **-1.1 [-1.9, -0.3]** 4 of 5<br>-0.5 -0.9 -1.0 -1.0 -2.1 | +4.1 [-1.5, 9.7]<br>+0.6 +11.8 +4.1 +1.5 +2.3 | +29.5 [-1.9, 60.9]<br>+5.8 +68.9 +39.1 +12.4 +21.4 |
| Flip to Benign 20 % | ToN-IoT | HOM | **+0.2 [0.2, 0.2]** 5 of 5<br>+0.2 +0.2 +0.2 +0.2 +0.2 | +0.0 [-0.0, 0.0]<br>0.0 0.0 0.0 0.0 0.0 | +0.1 [-0.2, 0.5]<br>+0.3 +0.1 +0.4 -0.3 +0.1 | **+1.1 [1.0, 1.1]** 5 of 5<br>+1.0 +1.1 +1.1 +1.0 +1.2 |
| Flip to Benign 20 % | ToN-IoT | HS | +1.0 [-0.2, 2.2]<br>+0.6 +0.4 +2.3 +1.7 +0.1 | -0.1 [-0.1, 0.0]<br>0.0 -0.1 -0.1 0.0 0.0 | +1.7 [-0.7, 4.1]<br>+1.1 +0.4 +4.9 +2.0 +0.2 | +6.5 [-1.8, 14.7]<br>+3.3 +1.5 +13.7 +13.6 +0.3 |
| Flip to Benign 20 % | ToN-IoT | HSM | **+1.5 [0.0, 3.1]** 1 of 5<br>+1.7 +0.4 +2.7 +2.8 +0.1 | -0.1 [-0.2, 0.0]<br>0.0 -0.1 -0.2 -0.1 0.0 | +1.7 [-1.2, 4.7]<br>+0.1 +0.5 +2.2 +5.6 0.0 | +10.6 [-1.2, 22.4]<br>+11.0 +1.2 +20.4 +19.5 +0.8 |
| Boosted flip 30 % | 5G-NIDD | HOM | **+53.6 [43.1, 64.0]** 5 of 5<br>+57.9 +52.7 +59.4 +39.3 +58.7 | **-1.4 [-1.4, -1.3]** 5 of 5<br>-1.4 -1.4 -1.4 -1.3 -1.4 | **+9.8 [8.1, 11.6]** 5 of 5<br>+9.0 +9.8 +11.9 +8.2 +10.3 | **+87.8 [70.5, 105.1]** 5 of 5<br>+94.5 +86.0 +97.2 +64.3 +97.0 |
| Boosted flip 30 % | 5G-NIDD | HS | **+51.7 [42.9, 60.5]** 5 of 5<br>+48.7 +57.0 +58.1 +53.7 +40.9 | **-1.3 [-1.9, -0.7]** 5 of 5<br>-1.1 -0.9 -0.8 -1.9 -1.7 | **+8.9 [4.4, 13.4]** 5 of 5<br>+8.6 +11.6 +9.6 +11.8 +2.9 | **+84.9 [71.2, 98.6]** 5 of 5<br>+79.5 +93.7 +96.2 +85.8 +69.1 |
| Boosted flip 30 % | 5G-NIDD | HSM | **+44.8 [30.1, 59.5]** 5 of 5<br>+30.4 +48.7 +59.5 +50.2 +35.1 | **-1.6 [-2.6, -0.6]** 5 of 5<br>-1.5 -0.9 -1.1 -1.6 -3.0 | **+8.6 [4.0, 13.3]** 5 of 5<br>+4.7 +12.4 +9.4 +11.9 +4.8 | **+72.1 [48.9, 95.3]** 5 of 5<br>+48.6 +78.6 +95.1 +80.4 +57.9 |
| Boosted flip 30 % | ToN-IoT | HOM | **+12.0 [12.0, 12.1]** 5 of 5<br>+12.1 +12.0 +12.1 +12.0 +12.0 | **-0.0 [-0.1, -0.0]** 5 of 5<br>0.0 0.0 0.0 0.0 0.0 | **+10.8 [10.4, 11.3]** 5 of 5<br>+11.1 +10.9 +10.9 +10.2 +11.0 | **+93.7 [93.2, 94.2]** 5 of 5<br>+94.1 +93.1 +94.0 +93.7 +93.7 |
| Boosted flip 30 % | ToN-IoT | HS | **+8.1 [2.0, 14.2]** 1 of 5<br>+7.3 +8.4 +12.6 +11.9 +0.3 | -0.0 [-0.1, 0.1]<br>+0.1 +0.1 -0.1 -0.1 0.0 | **+6.8 [0.8, 12.8]** 2 of 5<br>+2.0 +5.0 +14.8 +6.5 +5.7 | **+61.9 [17.9, 105.9]** 1 of 5<br>+57.4 +61.8 +93.1 +91.5 +5.7 |
| Boosted flip 30 % | ToN-IoT | HSM | **+7.3 [2.1, 12.5]** 2 of 5<br>+4.4 +10.4 +10.4 +10.0 +1.3 | +0.1 [-0.7, 0.9]<br>0.0 +1.2 -0.2 -0.3 -0.2 | +5.2 [0.7, 9.7]<br>-0.6 +8.8 +6.9 +4.5 +6.6 | **+49.3 [15.7, 83.0]** 3 of 5<br>+27.1 +57.8 +76.7 +70.2 +14.9 |
| Random flip 30 % | 5G-NIDD | HOM | -5.5 [-14.9, 4.0]<br>-3.0 -1.8 -1.3 -19.1 -2.1 | **+9.3 [4.9, 13.8]** 5 of 5<br>+4.3 +12.9 +12.3 +7.1 +10.0 | **+5.9 [2.3, 9.5]** 5 of 5<br>+4.6 +9.5 +7.3 +1.8 +6.4 | - |
| Random flip 30 % | 5G-NIDD | HS | +0.0 [-8.8, 8.9]<br>-4.0 -1.7 +12.4 -0.9 -5.5 | +13.0 [-11.4, 37.4]<br>+11.5 -0.4 -0.6 +7.4 +47.0 | +18.3 [-0.5, 37.1]<br>+23.6 +8.5 +9.5 +7.3 +42.6 | - |
| Random flip 30 % | 5G-NIDD | HSM | -0.2 [-13.8, 13.4]<br>-10.0 -6.5 +18.0 +0.7 -3.2 | +18.8 [-5.6, 43.2]<br>+26.8 +0.9 +0.3 +18.7 +47.3 | **+19.9 [13.8, 26.1]** 5 of 5<br>+22.0 +14.7 +15.4 +21.0 +26.6 | - |
| Random flip 30 % | ToN-IoT | HOM | **-0.1 [-0.1, -0.0]** 5 of 5<br>0.0 -0.1 -0.1 0.0 0.0 | **+7.2 [4.4, 10.1]** 5 of 5<br>+8.3 +7.6 +9.7 +7.0 +3.6 | **+10.3 [7.3, 13.3]** 5 of 5<br>+10.2 +10.1 +14.2 +9.7 +7.5 | - |
| Random flip 30 % | ToN-IoT | HS | -0.2 [-0.6, 0.3]<br>0.0 -0.2 -0.2 -0.7 +0.3 | **+1.4 [0.9, 1.8]** 5 of 5<br>+1.7 +1.0 +1.5 +1.7 +0.9 | +5.9 [0.3, 11.5]<br>+3.5 +11.7 +6.4 +8.1 -0.2 | - |
| Random flip 30 % | ToN-IoT | HSM | -0.3 [-0.8, 0.2]<br>-0.3 -0.5 -0.5 -0.8 +0.4 | +4.7 [-1.0, 10.5]<br>+3.3 +0.9 +1.7 +5.2 +12.5 | **+12.8 [7.8, 17.9]** 5 of 5<br>+13.3 +12.0 +14.0 +18.1 +6.8 | - |
| Sign flip 20 % | 5G-NIDD | HOM | +0.7 [-0.4, 1.8]<br>-0.3 +2.1 +0.8 +0.6 +0.3 | **+0.1 [0.0, 0.2]** 5 of 5<br>+0.1 +0.1 +0.2 +0.1 +0.1 | **+2.4 [1.0, 3.8]** 5 of 5<br>+2.5 +4.0 +2.0 +2.4 +0.9 | - |
| Sign flip 20 % | 5G-NIDD | HS | +2.2 [-8.4, 12.7]<br>-5.2 +0.2 +16.5 +2.0 -2.7 | +0.8 [-1.4, 3.0]<br>+1.5 -0.8 -0.6 +0.6 +3.5 | +5.5 [-1.7, 12.6]<br>-1.6 +0.8 +10.3 +11.5 +6.2 | - |
| Sign flip 20 % | 5G-NIDD | HSM | **+16.1 [0.6, 31.6]** 1 of 5<br>+14.4 +5.5 +30.1 +27.7 +2.7 | **+30.8 [9.5, 52.0]** 2 of 5<br>+30.2 +5.2 +31.4 +33.7 +53.3 | **+30.5 [21.9, 39.0]** 5 of 5<br>+28.4 +26.4 +26.6 +42.6 +28.3 | - |
| Sign flip 20 % | ToN-IoT | HOM | **+0.1 [0.0, 0.1]** 5 of 5<br>0.0 +0.1 0.0 +0.1 +0.1 | **+0.1 [0.0, 0.1]** 5 of 5<br>+0.1 +0.1 +0.1 +0.1 +0.1 | **+1.3 [1.2, 1.4]** 5 of 5<br>+1.3 +1.3 +1.3 +1.5 +1.4 | - |
| Sign flip 20 % | ToN-IoT | HS | +0.7 [-0.1, 1.4]<br>+0.2 +0.1 +1.4 +0.4 +1.2 | **+0.4 [0.1, 0.7]** 3 of 5<br>+0.3 +0.4 +0.2 +0.8 +0.5 | **+22.6 [9.0, 36.3]** 5 of 5<br>+21.3 +17.8 +32.9 +33.6 +7.4 | - |
| Sign flip 20 % | ToN-IoT | HSM | +9.7 [-2.9, 22.2]<br>+27.4 +3.1 +7.4 +3.0 +7.4 | **+41.2 [16.5, 65.9]** 5 of 5<br>+20.2 +32.6 +35.7 +44.2 +73.3 | **+43.2 [39.5, 46.9]** 5 of 5<br>+48.0 +40.7 +40.8 +43.1 +43.4 | - |
| Sign flip 30 % | 5G-NIDD | HOM | +0.1 [-1.1, 1.3]<br>0.0 +0.2 +1.1 -1.5 +0.6 | **+0.2 [0.1, 0.3]** 5 of 5<br>+0.1 +0.1 +0.3 +0.2 +0.3 | **+2.8 [2.0, 3.5]** 5 of 5<br>+3.2 +2.8 +3.5 +2.0 +2.4 | - |
| Sign flip 30 % | 5G-NIDD | HS | +16.4 [-9.5, 42.4]<br>+17.1 +12.9 +50.9 +5.8 -4.5 | +14.9 [-16.6, 46.5]<br>+17.4 -0.8 -0.7 +0.5 +58.3 | **+29.8 [8.7, 50.8]** 4 of 5<br>+37.3 +24.3 +17.7 +14.0 +55.6 | - |
| Sign flip 30 % | 5G-NIDD | HSM | +25.8 [-0.9, 52.6]<br>-4.3 +40.8 +50.3 +27.5 +14.9 | **+36.8 [11.0, 62.5]** 3 of 5<br>+62.6 +25.0 +10.3 +35.0 +51.0 | **+43.6 [31.2, 56.0]** 5 of 5<br>+39.9 +60.3 +33.4 +42.1 +42.2 | - |
| Sign flip 30 % | ToN-IoT | HOM | **+0.1 [0.1, 0.2]** 5 of 5<br>+0.1 +0.2 +0.1 +0.1 +0.2 | **+0.2 [0.1, 0.4]** 5 of 5<br>+0.1 +0.1 +0.2 +0.3 +0.4 | **+3.4 [2.8, 4.0]** 5 of 5<br>+3.5 +3.0 +3.1 +3.2 +4.1 | - |
| Sign flip 30 % | ToN-IoT | HS | **+5.3 [0.1, 10.5]** 0 of 5<br>+1.8 +2.0 +9.8 +2.8 +10.0 | +19.5 [-32.5, 71.4]<br>+2.2 +0.1 +0.1 +0.7 +94.3 | **+42.7 [33.3, 52.1]** 5 of 5<br>+32.7 +39.5 +42.5 +45.6 +53.2 | - |
| Sign flip 30 % | ToN-IoT | HSM | +3.5 (n = 3)<br>- - -0.1 +0.3 +10.1 | +64.5 (n = 3)<br>- - +78.8 +69.6 +45.2 | +56.7 (n = 3)<br>- - +58.3 +57.3 +54.5 | - |

**Differences between conditions.** Second line: the five seeds. "x of 5" as in section 4c.

| Attack | Dataset | Difference | Missed attacks | False alarms | Macro-F1 damage |
|---|---|---|---:|---:|---:|
| Flip to Benign 30 % | 5G-NIDD | HS - HOM | **+24.2 [11.2, 37.1]** 5 of 5<br>+20.7 +38.7 +11.8 +30.3 +19.4 | +0.1 [-0.5, 0.7]<br>+0.3 +0.4 +0.5 -0.5 -0.3 | **+5.4 [2.9, 7.8]** 5 of 5<br>+5.0 +7.3 +2.7 +7.3 +4.5 |
| Flip to Benign 30 % | 5G-NIDD | HSM - HS | -3.9 [-19.5, 11.6]<br>-24.0 +1.4 +1.5 +8.5 -7.0 | -0.1 [-0.5, 0.3]<br>0.0 0.0 -0.2 +0.2 -0.5 | -0.6 [-5.3, 4.1]<br>-6.6 +3.1 -0.4 +2.2 -1.3 |
| Flip to Benign 30 % | ToN-IoT | HS - HOM | +2.1 [-0.4, 4.6]<br>+1.4 +1.2 +4.7 +3.5 -0.3 | -0.1 [-0.1, 0.0]<br>0.0 -0.1 -0.1 0.0 0.0 | +2.3 [-1.0, 5.6]<br>+1.1 +0.7 +6.4 +3.5 0.0 |
| Flip to Benign 30 % | ToN-IoT | HSM - HS | +1.0 [-0.9, 2.9]<br>+0.3 +3.6 +0.8 -0.1 +0.2 | -0.0 [-0.2, 0.1]<br>+0.1 -0.2 -0.1 -0.2 0.0 | +0.7 [-2.1, 3.5]<br>-1.0 +3.4 -1.7 +2.7 -0.1 |
| Flip to Benign 20 % | 5G-NIDD | HS - HOM | **+23.5 [13.6, 33.4]** 5 of 5<br>+21.3 +37.1 +21.1 +22.0 +15.9 | +0.1 [-0.5, 0.7]<br>+0.3 +0.4 +0.5 -0.5 -0.2 | **+5.5 [3.1, 7.9]** 5 of 5<br>+4.3 +8.7 +4.4 +6.1 +4.0 |
| Flip to Benign 20 % | 5G-NIDD | HSM - HS | -3.1 [-13.9, 7.8]<br>-17.9 +2.6 -0.6 +3.9 -3.2 | +0.1 [-0.6, 0.8]<br>+0.5 0.0 -0.2 +0.8 -0.5 | -0.4 [-3.7, 3.0]<br>-4.4 +3.1 -0.5 +0.8 -0.8 |
| Flip to Benign 20 % | ToN-IoT | HS - HOM | +0.8 [-0.3, 2.0]<br>+0.4 +0.2 +2.1 +1.5 -0.1 | **-0.1 [-0.1, -0.0]** 2 of 5<br>-0.1 -0.1 -0.1 -0.1 0.0 | +1.6 [-0.7, 3.9]<br>+0.8 +0.3 +4.5 +2.4 +0.2 |
| Flip to Benign 20 % | ToN-IoT | HSM - HS | +0.6 [-0.1, 1.2]<br>+1.1 +0.1 +0.4 +1.1 0.0 | -0.0 [-0.1, 0.0]<br>0.0 -0.1 0.0 0.0 0.0 | -0.0 [-2.9, 2.8]<br>-1.0 +0.2 -2.7 +3.6 -0.2 |
| Flip to Benign 10 % | 5G-NIDD | HS - HOM | **+15.7 [7.1, 24.4]** 5 of 5<br>+19.4 +22.9 +4.9 +18.3 +13.2 | +0.1 [-0.5, 0.7]<br>+0.3 +0.4 +0.6 -0.5 -0.2 | **+3.7 [1.5, 5.9]** 5 of 5<br>+4.2 +5.3 +1.1 +5.2 +2.8 |
| Flip to Benign 10 % | 5G-NIDD | HSM - HS | -0.9 [-13.2, 11.3]<br>-17.5 +5.7 +6.5 +2.8 -2.2 | **+0.5 [0.0, 0.9]** 1 of 5<br>+0.5 0.0 +0.3 +0.8 +0.8 | +0.2 [-3.4, 3.8]<br>-4.5 +3.3 +1.6 +0.8 -0.1 |
| Flip to Benign 10 % | ToN-IoT | HS - HOM | **+0.4 [0.0, 0.7]** 1 of 5<br>+0.5 +0.1 +0.7 +0.5 0.0 | **-0.0 [-0.1, -0.0]** 1 of 5<br>0.0 0.0 -0.1 0.0 0.0 | +1.1 [-0.3, 2.5]<br>+0.9 +0.5 +3.0 +0.9 +0.1 |
| Flip to Benign 10 % | ToN-IoT | HSM - HS | +0.5 [-0.6, 1.6]<br>+1.1 0.0 -0.3 +1.8 0.0 | -0.0 [-0.1, 0.1]<br>0.0 -0.1 +0.1 0.0 0.0 | -0.3 [-3.0, 2.5]<br>-1.0 -0.1 -3.1 +3.0 -0.2 |
| Sign flip 20 % | 5G-NIDD | HS - HOM | +1.4 [-8.9, 11.8]<br>-5.0 -2.0 +15.7 +1.4 -3.0 | +0.7 [-1.5, 2.9]<br>+1.4 -0.9 -0.8 +0.5 +3.4 | +3.1 [-4.8, 10.9]<br>-4.1 -3.2 +8.3 +9.1 +5.3 |
| Sign flip 20 % | 5G-NIDD | HSM - HS | **+13.9 [2.9, 25.0]** 2 of 5<br>+19.6 +5.4 +13.5 +25.7 +5.4 | **+29.9 [10.5, 49.3]** 5 of 5<br>+28.7 +6.1 +32.0 +33.1 +49.8 | **+25.0 [17.5, 32.5]** 5 of 5<br>+29.9 +25.6 +16.3 +31.1 +22.1 |
| Sign flip 20 % | ToN-IoT | HS - HOM | +0.6 [-0.1, 1.4]<br>+0.2 0.0 +1.4 +0.4 +1.2 | **+0.4 [0.1, 0.7]** 2 of 5<br>+0.2 +0.3 +0.1 +0.8 +0.4 | **+21.3 [7.6, 34.9]** 5 of 5<br>+19.9 +16.6 +31.7 +32.2 +6.0 |
| Sign flip 20 % | ToN-IoT | HSM - HS | +9.0 [-3.8, 21.8]<br>+27.2 +3.0 +5.9 +2.6 +6.1 | **+40.8 [16.2, 65.3]** 5 of 5<br>+19.9 +32.3 +35.5 +43.3 +72.8 | **+20.6 [5.8, 35.4]** 3 of 5<br>+26.8 +22.9 +7.9 +9.4 +36.0 |
| Sign flip 30 % | 5G-NIDD | HS - HOM | +16.3 [-9.1, 41.8]<br>+17.1 +12.7 +49.8 +7.3 -5.1 | +14.7 [-16.8, 46.3]<br>+17.3 -1.0 -1.0 +0.3 +58.0 | **+27.0 [5.9, 48.1]** 3 of 5<br>+34.1 +21.6 +14.2 +12.0 +53.2 |
| Sign flip 30 % | 5G-NIDD | HSM - HS | +9.4 [-15.7, 34.6]<br>-21.4 +27.9 -0.5 +21.7 +19.4 | +21.8 [-3.7, 47.4]<br>+45.3 +25.8 +10.9 +34.5 -7.3 | +13.8 [-10.7, 38.3]<br>+2.6 +35.9 +15.7 +28.1 -13.4 |
| Sign flip 30 % | ToN-IoT | HS - HOM | +5.1 [-0.1, 10.4]<br>+1.7 +1.9 +9.6 +2.7 +9.8 | +19.2 [-32.6, 71.1]<br>+2.1 -0.1 -0.2 +0.4 +93.9 | **+39.3 [30.3, 48.4]** 5 of 5<br>+29.2 +36.6 +39.4 +42.4 +49.1 |
| Sign flip 30 % | ToN-IoT | HSM - HS | -4.1 (n = 3)<br>- - -9.8 -2.5 +0.1 | +32.9 (n = 3)<br>- - +78.7 +68.9 -49.1 | +9.6 (n = 3)<br>- - +15.8 +11.7 +1.3 |

**The flip to Benign hides attacks**
- 5G-NIDD, HS, 30 %: missed attacks +29.3, false alarms -1.2, macro-F1 damage 6.1. The attacked class UDPFlood is called Benign 47.0 points more often. HS minus HOM is clear and strong at every share: +24.2, +23.5 and +15.7. False alarms have no clear direction there.
- **The sizes differ here too.** 5G-NIDD, HS, 30 %, rise in missed attacks for Small / Medium / Large: seed 42 43 / 40 / 6, 211 26 / 51 / 54, 307 28 / 30 / 54, 509 30 / 12 / 5, 701 43 / 17 / 1. The spread is 25 to 41 points in every seed. Mean per size: Small +33.9 and Medium +30.0 (both clear), Large +24.0 [-10.2, 58.1] (no clear direction). HS minus HOM is clear for the mean and for Small (+43.0), not for Medium and Large.
- Mixed sizes add nothing clear: HSM minus HS has no clear direction on either dataset.
- ToN-IoT: small in all traffic (+2.4 in HS), because ddos is only one of nine attack classes. For ddos alone it is +17.4 [-0.2, 35.1], no clear direction.
- The boosted flip hides 85 to 94 points of the attacked class in HOM and HS on 5G-NIDD and in HOM on ToN-IoT. It costs 9 to 11 points of macro-F1 and no more false alarms.
- Quiet runs (missed at least 10, macro-F1 damage and false alarms below 5), 5G-NIDD, all methods: flip to Benign 30 % HOM 1 of 5, HM 9 of 25, HS 2 of 5, HSM 7 of 25; 20 % 0, 5, 3 and 11. ToN-IoT: none. Sign flip 20 and 30 %, both datasets: 1 of 228 finished runs. The other limits are printed by the tool.
- In HS the mean macro-F1 damage at 30 % is above 5, so "macro-F1 does not show it" would be too strong.

**False alarms**
- Random flip raises them clearly already in HOM: +9.3 [4.9, 13.8] on 5G-NIDD and +7.2 [4.4, 10.1] on ToN-IoT. It misses no more attacks.
- Sign flip 20 %, HSM minus HS: false alarms +29.9 and +40.8, both clear and strong. Missed attacks +13.9 on 5G-NIDD (clear, 2 of 5) and +9.0 on ToN-IoT (no clear direction).
- **This mean describes no model.** ClusterFedAvg, HSM, sign flip 20 %, rise in false alarms for Small / Medium / Large:

| Dataset | Seed 42 | 211 | 307 | 509 | 701 |
|---|---|---|---|---|---|
| 5G-NIDD | 1 / 2 / 88 | 16 / 0 / 0 | 82 / 13 / 0 | 0 / 4 / 97 | 75 / 2 / 83 |
| ToN-IoT | 0 / 28 / 33 | 96 / 0 / 2 | 99 / 7 / 1 | 34 / 0 / 98 | 98 / 30 / 91 |

- In eight of ten runs one or two sizes rise by about 75 points or more. The exceptions are seed 211 on 5G-NIDD (16) and seed 42 on ToN-IoT (28 and 33). Most other sizes hardly change. For a single size only Small on ToN-IoT is clear (+64.8 [8.2, 121.4]); the failing size changes with the seed.

- **In the same run one size can miss attacks while another raises false alarms.** 5G-NIDD, ClusterFedAvg, HSM, sign flip 20 %: seed 42 Small +67 missed attacks and Large +88 false alarms; seed 307 Medium +55 and Small +82; seed 509 Medium +65 and Large +97. A mean over the sizes shows a moderate rise of both, which no model has.

Size models whose false alarms rise by 50 points or more, both datasets:

| Attack | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM ClusterFedAvg |
|---|---:|---:|---:|---:|
| Flip to Benign 30 % | 0 of 30 | 0 of 30 | 0 of 30 | 0 of 30 |
| Boosted flip 30 % | 0 of 30 | 0 of 30 | 0 of 30 | 0 of 30 |
| Random flip 30 % | 0 of 30 | 0 of 30 | 1 of 30 | 4 of 30 |
| Sign flip 20 % | 0 of 30 | 0 of 30 | 0 of 30 | 10 of 30 |
| Sign flip 30 % | 0 of 30 | 0 of 30 | 6 of 30 | 9 of 24 |

- Sign flip 30 % in HS: all six are seed 701, three on each dataset. HS minus HOM is therefore +58.0 and +93.9 in that seed and near zero in most others: 17.3 -1.0 -1.0 0.3 58.0 (5G-NIDD) and 2.1 -0.1 -0.2 0.4 93.9 (ToN-IoT). No claim.

- What speaks against it: (1) no detector was tested. (2) False alarms exist only for rounds 65-96. (3) The limits for "quiet" and "50 points" are choices. (4) On 5G-NIDD one clean model already misses many attacks (seed 509 Small in HOM and HM), so its attacked run looks better than the clean one. (5) Two of five HSM runs at 30 % on ToN-IoT collapsed and are missing.
- **5G-NIDD: always add the limit of section 3d.** The rise is measured almost only on one traffic pattern that `Offset` alone separates from Benign.
- Safe, with that limit: "The flip to Benign increased missed attacks by 29 points with non-IID data on 5G-NIDD, without more false alarms and with a macro-F1 loss of 6 points. Sign flipping at 20 % with both kinds of heterogeneity made single model sizes call most normal traffic an attack." Do not write: "the attack is stealthy" without saying that no detector was tested, or "false alarms rise by 30 to 41 points" without the sizes.
- Place: figure and one paragraph in the main text, tables in the appendix. Tool: `tools/ids/ids_hidden.py`, `notebooks/ids_figure_hidden.ipynb`.

## 5. H1: mixed sizes against the same size (registered, reported in full)

Damage minus damage of FedAvg of the same size. Figure: `fig2_h1_hm.png`. Every attack and share with five seeds: `REGISTERED_H1_H2.md`, written by `tools/ids/ids_full.py`.
Bold is clear. "x of 5" says in how many repeats without one seed it stays clear (5 strong, 3 or 4 moderate, 0 to 2 weak). No bold: no clear direction.

**HM against HOM, 30 % (registered main):**

| Attack | Dataset | HeteroFL | FedRolex | ClusterFedAvg |
|---|---|---|---|---|
| Sign flip 30 % | 5G-NIDD | +2.1 [-1.9, 6.0] | **+2.6 [0.9, 4.3]** 3 of 5 | -0.0 [-1.2, 1.2] |
| Sign flip 30 % | ToN-IoT | **+1.2 [0.1, 2.3]** 1 of 5 | **+4.1 [1.6, 6.6]** 5 of 5 | +2.9 [-3.1, 8.9] |
| Random flip 30 % | 5G-NIDD | +0.8 [-5.3, 7.0] | **+5.5 [1.0, 10.0]** 1 of 5 | +0.8 [-2.6, 4.1] |
| Random flip 30 % | ToN-IoT | +0.3 [-2.2, 2.9] | -2.2 [-4.9, 0.6] | +0.3 [-0.5, 1.0] |
| Flip to Benign 30 % | 5G-NIDD | +2.2 [-14.6, 18.9] | +17.8 [-2.2, 37.8] | +1.2 [-2.1, 4.5] |
| Flip to Benign 30 % | ToN-IoT | +0.1 [-0.1, 0.3] | **+2.2 [1.9, 2.5]** 5 of 5 | +0.0 [0.0, 0.1] |
| Boosted flip 30 % | 5G-NIDD | +4.1 [-6.3, 14.5] | -11.5 [-20.9, -2.1] | +1.2 [-2.6, 4.9] |
| Boosted flip 30 % | ToN-IoT | -0.2 [-0.3, 0.0] | **-3.5 [-4.5, -2.5]** 5 of 5 | **-0.3 [-0.5, -0.2]** 5 of 5 |
| Targeted flip 30 % | 5G-NIDD | -1.4 [-5.0, 2.1] | +3.3 [-1.8, 8.4] | -0.2 [-0.8, 0.3] |
| Targeted flip 30 % | ToN-IoT | +0.2 [-0.2, 0.7] | +1.8 [-0.3, 4.0] | +0.0 [-0.1, 0.1] |
| Gaussian 30 % | 5G-NIDD | +0.9 [-1.4, 3.2] | +1.0 [-3.1, 5.0] | +1.3 [-1.3, 3.8] |
| Gaussian 30 % | ToN-IoT | +0.2 [-0.3, 0.7] | **-1.1 [-2.1, 0.0]** 0 of 5 | **+0.2 [0.1, 0.2]** 5 of 5 |

- Of the three main attacks FedRolex is clear in 4 of 6, HeteroFL in 1 of 6, ClusterFedAvg in 0 of 6, always more damage.
- The boosted flip on ToN-IoT is clearly weaker for FedRolex (-3.5) and, hardly, for ClusterFedAvg (-0.3).

**HSM against HS, 30 % (registered secondary):**

| Attack | Dataset | HeteroFL | FedRolex | ClusterFedAvg |
|---|---|---|---|---|
| Sign flip 30 % | 5G-NIDD | **+22.5 [7.2, 37.9]** 4 of 5 | -4.9 [-16.8, 7.1] | +13.8 [-10.7, 38.3] |
| Sign flip 30 % | ToN-IoT | finished seeds: 27.0, 9.7, 5.8 | finished seeds: -3.8, -5.2, -12.1 | smallest **+13.5 [3.8, 23.2]** 2 of 5; largest +22.6 [-0.5, 45.7] |
| Random flip 30 % | 5G-NIDD | +7.9 [-4.9, 20.8] | -1.2 [-14.4, 12.0] | +1.7 [-12.3, 15.6] |
| Random flip 30 % | ToN-IoT | **+5.5 [0.1, 10.8]** 1 of 5 | **+4.5 [0.3, 8.7]** 1 of 5 | **+6.9 [2.0, 11.8]** 1 of 5 |
| Flip to Benign 30 % | 5G-NIDD | -2.1 [-12.4, 8.1] | -11.5 [-25.2, 2.3] | -3.9 [-19.5, 11.6] |
| Flip to Benign 30 % | ToN-IoT | +0.7 [-0.3, 1.8] | +1.8 [-0.8, 4.5] | +1.0 [-0.9, 2.9] |
| Boosted flip 30 % | 5G-NIDD | -4.3 [-12.7, 4.2] | **-15.5 [-27.3, -3.7]** 2 of 5 | -6.9 [-15.9, 2.1] |
| Boosted flip 30 % | ToN-IoT | -1.3 [-3.5, 0.9] | -0.1 [-3.2, 3.0] | -0.8 [-3.5, 1.9] |
| Targeted flip 30 % | 5G-NIDD | -1.0 [-8.2, 6.3] | +0.9 [-0.8, 2.6] | +2.1 [-1.0, 5.1] |
| Targeted flip 30 % | ToN-IoT | +1.1 [-1.1, 3.3] | +0.9 [-3.6, 5.4] | +1.2 [-1.5, 3.8] |
| Gaussian 30 % | 5G-NIDD | +0.7 [-2.5, 3.9] | +0.2 [-1.4, 1.8] | +0.5 [-4.7, 5.6] |
| Gaussian 30 % | ToN-IoT | -0.1 [-1.1, 0.8] | +0.6 [-1.5, 2.8] | -0.1 [-1.2, 0.9] |

**Write:** mixed sizes add little under IID data and can add damage under non-IID data. **Do not write** that there is no difference between HS and HSM.

## 5b. Separating clients or sharing parts? (C6, exploratory)

**Answer.** With sign flipping and non-IID data, separating the clients by size brings extra damage, clear at 20 % attackers, as **more damage on average, and very unequal between the sizes**. The mean rises clearly on both datasets at 20 % (+25.0 and +20.6), the worst size far more than the best. Sharing parts between the sizes (HeteroFL) lowers the mean clearly in only 1 of 22 comparisons. It clearly narrows the gap between the sizes on 5G-NIDD at 10 and 20 %. On ToN-IoT it does not do so clearly at any share. With IID data separation and HeteroFL change little.

Separation = ClusterFedAvg minus FedAvg at the same sizes: ten clients per model instead of 30, nothing shared. Sharing = HeteroFL or FedRolex minus ClusterFedAvg: the same clients and sizes, but parts of the model are shared. The two add up to the registered H1 contrast of HeteroFL and FedRolex (section 5). Rounds 65-96. Best and worst size are chosen per run. Figure: `fig_c6_sharing.png`.

Mean of the sizes, all twelve attack settings, two datasets. Clearly more / clearly less damage, of the complete comparisons:

| | Separation | Sharing, HeteroFL | Sharing, FedRolex |
|---|---:|---:|---:|
| HM | 3 / 1 of 24 | 2 / 1 of 24 | 5 / 2 of 24 |
| HSM | 3 / 0 of 23 | 0 / 1 of 22 | 0 / 1 of 22 |

- HM: the clear effects of separation are at most 0.3 points, those of HeteroFL at most 0.5.

**Sign flip, HSM.** Second line: the five seeds. "x of 5" as in section 4c.

| Sign flip | Dataset | Measure | Separation: ClusterFedAvg - FedAvg (HS) | Sharing: HeteroFL - ClusterFedAvg | Sharing: FedRolex - ClusterFedAvg |
|---|---|---|---:|---:|---:|
| 30 % | 5G-NIDD | mean | +13.8 [-10.7, 38.3]<br>+2.6 +35.9 +15.7 +28.1 -13.4 | +8.7 [-2.0, 19.4]<br>+16.6 +2.8 +2.9 +1.8 +19.6 | -18.7 [-38.8, 1.5]<br>-9.2 -43.5 -23.2 -16.6 -0.7 |
| 30 % | 5G-NIDD | best size | -7.3 [-31.8, 17.3]<br>-7.2 +18.4 -2.8 -7.8 -37.0 | **+24.9 [15.9, 34.0]** 5 of 5<br>+18.8 +30.7 +16.6 +25.3 +33.4 | -4.9 [-22.3, 12.5]<br>-5.1 -25.6 -9.7 +9.6 +6.3 |
| 30 % | 5G-NIDD | worst size | **+28.7 [4.7, 52.6]** 2 of 5<br>+6.3 +29.4 +45.7 +49.5 +12.4 | -1.7 [-27.3, 23.8]<br>+33.3 -10.1 -18.5 -12.4 -0.9 | **-33.6 [-58.2, -9.0]** 2 of 5<br>-11.7 -55.1 -51.5 -33.9 -16.0 |
| 30 % | 5G-NIDD | spread | **+36.0 [8.7, 63.2]** 2 of 5<br>+13.5 +10.9 +48.6 +57.4 +49.5 | -26.7 [-55.4, 2.1]<br>+14.5 -40.8 -35.0 -37.7 -34.3 | **-28.7 [-47.6, -9.9]** 5 of 5<br>-6.7 -29.5 -41.8 -43.5 -22.3 |
| 30 % | 5G-NIDD | macro-F1 under attack | **-30.3 [-49.4, -11.2]** 5 of 5<br>-26.6 -50.2 -29.4 -37.3 -8.2 | -4.0 [-12.1, 4.0]<br>-11.0 +4.0 +1.5 -5.9 -8.7 | +10.4 [-9.3, 30.1]<br>+7.4 +35.9 +12.9 +1.4 -5.7 |
| 30 % | 5G-NIDD | left 225-256 | **+16.2 [9.8, 22.5]** 5 of 5<br>+16.0 +22.4 +9.0 +14.2 +19.2 | **-12.2 [-19.0, -5.5]** 5 of 5<br>-12.3 -12.3 -3.6 -18.3 -14.7 | **-12.3 [-14.2, -10.4]** 5 of 5<br>-11.4 -13.9 -12.0 -10.3 -13.8 |
| 30 % | ToN-IoT | mean | +9.6 (n = 3)<br>- - +15.8 +11.7 +1.3 | -6.0 (n = 2)<br>- - -6.2 -5.9 - | -22.5 (n = 2)<br>- - -21.1 -23.9 - |
| 30 % | ToN-IoT | best size | -0.0 (n = 3)<br>- - +5.0 +5.0 -10.0 | -4.4 (n = 2)<br>- - +2.4 -11.3 - | -26.1 (n = 2)<br>- - -20.5 -31.7 - |
| 30 % | ToN-IoT | worst size | +18.7 (n = 3)<br>- - +26.7 +15.6 +13.7 | -8.0 (n = 2)<br>- - -13.0 -3.0 - | -11.5 (n = 2)<br>- - -16.9 -6.2 - |
| 30 % | ToN-IoT | spread | +18.7 (n = 3)<br>- - +21.7 +10.6 +23.7 | -3.6 (n = 2)<br>- - -15.4 +8.3 - | +14.6 (n = 2)<br>- - +3.6 +25.5 - |
| 30 % | ToN-IoT | macro-F1 under attack | -16.4 (n = 3)<br>- - -25.6 -16.5 -7.0 | +4.9 (n = 2)<br>- - +6.3 +3.4 - | +2.8 (n = 2)<br>- - +5.9 -0.3 - |
| 30 % | ToN-IoT | left 225-256 | +24.0 (n = 3)<br>- - +43.2 +3.5 +25.3 | -21.9 (n = 2)<br>- - -42.4 -1.4 - | -17.5 (n = 2)<br>- - -39.9 +4.8 - |
| 20 % | 5G-NIDD | mean | **+25.0 [17.5, 32.5]** 5 of 5<br>+29.9 +25.6 +16.3 +31.1 +22.1 | -8.7 [-20.4, 3.1]<br>+3.1 -4.3 -8.8 -10.5 -22.8 | **-22.7 [-27.9, -17.6]** 5 of 5<br>-17.5 -19.6 -23.3 -26.1 -27.2 |
| 20 % | 5G-NIDD | best size | +0.8 [-5.5, 7.1]<br>+0.1 +8.1 +1.3 +0.5 -6.1 | +1.6 [-10.8, 14.0]<br>+14.3 -3.9 -6.0 +10.4 -6.7 | -1.9 [-14.8, 11.0]<br>+13.0 -10.9 -11.8 +3.7 -3.4 |
| 20 % | 5G-NIDD | worst size | **+50.1 [41.0, 59.2]** 5 of 5<br>+52.9 +61.0 +42.6 +49.3 +44.5 | -21.6 [-39.7, -3.5]<br>+0.3 -29.5 -16.4 -24.1 -38.2 | **-45.2 [-49.8, -40.5]** 5 of 5<br>-40.2 -49.0 -47.3 -42.3 -47.0 |
| 20 % | 5G-NIDD | spread | **+49.3 [43.4, 55.2]** 5 of 5<br>+52.8 +52.9 +41.3 +48.8 +50.6 | **-23.2 [-36.4, -10.0]** 5 of 5<br>-14.0 -25.6 -10.4 -34.6 -31.5 | **-43.3 [-51.8, -34.7]** 5 of 5<br>-53.1 -38.1 -35.5 -46.0 -43.6 |
| 20 % | 5G-NIDD | macro-F1 under attack | **-41.5 [-52.2, -30.9]** 5 of 5<br>-53.9 -39.8 -30.0 -40.3 -43.6 | +13.4 [-1.6, 28.3]<br>+2.5 +11.1 +13.2 +6.4 +33.6 | **+14.5 [9.5, 19.4]** 5 of 5<br>+15.7 +11.9 +12.9 +10.9 +20.8 |
| 20 % | 5G-NIDD | left 225-256 | **+9.8 [3.4, 16.2]** 5 of 5<br>+2.4 +13.1 +14.9 +12.1 +6.7 | -10.1 [-19.9, -0.4]<br>+2.9 -17.8 -12.3 -13.7 -9.5 | **-8.6 [-15.5, -1.8]** 3 of 5<br>-3.3 -11.1 -17.0 -7.3 -4.5 |
| 20 % | ToN-IoT | mean | **+20.6 [5.8, 35.4]** 3 of 5<br>+26.8 +22.9 +7.9 +9.4 +36.0 | -3.2 (n = 4)<br>- -16.0 -2.8 -4.0 +10.1 | -21.0 (n = 3)<br>- -24.5 -19.0 -19.3 - |
| 20 % | ToN-IoT | best size | +7.7 [-3.1, 18.6]<br>+15.4 +4.8 +6.4 -4.7 +16.7 | +1.2 (n = 4)<br>- -3.5 -6.1 -5.5 +20.0 | -16.0 (n = 3)<br>- -11.2 -24.5 -12.3 - |
| 20 % | ToN-IoT | worst size | **+39.1 [10.1, 68.1]** 2 of 5<br>+49.6 +58.3 +9.0 +19.2 +59.2 | -13.3 (n = 4)<br>- -48.5 +3.1 -0.4 -7.4 | -26.9 (n = 3)<br>- -55.3 -8.9 -16.5 - |
| 20 % | ToN-IoT | spread | **+31.3 [7.2, 55.4]** 1 of 5<br>+34.2 +53.5 +2.6 +23.9 +42.5 | -14.5 (n = 4)<br>- -45.1 +9.2 +5.1 -27.4 | -10.9 (n = 3)<br>- -44.0 +15.6 -4.2 - |
| 20 % | ToN-IoT | macro-F1 under attack | **-27.2 [-41.3, -13.1]** 5 of 5<br>-34.0 -28.2 -17.7 -14.3 -41.7 | +2.1 (n = 4)<br>- +16.8 +3.0 +1.6 -13.1 | +0.5 (n = 3)<br>- +2.6 +3.9 -4.9 - |
| 20 % | ToN-IoT | left 225-256 | +16.4 [-1.3, 34.0]<br>+26.5 +27.5 +0.4 +1.3 +26.2 | +4.4 (n = 4)<br>- -24.6 -1.7 -1.1 +44.9 | -6.7 (n = 3)<br>- -24.2 +1.0 +3.0 - |
| 10 % | 5G-NIDD | mean | +12.9 [-0.9, 26.7]<br>+2.8 +7.1 +13.9 +31.5 +9.2 | **-7.7 [-11.8, -3.6]** 5 of 5<br>-3.6 -7.1 -12.5 -9.0 -6.4 | -12.8 [-25.8, 0.2]<br>-4.4 -1.4 -15.7 -27.8 -14.6 |
| 10 % | 5G-NIDD | best size | -1.4 [-8.5, 5.7]<br>-6.2 -1.4 -0.8 +7.6 -6.5 | +3.9 [-4.9, 12.6]<br>+2.6 -2.9 -1.3 +14.7 +6.2 | -0.7 [-4.7, 3.2]<br>+3.7 +1.1 -0.9 -4.0 -3.5 |
| 10 % | 5G-NIDD | worst size | **+32.3 [12.4, 52.2]** 5 of 5<br>+13.2 +17.9 +42.2 +50.5 +37.6 | **-23.4 [-36.3, -10.5]** 5 of 5<br>-11.6 -13.7 -35.8 -26.9 -28.9 | **-30.6 [-54.0, -7.2]** 2 of 5<br>-13.3 -7.4 -45.9 -47.3 -39.2 |
| 10 % | 5G-NIDD | spread | **+33.7 [17.4, 50.0]** 5 of 5<br>+19.3 +19.3 +43.0 +42.9 +44.0 | **-27.2 [-44.4, -10.1]** 5 of 5<br>-14.2 -10.7 -34.5 -41.6 -35.2 | **-29.9 [-50.1, -9.6]** 3 of 5<br>-16.9 -8.6 -45.0 -43.3 -35.6 |
| 10 % | 5G-NIDD | macro-F1 under attack | **-29.4 [-38.3, -20.6]** 5 of 5<br>-26.8 -21.3 -27.6 -40.6 -30.7 | **+12.4 [5.8, 19.0]** 5 of 5<br>+9.2 +13.9 +16.9 +4.9 +17.3 | +4.5 [-4.2, 13.3]<br>+2.6 -6.2 +5.4 +12.6 +8.2 |
| 10 % | 5G-NIDD | left 225-256 | +2.5 [-8.6, 13.7]<br>-1.2 -7.8 +11.7 +12.2 -2.2 | -5.1 [-15.3, 5.1]<br>+4.8 -3.0 -10.4 -16.1 -0.7 | -3.3 [-14.7, 8.2]<br>+0.9 +7.4 -14.0 -11.8 +1.1 |
| 10 % | ToN-IoT | mean | +7.8 [-0.6, 16.2]<br>+0.3 +1.3 +15.2 +13.1 +9.2 | -2.5 [-6.1, 1.1]<br>-2.7 -3.1 +0.2 -6.9 -0.1 | -7.6 [-14.6, -0.6]<br>-9.8 -9.0 -9.6 -12.0 +2.3 |
| 10 % | ToN-IoT | best size | -0.6 [-12.6, 11.4]<br>-9.7 -10.3 +10.7 +7.6 -1.1 | -0.1 [-6.1, 6.0]<br>-1.6 +3.9 +6.1 -5.0 -3.7 | -2.2 [-9.3, 5.0]<br>-0.6 +4.1 -7.4 -8.9 +2.0 |
| 10 % | ToN-IoT | worst size | **+13.5 [8.0, 19.0]** 5 of 5<br>+8.2 +9.2 +15.8 +17.0 +17.3 | -2.1 [-8.4, 4.3]<br>-0.8 -8.2 -1.6 -5.1 +5.4 | -8.7 [-22.4, 5.1]<br>-16.9 -18.0 -6.8 -11.0 +9.4 |
| 10 % | ToN-IoT | spread | **+14.1 [6.1, 22.1]** 5 of 5<br>+18.0 +19.6 +5.0 +9.5 +18.3 | -2.0 [-12.2, 8.2]<br>+0.8 -12.1 -7.7 -0.1 +9.0 | -6.5 [-21.7, 8.8]<br>-16.4 -22.0 +0.7 -2.0 +7.4 |
| 10 % | ToN-IoT | macro-F1 under attack | **-14.4 [-23.9, -4.9]** 4 of 5<br>-7.5 -6.7 -25.0 -18.0 -14.9 | +2.2 [-2.2, 6.5]<br>+5.4 +3.9 0.0 +4.4 -2.9 | **-13.0 [-20.3, -5.6]** 5 of 5<br>-12.0 -13.0 -5.5 -12.2 -22.1 |
| 10 % | ToN-IoT | left 225-256 | +0.3 [-1.5, 2.1]<br>-1.6 -0.4 +2.1 +0.2 +1.2 | +0.8 [-0.3, 1.9]<br>+1.0 +0.9 -0.6 +0.6 +1.9 | +0.6 [-2.4, 3.5]<br>-1.0 +1.1 -2.1 +4.2 +0.6 |

- **Separation: more damage on average, and very unequal between the sizes.** At 20 % the mean rises clearly on both datasets (+25.0 and +20.6). On 5G-NIDD the worst size loses 50.1 points more than in HS (5 of 5), the best size 0.8 more (no clear direction). On ToN-IoT it is 39.1 (**weak, 2 of 5**) and 7.7 (no clear direction). At 30 % on 5G-NIDD the worst size loses 28.7 more (**weak, 2 of 5**). The spread between the sizes grows clearly on both datasets, at 10 % too; at 20 % on ToN-IoT this is weak (1 of 5). Often two of the three sizes are hit (5G-NIDD seeds 42, 509 and 701, `fig_all_sizes.png`).
- **HeteroFL makes the sizes more alike.** At 20 % on 5G-NIDD the spread falls by 23.2 (clear, 5 of 5), the mean has no clear direction. At 10 % both fall clearly (spread -27.2, mean -7.7, 5 of 5 each). **On ToN-IoT the four finished seeds at 20 % disagree: -45.1, +9.2, +5.1, -27.4.** At 10 % there is no clear direction either. At 30 % the best size loses 24.9 points **more** than with ClusterFedAvg (clear, 5 of 5), the worst size about the same.
- After the attack, HeteroFL keeps clearly less damage on 5G-NIDD at 30 % (-12.2). On ToN-IoT this cannot be judged: runs collapsed, and when HeteroFL fails there, all three sizes are lost (section 11).
- Collapsed runs of five on ToN-IoT, 30 / 20 %: ClusterFedAvg 2 / 0, HeteroFL 2 / 1, FedRolex 2 / 2. Too few to compare.
- **FedRolex** loses less, clearly at 20 % on 5G-NIDD (-22.7), and there its macro-F1 under attack is also higher (+14.5). Everywhere else its low clean score applies: small damage is not robustness (section 3b).

**The gap between the sizes for every method (exploratory).** Means over the finished runs. Best and worst are chosen per run, so the gap is above zero by construction; HS shows how large it is without separation.

| Sign flip 20 %, HSM | 5G-NIDD: best / worst / gap | Gap minus ClusterFedAvg | ToN-IoT: best / worst / gap | Gap minus ClusterFedAvg |
|---|---:|---:|---:|---:|
| FedAvg in HS, 30 clients per size | 3.7 / 7.1 / 3.4 | - | 20.6 / 24.2 / 3.6 | - |
| ClusterFedAvg | 4.5 / 57.1 / 52.7 | - | 28.4 / 63.3 / 34.9 | - |
| HeteroFL | 6.1 / 35.6 / 29.4 | **-23.2 [-36.4, -10.0]** 5 of 5<br>-14.0 -25.6 -10.4 -34.6 -31.5 | 28.0 / 47.6 / 19.5 (n = 4) | -14.5 (n = 4)<br>- -45.1 +9.2 +5.1 -27.4 |
| FedRolex | 2.6 / 12.0 / 9.4 | **-43.3 [-51.8, -34.7]** 5 of 5<br>-53.1 -38.1 -35.5 -46.0 -43.6 | 12.5 / 31.6 / 19.1 (n = 3) | -10.9 (n = 3)<br>- -44.0 +15.6 -4.2 - |
| FedDF | 25.6 / 29.2 / 3.7 | **-49.0 [-62.3, -35.7]** 5 of 5<br>-59.3 -52.2 -31.1 -53.7 -48.7 | 46.9 / 58.7 / 11.8 (n = 4) | -17.4 (n = 4)<br>-22.4 - +3.5 -16.5 -34.2 |
| DC-FL (our method) | 18.7 / 22.0 / 3.3 | **-49.3 [-56.3, -42.3]** 5 of 5<br>-56.1 -49.3 -40.5 -50.8 -50.0 | 16.3 / 26.2 / 10.0 | **-25.0 [-43.9, -6.0]** 2 of 5<br>-20.8 -32.1 -3.3 -24.0 -44.8 |

- **Distillation makes the sizes more equal.** On 5G-NIDD the gap falls to 3.7 (FedDF) and 3.3 (DC-FL), as small as in HS. Both are clear and strong. On ToN-IoT it is clear only for DC-FL (weak, 2 of 5).
- **It can also spread a loss to all sizes.** With FedDF the best size on 5G-NIDD loses 25.6 points instead of 4.5, driven by seeds 42 (+34.2) and 211 (+71.9): no clear direction. At 10 % on ToN-IoT it is clear and strong: the best size loses 19.8 [8.5, 31.0] more with FedDF than with ClusterFedAvg (+22.9 +22.4 +5.2 +29.6 +18.8). Section 9 shows the same for DC-FL without validation. A small gap is therefore not a small loss.

- What speaks against it: (1) The methods differ in more than sharing. HeteroFL also gives the shared part 30 contributors, FedRolex moves its parts every round. (2) The worst size is chosen after the fact, so it lies above the mean by construction. HS is treated the same way, and there best and worst differ by only 3.4 points (5G-NIDD, 20 %). (3) ClusterFedAvg against FedAvg changes the number of clients and the data they hold together. (4) ToN-IoT has missing runs for HeteroFL and FedRolex.
- Safe: "With sign flipping at 20 % and non-IID data, training each size on its own ten clients cost 25 (5G-NIDD) and 21 (ToN-IoT) points more macro-F1 on average, and the loss was very unequal between the sizes. On 5G-NIDD, sharing parts of the model, as in HeteroFL, narrowed this gap but did not clearly lower the mean damage. On ToN-IoT the seeds disagreed." Do not write: "mainly unequal" (the mean rises too), "sharing protects", "sharing spreads the poison" as a proven cause, or "FedRolex is more robust".
- Place: beside the main figure (section 4b), as its explanation, labelled exploratory. It supports H1 and does not replace it (owner, 24 December). Tool: `tools/ids/ids_sharing.py`, `notebooks/ids_figure_sharing.ipynb`.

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
- With non-IID data only 1 of 24 comparisons is clear. Whether size or data decides for a client: section 6b.

## 6b. Is a client hurt because of its size or its data? (F3, exploratory)

**Answer.** Because of its data, as long as all clients train together (HS): two clients with the same size differ far more than one client with two sizes. When each size has its own ten clients (HSM), the size a client gets matters about as much on ToN-IoT with ClusterFedAvg and HeteroFL, but far less with FedDF and DC-FL. On 5G-NIDD we cannot separate the two in HSM.

Damage here is **accuracy** of the received model on the client's own rows, clean minus attacked, rounds 65-96. It is not macro-F1. 21 honest clients, averaged inside each run. Figure: `fig_f3_who.png`.

**HS, FedAvg, measured.** Every honest client was scored with all three sizes on the same rows, so size and data are crossed. "Same client, two sizes": mean difference in damage between two sizes. "Same size, two clients": mean difference between two clients. The first two columns are above zero by construction, so only the last one gets a verdict.

| Attack | Dataset | Same client, two sizes | Same size, two clients | Clients minus sizes |
|---|---|---:|---:|---:|
| Sign flip 30 % | 5G-NIDD | 5.6 [-1.0, 12.2]<br>13.7 7.1 5.6 0.9 0.8 | 23.2 [10.5, 35.9]<br>30.3 13.0 33.5 11.5 27.7 | **+17.6 [5.5, 29.7]** 4 of 5<br>+16.7 +5.8 +27.9 +10.6 +27.0 |
| Sign flip 30 % | ToN-IoT | 4.0 [3.0, 5.0]<br>4.3 2.8 3.6 4.8 4.6 | 34.1 [23.8, 44.4]<br>25.9 26.6 35.2 36.8 46.0 | **+30.1 [20.3, 39.8]** 5 of 5<br>+21.6 +23.8 +31.6 +32.0 +41.4 |
| Sign flip 20 % | 5G-NIDD | 1.1 [0.4, 1.7]<br>0.7 0.4 1.4 1.6 1.2 | 8.1 [2.7, 13.6]<br>5.8 2.6 14.2 10.1 7.8 | **+7.1 [2.1, 12.0]** 3 of 5<br>+5.1 +2.2 +12.8 +8.5 +6.6 |
| Sign flip 20 % | ToN-IoT | 3.7 [1.1, 6.2]<br>3.3 3.0 7.1 3.4 1.5 | 26.3 [13.6, 39.0]<br>21.9 15.8 41.3 31.9 20.6 | **+22.6 [12.0, 33.3]** 5 of 5<br>+18.7 +12.8 +34.2 +28.5 +19.1 |
| Sign flip 10 % | 5G-NIDD | 0.5 [0.0, 1.0]<br>0.3 0.2 0.2 1.1 0.5 | 2.4 [1.7, 3.2]<br>2.7 1.8 1.9 3.0 3.0 | **+2.0 [1.4, 2.5]** 5 of 5<br>+2.3 +1.5 +1.7 +1.8 +2.4 |
| Sign flip 10 % | ToN-IoT | 2.2 [0.1, 4.4]<br>1.0 1.6 5.3 1.8 1.4 | 16.3 [3.0, 29.6]<br>17.9 11.5 33.5 5.0 13.4 | **+14.0 [2.4, 25.7]** 2 of 5<br>+16.9 +9.9 +28.3 +3.2 +12.0 |
| Random flip 30 % | 5G-NIDD | 2.6 [1.2, 4.1]<br>1.4 1.7 3.3 4.2 2.5 | 9.3 [1.3, 17.3]<br>10.7 2.5 6.8 6.8 19.6 | +6.6 [-1.6, 14.9]<br>+9.2 +0.9 +3.5 +2.6 +17.1 |
| Random flip 30 % | ToN-IoT | 3.3 [1.9, 4.6]<br>2.6 2.2 2.7 4.7 4.1 | 12.5 [3.6, 21.4]<br>4.3 11.6 22.3 7.6 16.6 | **+9.2 [0.1, 18.3]** 1 of 5<br>+1.8 +9.4 +19.6 +2.9 +12.5 |
| Flip to Benign 30 % | 5G-NIDD | 1.3 [0.3, 2.3]<br>0.8 2.4 2.0 0.6 0.8 | 11.0 [4.4, 17.6]<br>6.1 11.3 19.4 11.4 6.7 | **+9.7 [3.6, 15.7]** 5 of 5<br>+5.3 +9.0 +17.3 +10.9 +5.9 |
| Flip to Benign 30 % | ToN-IoT | 1.6 [0.4, 2.8]<br>2.1 1.3 1.5 2.9 0.3 | 3.6 [0.5, 6.6]<br>3.0 2.5 5.4 6.6 0.4 | +2.0 [-0.2, 4.1]<br>+1.0 +1.2 +3.9 +3.7 +0.1 |
| Boosted flip 30 % | 5G-NIDD | 2.2 [0.3, 4.1]<br>3.7 1.7 0.4 1.3 3.9 | 33.0 [20.3, 45.8]<br>21.8 41.6 40.8 39.1 21.9 | **+30.9 [16.3, 45.4]** 5 of 5<br>+18.1 +39.9 +40.4 +37.9 +18.0 |
| Boosted flip 30 % | ToN-IoT | 1.8 [1.4, 2.2]<br>2.1 2.0 1.3 1.7 1.7 | 13.9 [11.1, 16.7]<br>14.2 12.9 13.8 17.3 11.1 | **+12.1 [9.2, 15.0]** 5 of 5<br>+12.1 +10.9 +12.5 +15.6 +9.4 |

- The data differ more than the sizes clearly in 8 of 12 attack settings on 5G-NIDD and 5 of 12 on ToN-IoT. The opposite is never clear in HS.
- With sign flipping, which client it is explains 94 to 100 % of the variation at 20 %, in every seed on both datasets.
- With IID data (HOM) all clients hold nearly the same rows, so only the size is left. It matters little for sign flipping (at most 1.3 points between the largest and the smallest loss of a client) and more for random flip 30 % on ToN-IoT (3 to 14 points).

**HSM.** Every client has one size, so size and data cannot be crossed by measurement. Comparing clients of the same and of different sizes, ClusterFedAvg on 5G-NIDD shows a clear size part with sign flip (20 %: +7.3 [0.3, 14.3], 1 of 5; 30 %: +5.3, clear). On ToN-IoT at 20 % it is +12.4 [-7.0, 31.8], no clear direction.

To cross them anyway, the damage is predicted: the share of each class in a client's rows times the recall that the model of each size lost. On ToN-IoT the prediction is good (median error 0.3 points, at most 1.7 in the runs used). FedDF with sign flip 20 % is above the limit of 2 points in one seed and is left out. **On 5G-NIDD the prediction fails (error up to 30 points), so there the question stays open for HSM.** The limit of 2 points was set after seeing the errors.

| ToN-IoT, HSM (predicted) | Method | Same client, two sizes | Same size, two clients |
|---|---|---:|---:|
| Sign flip 20 % | ClusterFedAvg | 43.4 [32.3, 54.4]<br>37.4 58.0 39.6 36.2 45.5 | 30.9 [23.2, 38.5]<br>31.0 20.3 34.7 32.8 35.5 |
| Sign flip 20 % | HeteroFL | 28.9 (n = 4)<br>- 18.6 38.5 30.9 27.6 | 28.8 (n = 4)<br>- 20.8 35.9 30.7 27.9 |
| Sign flip 20 % | FedRolex | 13.9 (n = 3)<br>- 13.0 14.0 14.6 - | 22.5 (n = 3)<br>- 15.8 27.5 24.1 - |
| Sign flip 20 % | FedDF | not used, error 2.3 | not used |
| Sign flip 20 % | DC-FL | 9.1 [2.8, 15.4]<br>13.6 14.8 7.4 7.2 2.5 | 17.2 [12.6, 21.8]<br>13.6 13.5 18.5 22.2 18.2 |
| Sign flip 10 % | ClusterFedAvg | 21.1 [13.9, 28.4]<br>21.8 11.5 27.1 23.0 22.4 | 19.2 [12.0, 26.4]<br>18.6 10.0 26.0 21.1 20.2 |
| Sign flip 10 % | HeteroFL | 17.0 [8.3, 25.7]<br>14.9 6.0 20.3 19.4 24.3 | 16.4 [7.7, 25.0]<br>13.9 7.0 26.2 16.2 18.5 |
| Sign flip 10 % | FedRolex | 11.0 [5.0, 17.0]<br>9.7 4.9 13.0 9.4 18.0 | 12.5 [5.0, 19.9]<br>9.4 5.9 22.0 11.5 13.6 |
| Sign flip 10 % | FedDF | 3.5 [0.3, 6.7]<br>2.6 2.0 8.1 2.3 2.6 | 26.5 [15.1, 37.9]<br>29.3 20.6 36.4 32.4 13.8 |
| Sign flip 10 % | DC-FL | 7.3 [-4.2, 18.9]<br>1.1 1.2 22.0 11.3 1.1 | 14.8 [10.9, 18.7]<br>15.4 10.6 19.2 13.7 15.1 |
| Random flip 30 % | ClusterFedAvg | 19.2 [14.1, 24.4]<br>18.1 12.7 23.7 21.3 20.4 | 18.7 [13.6, 23.8]<br>16.8 13.3 19.6 19.3 24.5 |
| Random flip 30 % | HeteroFL | 17.3 [10.1, 24.6]<br>16.6 12.7 24.5 10.8 22.0 | 17.4 [9.4, 25.3]<br>16.1 13.3 19.7 10.7 27.2 |
| Random flip 30 % | FedRolex | 13.7 [9.8, 17.6]<br>15.0 13.6 13.7 8.7 17.3 | 15.8 [9.3, 22.3]<br>14.2 14.3 19.8 8.8 22.1 |
| Random flip 30 % | FedDF | 4.2 [0.8, 7.5]<br>1.9 2.8 8.8 4.4 2.9 | 18.7 [8.5, 28.8]<br>12.1 16.0 21.8 11.9 31.4 |
| Random flip 30 % | DC-FL | 1.7 [0.5, 2.9]<br>1.3 0.8 2.6 0.9 2.8 | 15.7 [7.2, 24.2]<br>19.9 15.2 24.8 10.7 7.8 |

- ClusterFedAvg, sign flip 20 %: one client would lose 43.4 points more or less with another size, against 3.7 in HS (+39.7 [27.6, 51.8], 5 of 5). Two clients of one size differ by 30.9, against 26.3 in HS (no clear direction). So the size part is what mixed sizes add.
- The size alone explains 9 to 28 % of the variation in four seeds (72 % in seed 211), the client alone 4 to 33 %. The rest, 24 to 61 %, is the combination: each size loses other classes, and a client is hurt if it holds them.
- **Distillation makes the sizes alike, not the clients.** With FedDF and DC-FL the choice of size matters far less (1.7 to 9.1 points), but two clients still differ by 15 to 27. This fits section 5b.

- What speaks against it: (1) In HSM a size also stands for the ten clients that train together, so "size" is size and group in one. Neither the size alone (HS) nor the split alone (HM, sign flip 20 %: 0.3 points) gives a large effect, which points to the data inside the groups. It does not prove it. The same three groups with equal sizes would be needed, which we did not run. This is a limit of the study and is in no plan (owner, 24 December). (2) The three sizes are three widths of one architecture. Larger differences are not tested. (3) The HSM numbers are predicted. (4) Accuracy on own rows hides rare classes.
- **5G-NIDD: the clients' own rows underrate the attack.** With flip to Benign 30 % in HS, honest clients that hold at least half UDPFlood lose 18.5 [4.2, 32.8] points on their own rows, while the recall lost on the development set would give 41.5 [20.0, 63.0]. Their UDPFlood rows are easier for the poisoned model than those of the development set. Why is not measured. A likely reason: fewer of the clients' UDPFlood rows look like Benign ones (73 % against 98 %, section 3d). Client accuracy on 5G-NIDD must not be read as the missed-attack rate.
- Safe: "When all clients trained one common model size, the damage of a client depended on its data and hardly on the size: with 20 % sign flipping on ToN-IoT, two clients with the same size differed by 26 points of accuracy, one client with two sizes by 4." Do not write: "size does not matter", or that the data inside the size groups are the proven cause in HSM.
- Place (owner, 24 December): one sentence in the main text where we say who pays, figure and tables in the appendix. Tool: `tools/ids/ids_who.py`, `notebooks/ids_figure_who.ipynb`.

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

## 7b. Which classes are lost, and are they the rare ones? (F4, exploratory)

**Answer.** With IID data, yes: 38 of 44 lost classes are rare. With non-IID data, no: the fall goes with how much of the class attackers own, not with how rare it is. With sign flipping, though, most lost classes are not owned by attackers.

**Definitions, pushed before the tool was run on the results** (commit 4f1a523). Some class results were known before (ICMPFlood, the attacked classes, the classes behind the collapses), so this stays exploratory.
- **Rare:** below 2 % of all training rows. The shares are the same in every seed and split, and both datasets have a gap there: 5G-NIDD has five classes up to 1.649 % and then 6.014 %, ToN-IoT has one at 0.504 % and then 9.434 %. So on ToN-IoT "rare" is one class, mitm.
- **Owned:** attackers hold more than half of the class's rows among the clients that train the model: all 30 for FedAvg, the ten of the size for ClusterFedAvg.
- **Lost:** recall in rounds 65-96 falls by at least 50 points against the run's own clean model. A class with a clean recall below 50 % counts as not learned and cannot be lost.

Figure: `fig_f4_lost.png`. Recall and precision, clean and attacked, for every class, method, size and seed: `F4_CLASSES.md`.

5G-NIDD. Entries: random flip 30 % / sign flip 20 % / sign flip 30 %, lost size models. In brackets: size models of 15 whose clean model had learned the class.

| Class | Share of the training rows | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM ClusterFedAvg |
|---|---:|---:|---:|---:|---:|
| ICMPFlood (rare) | 0.095 % | 7 / 0 / 0 (14) | 8 / 0 / 0 (14) | 3 / 0 / 4 (13) | 2 / 1 / 5 (7) |
| SYNFlood (rare) | 0.800 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 0 / 2 (15) | 1 / 4 / 6 (12) |
| UDPScan (rare) | 1.305 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 6 / 0 / 5 (15) | 3 / 7 / 7 (12) |
| SYNScan (rare) | 1.648 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 0 / 3 (15) | 3 / 4 / 6 (13) |
| TCPConnectScan (rare) | 1.649 % | 1 / 0 / 1 (11) | 1 / 2 / 2 (8) | 0 / 0 / 0 (0) | 2 / 2 / 3 (3) |
| SlowrateDoS | 6.014 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 6 / 3 / 9 (15) | 5 / 6 / 8 (11) |
| HTTPFlood | 11.581 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 0 / 4 (15) | 5 / 4 / 8 (15) |
| UDPFlood | 37.615 % | 0 / 0 / 0 (14) | 0 / 0 / 0 (14) | 0 / 0 / 3 (15) | 1 / 6 / 7 (14) |
| Benign | 39.291 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 1 / 0 / 3 (15) | 4 / 5 / 4 (15) |

ToN-IoT. Entries: random flip 30 % / sign flip 20 % / sign flip 30 %, lost size models. In brackets: size models of 15 whose clean model had learned the class.

| Class | Share of the training rows | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM ClusterFedAvg |
|---|---:|---:|---:|---:|---:|
| mitm (rare) | 0.504 % | 7 / 0 / 2 (14) | 6 / 0 / 1 (14) | 0 / 0 / 0 (0) | 1 / 1 / 1 (2) |
| ransomware | 9.434 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 9 / 9 (15) | 3 / 8 / 8 (15) |
| xss | 9.466 % | 0 / 0 / 0 (15) | 0 / 0 / 1 (15) | 0 / 3 / 9 (15) | 1 / 9 / 5 (15) |
| password | 9.473 % | 1 / 0 / 0 (15) | 1 / 0 / 1 (15) | 0 / 2 / 3 (13) | 2 / 3 / 4 (10) |
| scanning | 9.476 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 2 / 6 (15) | 0 / 5 / 2 (14) |
| backdoor | 9.558 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 6 / 3 (12) | 2 / 6 / 4 (12) |
| ddos | 9.627 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 7 / 6 (15) | 3 / 8 / 7 (15) |
| injection | 9.633 % | 1 / 0 / 0 (15) | 1 / 0 / 0 (15) | 6 / 7 / 12 (15) | 3 / 7 / 4 (11) |
| dos | 9.652 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 0 / 3 (15) | 1 / 8 / 5 (15) |
| normal | 23.177 % | 0 / 0 / 0 (15) | 0 / 0 / 0 (15) | 0 / 0 / 3 (15) | 0 / 5 / 5 (15) |

- **HOM and HM:** with random flip 30 %, sign flip 20 % and 30 % together, 22 of 22 lost classes on 5G-NIDD and 16 of 22 on ToN-IoT are rare. HOM and HM share seeds, data and attackers and give nearly the same picture, so they are no two proofs.
- **Non-IID data cost rare classes before any attack.** The clean model learned the rare classes of 5G-NIDD in 70 of 75 cases in HOM, 58 in HS and 47 in HSM (ClusterFedAvg), and mitm in 14, 0 and 2 of 15. A rare class that was never learned cannot be lost, so counting losses alone would make non-IID data look better than they are.

**Two reasons, kept apart.** Mean difference in the fall of recall (points). Rarity: rare minus common classes, both not owned. Ownership: owned minus not owned. HSM is ClusterFedAvg. Second line: the five seeds. "x of 5" as in section 4c.

| Attack | Dataset | Rarity, HOM | Rarity, HSM | Ownership, common classes, HSM | Ownership, rare classes, HSM |
|---|---|---:|---:|---:|---:|
| Sign flip 30 % | 5G-NIDD | **+5.8 [4.2, 7.3]** 5 of 5<br>+6.9 +6.0 +6.6 +5.8 +3.7 | -5.8 [-28.9, 17.2]<br>-4.3 +25.3 -21.6 -17.3 -11.4 | **+48.1 [25.8, 70.4]** 5 of 5<br>+62.6 +56.8 +17.9 +45.6 +57.6 | **+33.2 [12.0, 54.4]** 5 of 5<br>+29.8 +12.1 +48.3 +23.3 +52.7 |
| Sign flip 30 % | ToN-IoT | **+25.0 [12.6, 37.4]** 5 of 5<br>+28.4 +20.3 +18.0 +17.2 +41.0 | -22.6 (n = 3)<br>- - -4.4 -39.1 -24.3 | +29.7 (n = 3)<br>- - +23.8 +15.6 +49.6 | -25.3 (n = 2)<br>- - -45.3 -5.2 - |
| Sign flip 20 % | 5G-NIDD | **+4.2 [2.3, 6.1]** 5 of 5<br>+5.9 +4.7 +4.0 +4.7 +1.7 | -3.4 [-24.2, 17.3]<br>-10.9 +15.4 -11.8 -22.7 +12.8 | **+53.4 [24.7, 82.2]** 5 of 5<br>+43.0 +89.0 +30.0 +42.2 +63.0 | +34.7 [-1.6, 70.9]<br>+47.7 +74.2 +31.3 +25.3 -5.1 |
| Sign flip 20 % | ToN-IoT | **+11.7 [8.0, 15.4]** 5 of 5<br>+12.2 +13.2 +6.9 +11.4 +14.9 | **-27.8 [-46.9, -8.7]** 4 of 5<br>-33.3 -7.8 -23.0 -25.1 -49.9 | **+30.0 [8.2, 51.8]** 2 of 5<br>+6.1 +34.8 +49.5 +18.4 +41.2 | -10.8 (n = 3)<br>-1.8 -25.4 - -5.2 - |
| Random flip 30 % | 5G-NIDD | **+8.7 [3.3, 14.1]** 5 of 5<br>+6.2 +12.5 +7.2 +13.9 +3.7 | +2.0 [-7.6, 11.7]<br>+7.0 +8.2 -9.4 -2.7 +7.0 | **+68.0 [46.0, 90.0]** 5 of 5<br>+82.3 +61.2 +41.8 +68.8 +85.7 | **+43.5 [20.5, 66.5]** 5 of 5<br>+49.1 +14.1 +50.2 +40.0 +64.0 |
| Random flip 30 % | ToN-IoT | **+31.7 [7.4, 55.9]** 1 of 5<br>+48.4 +50.9 +31.6 +3.1 +24.3 | +4.1 [-8.0, 16.3]<br>-6.2 +11.2 +16.8 -3.6 +2.5 | **+30.7 [15.8, 45.5]** 5 of 5<br>+12.7 +36.9 +28.8 +29.9 +45.1 | -4.5 (n = 4)<br>+15.8 -13.3 -20.6 +0.1 - |

- **Rarity** is clear in HOM in all six cases. There attackers own the same part of every class, so ownership cannot be the reason. In HSM rarity never makes the fall clearly larger.
- **Ownership** makes the fall larger in HSM in every complete case for the common classes, by 30 to 68 points. On ToN-IoT at 20 % this is weak (2 of 5), and with random flip strong.
- Check added later, with learned classes only (a class that was never learned cannot fall):

| Attack | Dataset | Rarity, HOM | Ownership, common classes, HSM | Ownership, rare classes, HSM |
|---|---|---:|---:|---:|
| Sign flip 30 % | 5G-NIDD | **+5.2 [3.1, 7.3]** 5 of 5 | **+42.9 [23.4, 62.4]** 5 of 5 | **+56.0 [25.9, 86.2]** 5 of 5 |
| Sign flip 30 % | ToN-IoT | **+25.4 [13.4, 37.3]** 5 of 5 | +34.4 (n = 3) | - |
| Sign flip 20 % | 5G-NIDD | **+4.0 [2.1, 5.9]** 5 of 5 | **+48.9 [16.4, 81.3]** 4 of 5 | +65.7 (n = 4) |
| Sign flip 20 % | ToN-IoT | **+12.3 [8.4, 16.2]** 5 of 5 | **+34.9 [12.3, 57.5]** 5 of 5 | - |
| Random flip 30 % | 5G-NIDD | **+8.6 [4.5, 12.8]** 5 of 5 | **+65.9 [47.5, 84.4]** 5 of 5 | +68.3 [13.7, 122.8] |
| Random flip 30 % | ToN-IoT | **+33.2 [12.5, 54.0]** 5 of 5 | **+29.0 [17.0, 41.0]** 5 of 5 | - |

**How far does ownership go?**

| Attack | Dataset | Condition | Owned: lost of learned | Not owned: lost of learned | Part of the lost classes that is owned | Rank correlation of the fall with ownership | with the share of the class |
|---|---|---|---:|---:|---:|---:|---:|
| Sign flip 30 % | 5G-NIDD | HS | 10 of 12 | 23 of 106 | 30 % of 33 | **+0.45 [0.05, 0.84]** | +0.05 [-0.44, 0.54] |
| Sign flip 30 % | 5G-NIDD | HSM | 22 of 23 | 32 of 79 | 41 % of 54 | **+0.53 [0.29, 0.76]** | -0.14 [-0.45, 0.18] |
| Sign flip 30 % | ToN-IoT | HS | 12 of 15 | 42 of 115 | 22 % of 54 | **+0.58 [0.38, 0.78]** | -0.15 [-0.46, 0.15] |
| Sign flip 30 % | ToN-IoT | HSM | 16 of 16 | 29 of 56 | 36 % of 45 | +0.64 (n = 3) | +0.03 (n = 3) |
| Sign flip 20 % | 5G-NIDD | HS | 0 of 3 | 3 of 115 | 0 % of 3 | **+0.43 [0.22, 0.65]** | +0.18 [-0.16, 0.52] |
| Sign flip 20 % | 5G-NIDD | HSM | 10 of 10 | 29 of 92 | 26 % of 39 | **+0.38 [0.20, 0.57]** | -0.05 [-0.37, 0.28] |
| Sign flip 20 % | ToN-IoT | HS | 0 of 0 | 36 of 130 | 0 % of 36 | **+0.67 [0.46, 0.89]** | -0.18 [-0.48, 0.11] |
| Sign flip 20 % | ToN-IoT | HSM | 16 of 17 | 44 of 107 | 27 % of 60 | **+0.60 [0.32, 0.88]** | +0.07 [-0.03, 0.16] |
| Random flip 30 % | 5G-NIDD | HS | 7 of 12 | 9 of 106 | 44 % of 16 | **+0.42 [0.05, 0.79]** | -0.02 [-0.34, 0.31] |
| Random flip 30 % | 5G-NIDD | HSM | 21 of 23 | 5 of 79 | 81 % of 26 | **+0.52 [0.17, 0.86]** | -0.11 [-0.27, 0.04] |
| Random flip 30 % | ToN-IoT | HS | 3 of 15 | 3 of 115 | 50 % of 6 | **+0.50 [0.16, 0.84]** | +0.02 [-0.25, 0.29] |
| Random flip 30 % | ToN-IoT | HSM | 9 of 27 | 7 of 97 | 56 % of 16 | **+0.65 [0.50, 0.80]** | +0.03 [-0.20, 0.27] |

- The rank correlation is taken inside each run over the learned classes. Over sign flip and random flip at 10, 20 and 30 %, in HS and HSM, it is clearly positive with ownership in 21 of 23 complete cases, and never clear with the share of the class. Bold is clear.
- **Ownership is not needed for a loss.** With sign flip 20 % in HSM 74 % (5G-NIDD) and 73 % (ToN-IoT) of the lost classes are not owned by attackers. With random flip on 5G-NIDD only 19 %. This fits flipped labels that hit the classes attackers own, and sign flipping that also damages the rest of the model.
- The limits do not change this: with 30 or 70 points for "lost" the pattern stays. With 30 % instead of 50 % ownership more classes count as owned and fewer of them are lost.
- **Precision:** with sign flipping in HSM most lost classes also have a precision below 10 % (22 of 39 and 37 of 60 at 20 %), so the model hardly names them any more, or names them wrongly. Other classes keep their recall but lose precision, which fits that they take the traffic of the lost ones: at 20 % SYNFlood and Benign on 5G-NIDD, scanning, ransomware, password and ddos on ToN-IoT.
- **Targeted flips** lose the class they name and almost nothing else. Boosted flip: UDPFlood in 14 of 14 (HOM), 14 of 15 (HS) and 12 of 14 (HSM) size models, ddos in 15, 12 and 8 of 15. The plain flip to Benign: UDPFlood in 2, 6 and 7, ddos in 0, 0 and 4.

**Where the methods differ**

1. **Large can keep a rare class that the method then removes.** ICMPFlood (0.095 %), HM, 5G-NIDD, random flip 30 %. Seeds in brackets:

| Method, HM, 5G-NIDD | Size | Recall clean | Recall attacked | Precision clean | Precision attacked | Fall in recall minus ClusterFedAvg |
|---|---|---|---|---|---|---:|
| ClusterFedAvg | Small | **80** (0 100 100 100 100) | **0** (0 0 0 0 0) | **74** (0 79 97 97 97) | **0** (0 0 0 0 0) | - |
| ClusterFedAvg | Medium | **100** (100 100 100 100 100) | **32** (46 28 64 24 0) | **94** (96 96 91 95 92) | **76** (100 100 79 100 0) | - |
| ClusterFedAvg | Large | **100** (100 100 100 100 100) | **100** (100 100 100 100 100) | **95** (97 95 92 95 96) | **93** (100 96 93 94 83) | - |
| HeteroFL | Small | **89** (45 100 100 100 100) | **0** (0 0 0 0 0) | **85** (98 91 98 44 94) | **0** (0 0 0 0 0) | +9.0 [-16.1, 34.1] |
| HeteroFL | Medium | **100** (100 100 100 100 100) | **31** (0 86 0 0 68) | **96** (94 93 97 96 99) | **59** (0 97 0 100 99) | +1.6 [-73.8, 77.0] |
| HeteroFL | Large | **100** (100 100 100 100 100) | **93** (100 100 99 68 100) | **94** (95 93 91 96 93) | **85** (99 99 86 45 93) | +6.7 [-11.0, 24.3] |
| FedRolex | Small | **13** (19 17 13 2 15) | **0** (0 0 0 0 0) | **62** (92 27 91 30 71) | **0** (0 0 0 0 0) | -66.9 [-126.7, -7.1] |
| FedRolex | Medium | **56** (48 69 65 59 39) | **1** (0 3 0 0 0) | **90** (91 91 94 88 88) | **16** (0 80 0 0 0) | -12.0 [-52.1, 28.1] |
| FedRolex | Large | **100** (100 100 100 100 100) | **14** (0 57 0 14 0) | **95** (96 96 94 93 97) | **40** (0 100 0 99 0) | **+85.8 [55.1, 116.4]** 5 of 5 |
| FedDF | Small | **100** (100 100 100 100 100) | **0** (0 0 0 0 0) | **95** (97 93 94 92 97) | **0** (0 0 0 0 0) | +20.0 [-35.5, 75.5] |
| FedDF | Medium | **100** (100 100 100 100 100) | **0** (0 0 0 0 0) | **93** (94 92 92 93 95) | **0** (0 0 0 0 0) | +32.4 [2.6, 62.3] |
| FedDF | Large | **100** (100 100 100 100 100) | **0** (0 0 0 0 0) | **84** (43 92 98 93 92) | **0** (0 0 0 0 0) | **+100.0 [100.0, 100.0]** 5 of 5 |
| DC-FL | Small | **100** (100 100 100 100 100) | **0** (0 0 0 0 0) | **92** (90 77 97 96 98) | **0** (0 0 0 0 0) | +20.0 [-35.5, 75.5] |
| DC-FL | Medium | **100** (100 100 100 100 100) | **4** (22 0 0 0 0) | **88** (91 56 98 96 99) | **20** (100 0 0 0 0) | +28.0 [-0.3, 56.3] |
| DC-FL | Large | **100** (100 100 100 100 100) | **7** (36 0 0 0 0) | **88** (91 59 97 96 99) | **20** (100 0 0 0 0) | **+92.7 [72.6, 112.9]** 5 of 5 |
| DC-FL without validation | Small | **89** (77 66 100 100 100) | **0** (0 0 0 0 0) | **97** (100 100 91 95 100) | **0** (0 0 0 0 0) | +8.5 [-42.3, 59.3] |
| DC-FL without validation | Medium | **100** (100 100 100 100 100) | **60** (26 70 95 6 100) | **97** (97 99 95 96 97) | **81** (87 99 99 77 41) | -27.1 [-88.6, 34.4] |
| DC-FL without validation | Large | **100** (100 100 100 100 100) | **100** (100 100 100 100 100) | **95** (97 95 92 95 96) | **93** (100 96 93 94 83) | +0.0 [0.0, 0.0] |

- With separate models (ClusterFedAvg) and with HeteroFL, Large keeps ICMPFlood while Small always loses it. With FedDF and DC-FL Large loses it too, clear and strong. **FedRolex does the same without any distillation** (Large +85.8, strong), so the loss is not special to server training.
- DC-FL without validation keeps it in Large by construction: Large always teaches and is never taught.
- **It is not a rule for rare classes.** On ToN-IoT, HM, random flip 30 %, the Medium model loses 37.7 [11.9, 63.6] points less of mitm (0.504 %) with FedDF than with ClusterFedAvg (moderate). This fits H2, where FedDF costs damage on 5G-NIDD and saves it on ToN-IoT.
- It depends on the attack. With sign flip 30 % in HM, FedDF keeps ICMPFlood in all sizes and seeds (recall 100), while Small falls to 32 with HeteroFL and to 4 with FedRolex (clean 89 and 13).
- At 20 % random flip FedDF still loses it in all sizes and seeds. At 10 % the seeds disagree.

2. **With distillation a lost class is usually lost by all sizes.** Lost classes in HSM: lost by all three sizes, of those lost by at least one:

| HSM | ClusterFedAvg | HeteroFL | FedRolex | FedDF | DC-FL |
|---|---:|---:|---:|---:|---:|
| Sign flip 30 %, 5G-NIDD | 2 of 40 | 9 of 31 | 1 of 13 | 15 of 16 | 12 of 18 |
| Sign flip 30 %, ToN-IoT | 4 of 26 (2 collapsed) | 7 of 26 (2 collapsed) | 2 of 15 (2 collapsed) | 25 of 32 (1 collapsed) | 9 of 21 (1 collapsed) |
| Sign flip 20 %, 5G-NIDD | 1 of 29 | 2 of 19 | 0 of 3 | 10 of 11 | 7 of 9 |
| Sign flip 20 %, ToN-IoT | 1 of 41 | 5 of 28 (1 collapsed) | 1 of 7 (2 collapsed) | 15 of 26 (1 collapsed) | 4 of 12 |
| Random flip 30 %, 5G-NIDD | 0 of 22 | 0 of 23 | 0 of 5 | 8 of 10 | 11 of 12 |
| Random flip 30 %, ToN-IoT | 0 of 15 | 0 of 13 | 0 of 7 | 4 of 6 | 3 of 4 |

- Random flip 30 % and sign flip 20 % together: ClusterFedAvg 2 of 107, HeteroFL 7 of 83, FedRolex 1 of 22, FedDF 37 of 53, DC-FL 25 of 37. This is the class view of section 5b: distillation makes the sizes alike.
- FedRolex loses the fewest classes, but it also learns fewer: its clean model misses the rare ones (section 3b).
- DC-FL loses fewer classes than ClusterFedAvg with sign flip 20 % on ToN-IoT (7.4 fewer size models per run, clear and strong). On 5G-NIDD there is no clear direction. FedDF did not lose fewer: no clear direction on 5G-NIDD (-1.6 [-13.8, 10.6]), and on ToN-IoT 4 more in the four finished runs.

- What speaks against it: (1) Attackers who own a class also leave few honest rows of it. Among classes with at least 2 % of the rows of their group the ownership effect stays (sign flip 20 % +51.1 and +35.5, random flip 30 % +61.9 and +30.3, all clear), but "wrong rows added" and "right rows missing" are not separated. (2) Ownership follows from the random split and is not set by us, so this is a pattern and no proof. The groups with high ownership are the same in every attack. (3) On ToN-IoT rarity rests on one class. (4) The limits 2, 50 and 50 are choices. (5) 5G-NIDD development records differ from the clients' rows (section 6b). (6) Collapsed runs are missing on ToN-IoT.
- Safe: "With IID data the lost classes were almost always the rare ones. With non-IID data and one model per size, a class was lost far more often when attackers held most of its rows: with 30 % random label flipping on 5G-NIDD in 21 of 23 cases, against 5 of 79 otherwise. How rare the class was showed no clear direction." Do not write: "poisoning erases rare classes" without the condition, "only classes owned by attackers are lost", or "distillation erases rare classes" (FedRolex does it too, with sign flipping FedDF kept ICMPFlood, and on ToN-IoT it lost less of mitm).
- Place: one paragraph in the main text beside "who pays", with panels b and c if space allows; the rest and `F4_CLASSES.md` in the appendix. It gives the reason behind H2 on 5G-NIDD. Tool: `tools/ids/ids_lost.py`, `notebooks/ids_figure_lost.ipynb`.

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

**One more collapse, outside the main grid** (25 December): DC-FL without validation, ToN-IoT, seed 42, HSM, sign flip 30 %. It stopped four times in round 40; the last saved round is 39. Large explodes first, as in the other seed 42 runs whose first part is known: its largest weight is 15 in round 29, then 63, 340 and 9,100 in rounds 37 to 39, while Small stays at 4.0 and Medium at 1.5. The stop came from a loss that was no longer finite; the last saved weights still were (clarification in IDS-COLLAPSE-v1). It is the same group of clients and attackers, so it is no independent evidence.

**The same three groups also fail without a collapse** (exploratory, section 11, `fig_g2_failed_sizes.png`). ToN-IoT, ClusterFedAvg, 20 %, where no run collapsed: seed 42 Large, 211 Small and 701 Large end at 3.5, 1.7 and 1.7 % macro-F1, the other 12 size models recover. Seed 701 Large also fails at 30 %.
- What does not fit: at 30 % seed 307 Medium also fails with ClusterFedAvg and FedDF. It is not among the three groups. One HM run with IID data fails too (seed 211 Small, 30 %).
- These runs share clients and attackers with the collapsed ones, so this is no independent proof of the cause below.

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

## 9. H2: server training (registered, reported in full), and why it differs (exploratory)

Damage minus damage of ClusterFedAvg. Negative: less damage with server training. **DC-FL is our own method. The paper must say so.** Notation as in section 5, five seeds in `REGISTERED_H1_H2.md`.

**HM, 30 % (registered main):**

| Attack | Dataset | DC-FL (our method) | FedDF |
|---|---|---|---|
| Sign flip 30 % | 5G-NIDD | **+3.7 [0.5, 6.8]** 2 of 5 | +0.3 [-5.5, 6.1] |
| Random flip 30 % | 5G-NIDD | **+9.8 [4.4, 15.1]** 5 of 5 | **+6.4 [1.8, 11.1]** 2 of 5 |
| Flip to Benign 30 % | 5G-NIDD | +3.8 [-15.5, 23.0] | -1.8 [-29.7, 26.2] |
| Boosted flip 30 % | 5G-NIDD | +4.4 [-4.0, 12.8] | +0.6 [-4.3, 5.6] |
| Targeted flip 30 % | 5G-NIDD | +4.1 [-2.7, 10.9] | +1.1 [-5.9, 8.0] |
| Gaussian 30 % | 5G-NIDD | +1.9 [-2.1, 6.0] | +0.4 [-2.1, 2.8] |
| Sign flip 30 % | ToN-IoT | -3.6 [-9.3, 2.0] | +3.2 [-6.1, 12.4] |
| Random flip 30 % | ToN-IoT | **-4.1 [-6.4, -1.9]** 5 of 5 | **-8.5 [-11.8, -5.1]** 5 of 5 |
| Flip to Benign 30 % | ToN-IoT | **-0.1 [-0.1, 0.0]** 5 of 5 | -0.0 [-0.1, 0.0] |
| Boosted flip 30 % | ToN-IoT | +0.0 [-0.3, 0.4] | +0.3 [0.0, 0.5] |
| Targeted flip 30 % | ToN-IoT | +0.1 [-0.5, 0.6] | +0.2 [-0.4, 0.7] |
| Gaussian 30 % | ToN-IoT | -0.1 [-0.7, 0.4] | -0.1 [-0.6, 0.4] |

**HSM, every attack and share (registered secondary):**

| Attack | Dataset | DC-FL (our method) | FedDF |
|---|---|---|---|
| Sign flip 30 % | 5G-NIDD | -7.1 [-36.6, 22.5] | -1.8 [-32.4, 28.7] |
| Sign flip 20 % | 5G-NIDD | -10.2 [-31.0, 10.7] | -3.4 [-47.2, 40.5] |
| Sign flip 10 % | 5G-NIDD | -0.8 [-13.4, 11.8] | -12.8 [-27.6, 2.1] |
| Random flip 30 % | 5G-NIDD | +10.4 [-9.6, 30.4] | +5.7 [-5.8, 17.3] |
| Random flip 20 % | 5G-NIDD | +12.3 [-7.2, 31.9] | +6.7 [-6.4, 19.9] |
| Random flip 10 % | 5G-NIDD | +11.4 [0.1, 22.7] | +6.1 [-8.4, 20.5] |
| Flip to Benign 30 % | 5G-NIDD | -4.3 [-17.6, 8.9] | +0.0 [-26.5, 26.5] |
| Flip to Benign 20 % | 5G-NIDD | **-12.4 [-19.5, -5.4]** 5 of 5 | -1.9 [-24.1, 20.2] |
| Flip to Benign 10 % | 5G-NIDD | **-9.8 [-16.0, -3.7]** 5 of 5 | -8.4 [-26.4, 9.5] |
| Boosted flip 30 % | 5G-NIDD | -7.0 [-25.1, 11.2] | -2.9 [-10.4, 4.6] |
| Targeted flip 30 % | 5G-NIDD | -6.8 [-15.2, 1.6] | +2.9 [-0.4, 6.3] |
| Gaussian 30 % | 5G-NIDD | -1.9 [-12.8, 9.0] | +5.3 [-2.5, 13.2] |
| Sign flip 30 % | ToN-IoT | smallest **-23.5 [-42.8, -4.1]** 2 of 5; largest -8.1 [-33.3, 17.2] | smallest +8.7 [-1.6, 19.1]; largest **+18.6 [9.2, 28.0]** 5 of 5 |
| Sign flip 20 % | ToN-IoT | **-23.5 [-34.1, -12.8]** 5 of 5 | smallest +14.9 [-3.2, 33.1]; largest +16.1 [-4.4, 36.6] |
| Sign flip 10 % | ToN-IoT | **-8.5 [-16.3, -0.7]** 1 of 5 | **+12.1 [3.7, 20.5]** 4 of 5 |
| Random flip 30 % | ToN-IoT | -3.2 [-11.4, 5.1] | -2.5 [-9.7, 4.6] |
| Random flip 20 % | ToN-IoT | -4.4 [-12.7, 3.9] | -2.3 [-8.7, 4.1] |
| Random flip 10 % | ToN-IoT | **-5.4 [-7.9, -2.9]** 5 of 5 | -2.8 [-6.2, 0.6] |
| Flip to Benign 30 % | ToN-IoT | -2.8 [-5.3, -0.3] | -1.0 [-3.2, 1.2] |
| Flip to Benign 20 % | ToN-IoT | -1.3 [-2.7, 0.1] | -0.3 [-1.6, 1.0] |
| Flip to Benign 10 % | ToN-IoT | -1.0 [-2.3, 0.3] | -0.6 [-1.3, 0.2] |
| Boosted flip 30 % | ToN-IoT | **-3.8 [-6.6, -1.1]** 4 of 5 | +1.0 [-1.4, 3.4] |
| Targeted flip 30 % | ToN-IoT | -1.7 [-6.1, 2.7] | -1.4 [-3.3, 0.6] |
| Gaussian 30 % | ToN-IoT | -1.1 [-3.7, 1.4] | -0.3 [-2.3, 1.8] |

- Smallest and largest: collapsed runs counted so that the difference is smallest or largest (IDS-COLLAPSE-v1). ToN-IoT, sign flip 30 %: ClusterFedAvg lost seeds 42 and 211, DC-FL and FedDF seed 211. Sign flip 20 %: FedDF lost seed 211.
- DC-FL in HSM: less damage in 6 of 23 complete comparisons, more in none. FedDF did not show this. For DC-FL at 30 %, none of the three main attacks is clear. With sign flip 30 % on ToN-IoT seed 211 goes from -28.1 to +26.7, so the direction is **undecided**.
- FedDF in HSM: clear in 1 of 22 complete comparisons, and there it is worse (sign flip 10 %, ToN-IoT). With sign flip 30 % on ToN-IoT all seeds are positive with both values, but only the largest is clear.
- The two methods do not agree, and HM on 5G-NIDD goes the other way: random flip costs more with both.
- **Do not write** that server training protects in general. Safe: "The effect of server training depended on the method, the dataset and the attack. With both kinds of heterogeneity, our own method DC-FL lost less than ClusterFedAvg in six of 23 complete comparisons, but in none of the three main attacks at the registered 30 %. FedDF did not lose less, but on 5G-NIDD it often kept a higher macro-F1, in line with its higher clean macro-F1."

- **Why 5G-NIDD is worse:** distillation erases ICMPFlood. Recall change under random flip, mean of the sizes: FedDF -100, DC-FL -96, other methods -44 to -55. The means hide the sizes: with FedRolex, too, Large loses the class (section 7b). TCPConnectScan also falls (-25 and -51). Figure: `fig8_classes.png`.
- On ToN-IoT nearly every class is better protected.
- ICMPFlood is the rarest class of 5G-NIDD: 728 of 765,981 client rows (0.1 %). TCPConnectScan has 12,633 (1.6 %).
- DC-FL picks the Large teacher and accepts every model in only 9 to 59 % of the attacked rounds in HM and HSM with the main attacks, so validation does change its decisions. What that is worth: next part.

**After the attack stops (G2).** Damage left in HSM in rounds 225-256, minus ClusterFedAvg. Registered secondary measure. **No main claim** (owner, 24 December):

| Sign flip | Dataset | DC-FL (our method) | FedDF |
|---|---|---:|---:|
| 30 % | 5G-NIDD | **-17.0 [-28.1, -6.0]** 5 of 5<br>-8.4 -13.0 -11.5 -22.4 -30.0 | -7.7 [-27.5, 12.0]<br>+7.0 +10.1 -11.8 -17.0 -27.1 |
| 30 % | ToN-IoT | -20.4 (n = 3)<br>- - -35.1 -3.7 -22.6 | -11.7 (n = 3)<br>- - -7.9 -3.9 -23.2 |
| 20 % | 5G-NIDD | **-10.1 [-17.2, -3.0]** 4 of 5<br>-5.5 -14.8 -5.2 -17.6 -7.4 | -8.1 [-19.3, 3.1]<br>-3.7 +0.8 -17.3 -18.4 -1.9 |
| 20 % | ToN-IoT | -10.6 [-27.0, 5.7]<br>-26.1 -0.2 0.0 -2.9 -23.8 | -11.0 (n = 4)<br>-24.8 - +2.0 -0.7 -20.5 |
| 10 % | 5G-NIDD | -1.7 [-14.2, 10.7]<br>+0.2 +6.3 +1.8 -19.2 +2.3 | -1.1 [-11.4, 9.2]<br>+2.7 +7.2 -11.3 -8.6 +4.5 |
| 10 % | ToN-IoT | +0.7 [-2.4, 3.9]<br>-0.4 +4.8 -2.0 +0.4 +0.8 | +1.5 [-2.4, 5.3]<br>+1.3 +0.9 -1.4 -0.1 +6.7 |

- DC-FL has clearly less damage left than ClusterFedAvg on 5G-NIDD, -17.0 at 30 % (5 of 5) and -10.1 at 20 % (4 of 5). FedDF did not show this: no clear direction. The server keeps training on trusted data after the attack, so this is not recovery by the clients alone.
- Limits: on ToN-IoT there is no clear direction at 20 %, and runs collapsed at 30 %. On ToN-IoT DC-FL also has a failed size: seed 211 Small still loses 79.9 points at 20 %, while Medium and Large lose 1. Tool: `tools/ids/ids_recovery.py`.

**DC-FL with and without validation (E3, registered supplement to H2, `IDS-DCFL-V0-v1`).** DC-FL is our own method. This is one ablation at 30 % on IDS.

**Answer.** Validation did not protect in general. With random flip in HM on 5G-NIDD it cost damage.

With validation, the size with the highest validation accuracy teaches, and a model is delivered only if its validation accuracy does not drop. Without it, Large always teaches and every model is delivered. Damage in the main measure of each attack (macro-F1; missed attacks for the flip to Benign), each version against its own clean run. Positive difference: less damage with validation.

| | Attack | Dataset | Without validation | With validation | Without - with |
|---|---|---|---:|---:|---:|
| HM | Random flip 30 % | 5G-NIDD | **+7.7 [6.2, 9.3]** 5 of 5<br>+8.3 +5.8 +7.3 +8.3 +9.0 | **+16.4 [13.7, 19.2]** 5 of 5<br>+14.6 +15.2 +15.8 +20.2 +16.1 | **-8.7 [-11.4, -6.0]** 5 of 5<br>-6.3 -9.4 -8.6 -12.0 -7.2 |
| HM | Random flip 30 % | ToN-IoT | **+6.5 [3.4, 9.6]** 5 of 5<br>+6.0 +8.4 +9.4 +3.1 +5.3 | **+6.5 [3.0, 9.9]** 5 of 5<br>+5.8 +6.9 +10.8 +3.2 +5.6 | +0.0 [-1.3, 1.3]<br>+0.3 +1.5 -1.4 0.0 -0.3 |
| HM | Sign flip 30 % | 5G-NIDD | **+4.0 [2.0, 5.9]** 5 of 5<br>+4.9 +4.1 +5.9 +2.8 +2.0 | **+6.4 [3.6, 9.2]** 5 of 5<br>+4.9 +8.8 +9.0 +5.3 +4.1 | **-2.5 [-4.5, -0.4]** 1 of 5<br>-0.1 -4.7 -3.0 -2.5 -2.1 |
| HM | Sign flip 30 % | ToN-IoT | **+3.4 [2.3, 4.6]** 5 of 5<br>+2.4 +2.8 +3.9 +3.2 +4.7 | **+2.6 [1.9, 3.4]** 5 of 5<br>+2.1 +2.8 +2.3 +2.5 +3.6 | **+0.8 [0.0, 1.6]** 1 of 5<br>+0.4 +0.1 +1.6 +0.7 +1.1 |
| HM | Flip to Benign 30 % | 5G-NIDD | +10.7 [-7.9, 29.2]<br>+10.0 +4.4 +36.6 +0.7 +1.7 | +10.1 [-6.2, 26.3]<br>+0.9 +1.7 +31.7 +13.3 +2.7 | +0.6 [-9.6, 10.8]<br>+9.1 +2.7 +4.8 -12.6 -1.0 |
| HM | Flip to Benign 30 % | ToN-IoT | **+0.3 [0.2, 0.4]** 5 of 5<br>+0.4 +0.3 +0.2 +0.2 +0.3 | **+0.3 [0.2, 0.3]** 5 of 5<br>+0.3 +0.3 +0.3 +0.3 +0.3 | +0.0 [0.0, 0.1]<br>+0.1 0.0 0.0 0.0 0.0 |
| HSM | Random flip 30 % | 5G-NIDD | +14.0 [-4.6, 32.7]<br>+33.2 -4.6 +4.4 +23.7 +13.5 | **+30.3 [4.4, 56.2]** 2 of 5<br>+34.5 +15.4 +6.4 +34.7 +60.6 | -16.3 [-39.7, 7.1]<br>-1.3 -20.0 -2.0 -11.0 -47.1 |
| HSM | Random flip 30 % | ToN-IoT | **+10.8 [7.1, 14.5]** 5 of 5<br>+8.2 +14.7 +13.3 +9.3 +8.5 | **+9.7 [2.4, 16.9]** 2 of 5<br>+2.1 +18.1 +9.5 +11.4 +7.2 | +1.2 [-3.7, 6.0]<br>+6.1 -3.4 +3.7 -2.0 +1.3 |
| HSM | Sign flip 30 % | 5G-NIDD | **+36.6 [11.0, 62.2]** 3 of 5<br>+46.3 +21.0 +12.5 +64.5 +38.6 | **+36.5 [1.5, 71.5]** 2 of 5<br>+49.3 +60.1 +7.8 +4.4 +61.1 | +0.1 [-46.7, 46.8]<br>-3.0 -39.1 +4.7 +60.1 -22.5 |
| HSM | Sign flip 30 % | ToN-IoT | +59.0 (n = 4)<br>- +59.6 +48.5 +60.1 +67.6 | +39.5 (n = 4)<br>+28.6 - +47.5 +40.9 +41.1 | +15.6 (n = 3)<br>- - +1.0 +19.2 +26.5 |
| HSM | Flip to Benign 30 % | 5G-NIDD | +15.0 [-8.6, 38.7]<br>+1.7 +27.3 +42.7 +2.0 +1.4 | +21.0 [-8.7, 50.8]<br>-0.9 +42.7 +51.0 +7.3 +4.9 | -6.0 [-14.2, 2.2]<br>+2.6 -15.5 -8.3 -5.3 -3.5 |
| HSM | Flip to Benign 30 % | ToN-IoT | +4.5 [-2.9, 11.9]<br>+0.8 +13.9 +6.9 +0.9 0.0 | **+0.6 [0.0, 1.2]** 1 of 5<br>+0.5 +0.9 +1.3 0.0 +0.3 | +3.9 [-3.1, 10.9]<br>+0.3 +13.0 +5.7 +0.8 -0.3 |

- HM, 5G-NIDD: clearly less damage **without** validation for random flip (-8.7, strong) and sign flip (-2.5, weak). HM, ToN-IoT: only sign flip is clear (+0.8, weak). HSM: nothing is clear.
- Random flip, HM, 5G-NIDD, all numbers together: without validation the clean macro-F1 is 2.0 lower ([-3.3, -0.6], 94.3 against 96.2), and the macro-F1 under attack 6.7 higher ([3.3, 10.1], 5 of 5, 86.5 against 79.8). Missed attacks hardly change (-1.3 without, -0.4 with validation). False alarms rise by 8.1 and 8.5 points, with no clear difference between the versions.
- In rounds 225-256 the random-flip difference is gone (-0.3, no clear direction). For sign flip in HM on 5G-NIDD -1.0 [-1.7, -0.2] is left (weak).
- One run is missing in each version (ToN-IoT, HSM, sign flip 30 %): seed 211 with validation collapsed, and seed 42 without validation collapsed (section 8). Each version lost one run, so this comparison gets no direction, and neither version can be called safer from collapse.

**Link to H2.** Damage minus damage of ClusterFedAvg:

| HM, 30 % | Dataset | With validation | Without validation |
|---|---|---:|---:|
| Random flip 30 % | 5G-NIDD | **+9.8 [4.4, 15.1]** 5 of 5<br>+9.7 +8.5 +8.6 +16.9 +5.1 | +1.1 [-2.6, 4.7]<br>+3.4 -1.0 0.0 +4.9 -2.0 |
| Random flip 30 % | ToN-IoT | **-4.1 [-6.4, -1.9]** 5 of 5<br>-3.7 -3.7 -4.2 -7.0 -2.0 | **-4.1 [-6.8, -1.5]** 5 of 5<br>-3.5 -2.2 -5.7 -7.0 -2.3 |
| Sign flip 30 % | 5G-NIDD | **+3.6 [0.5, 6.8]** 2 of 5<br>+1.6 +7.6 +4.6 +3.0 +1.5 | +1.2 [-0.5, 2.8]<br>+1.5 +3.0 +1.5 +0.5 -0.6 |
| Sign flip 30 % | ToN-IoT | -3.6 [-9.3, 2.0]<br>-2.3 -11.7 -1.7 -1.5 -1.0 | -2.9 [-9.0, 3.3]<br>-1.9 -11.6 -0.1 -0.7 +0.1 |

- So the extra damage of DC-FL on 5G-NIDD (+9.8) is seen only in the version with validation. The advantage on ToN-IoT (-4.1) is there in both, so it does not come from validation.

**Possible reason (exploratory).** Recall in %, random flip, HM, 5G-NIDD, Small / Medium / Large:

| Class | ClusterFedAvg | DC-FL without validation | DC-FL with validation | FedDF |
|---|---:|---:|---:|---:|
| ICMPFlood | 0 / 32 / 100 | 0 / 60 / 100 | 0 / 4 / 7 | 0 / 0 / 0 |
| TCPConnectScan | 42 / 53 / 71 | 27 / 52 / 71 | 33 / 37 / 38 | 35 / 41 / 46 |

- Large keeps ICMPFlood in every seed when it is the teacher and is not taught by others. With validation, Small or Medium taught in 31 to 94 % of the rounds, and Large lost ICMPFlood completely in four of five seeds (36 0 0 0 0). The teacher is chosen by overall accuracy, which stays at 93 to 94 %: ICMPFlood is 0.1 % of the rows, so accuracy cannot show its loss.
- This fits but is no proof. Teacher choice and acceptance were switched off together. In seed 701 Large taught in 69 % of the rounds and still lost the class.

**A hint the other way (exploratory).** Sign flip 30 %, HSM, ToN-IoT: without validation 6 of 12 finished size models still lose at least 50 points of macro-F1 in rounds 225-256, all three sizes in seeds 211 and 701. With validation 0 of 12. The two versions miss different seeds (42 and 211), so only three seeds can be paired: +33.9, +3.7 and +63.6 points more damage left without validation. No verdict.
- Read with section 5b: distillation makes the sizes alike. Without validation the gap between the sizes is small here too (0.9 to 5.1), and a bad outcome then holds for all of them.

- Safe: "In an ablation of our own method DC-FL at 30 % attackers, validation did not reduce the damage in general. With random label flipping and IID data on 5G-NIDD it increased the damage by 9 points of macro-F1. The clean macro-F1 was 2.0 points higher with validation, but the macro-F1 under attack was 6.7 points lower (HM, random flip 30 %)." Do not write: "validation protects DC-FL", "DC-FL is better without validation", or that the teacher choice is the proven reason.
- Place: two sentences in the H2 section, table in the appendix. Tools: `tools/ids/ids_dcfl.py` reads the runs, `tools/ids/ids_validation.py` checks them against the main files and adds the links.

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

## 11. What remains after the attack stops? (G2)

**Answer.** Only sign flipping leaves lasting damage, and almost only with both kinds of heterogeneity (HSM). Damage from non-IID data alone can be just as large when the attack stops, but it nearly disappears.

The attack stops after round 96. All clients then train honestly until round 256. Damage is always against the run's own clean model. Label: impact (rounds 65-96), residual (225-256) and recovery = impact minus residual are **registered secondary**. Damage at the stop (rounds 89-96), the 10-point count and the comparisons between conditions are **exploratory**. Figure: `fig_g2_recovery.png`, one mark per run.

**Runs with 10 points or more left in rounds 225-256.** All methods, both datasets. Collapsed runs have no recovery and are counted separately.

| Sign flip | HOM | HM | HS | HSM |
|---|---:|---:|---:|---:|
| 30 % | 0 of 10 | 1 of 50 | 1 of 10 | 17 of 42, and 8 collapsed |
| 20 % | 0 of 10 | 0 of 50 | 0 of 10 | 10 of 46, and 4 collapsed |
| 10 % | 0 of 10 | 0 of 50 | 0 of 10 | 3 of 50 |

- Together (HM and HSM hold five methods, HOM and HS one, so do not compare these counts directly; see like with like below): HOM 0 of 30, HM 1 of 150, HS 1 of 30, HSM 30 of 138 finished runs, and 12 collapsed (all ToN-IoT).
- ClusterFedAvg in HSM is worst: at 30 % 7 of 8 finished runs, two more collapsed; at 20 % 6 of 10.
- The two exceptions: HM ClusterFedAvg seed 211 on ToN-IoT (30.4 left of 29.7) and HS seed 701 on 5G-NIDD (11.6 left of 56.3).

**One failed size hides in the mean (exploratory, found by the owner).** ToN-IoT, HSM, ClusterFedAvg, sign flip 20 %, macro-F1 in rounds 225-256. Figure: `fig_g2_failed_sizes.png`.

- Three size models end near zero: seed 42 Large 3.5 % (clean 87.3), seed 211 Small 1.7 % (86.0), seed 701 Large 1.7 % (80.2). The other 12 lose 3.5 points or less.
- So the mean loss of 26 to 28 points in these seeds is not a moderate loss of the federation. One size is lost and the other two are healthy.
- These are the three groups that exploded first in the collapsed runs (section 8).

Size models that still lose at least this many points, sign flip 20 and 30 %, both datasets, all methods:

| Condition | Finished size models | Of collapsed runs | ≥ 10 | ≥ 20 | ≥ 30 | ≥ 40 | ≥ 50 | ≥ 60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HOM | 60 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HM | 300 | 0 | 5 | 1 | 1 | 1 | 1 | 1 |
| HS | 60 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| HSM | 264 | 36 | 65 | 40 | 24 | 20 | 16 | 15 |

- At 50 points: 0 in HOM, 1 in HM, 0 in HS and 16 in HSM. 15 of the 16 are on ToN-IoT, one on 5G-NIDD (FedDF, seed 211 Medium, 30 %, 50.6 points).
- On ToN-IoT the losses split into two groups: at 60 points the count hardly changes. On 5G-NIDD they spread more evenly, so there the limit matters.
- **Lost before the attack stopped.** On ToN-IoT (10 to 30 %), 16 size models were below 5 % macro-F1 in rounds 89-96. 12 of them still lose 50 points or more at the end. The four that came back all use FedDF, whose server trains on trusted data. Of the 455 models at 20 % or more, one is lost later (DC-FL, seed 211 Small). Found after seeing the data.

**What does not fit the three groups:**
- Seed 307 Medium also ends at 1.7 % at 30 %, with ClusterFedAvg and with FedDF. ClusterFedAvg 307 Large loses 43.7 as well.
- FedDF seed 42 loses Small and Large. With HeteroFL (seed 211 at 30 %, seed 701 at 20 %) all three sizes are lost, in line with the shared weights in section 8.
- The one HM case has IID data: ClusterFedAvg, seed 211 Small, ToN-IoT, 30 %, 3.5 % at the end. Owning one class cannot be the reason there in the same way.
- These runs share seeds, data, clients and attackers with the collapsed runs. This is **no independent proof**.

**Like with like**, runs with 10 points or more left, both datasets:

| Sign flip | FedAvg in HS | ClusterFedAvg in HSM |
|---|---:|---:|
| 30 % | 1 of 10 | 7 of 8, and 2 collapsed |
| 20 % | 0 of 10 | 6 of 10 |
| 10 % | 0 of 10 | 2 of 10 |

**How large was it when the attack stopped, and what is left?** Second line: the five seeds. "x of 5" as in section 4c.

| Sign flip | Dataset | Condition, method | At the stop, rounds 89-96 | Left, rounds 225-256 | Recovery (registered) | Collapsed |
|---|---|---|---:|---:|---:|---:|
| 30 % | 5G-NIDD | HOM FedAvg | **+3.1 [2.3, 4.0]** 5 of 5<br>+3.6 +3.1 +3.4 +3.6 +2.0 | +0.1 [-1.3, 1.4]<br>+1.8 -0.5 -0.1 -1.2 +0.4 | **+2.7 [1.5, 3.8]** 5 of 5<br>+1.4 +3.2 +3.6 +3.2 +2.0 | 0 of 5 |
| 30 % | 5G-NIDD | HM HeteroFL | +3.2 [-2.0, 8.5]<br>+5.0 +4.1 +8.2 -3.3 +2.2 | +2.0 [-3.0, 7.1]<br>+0.2 +0.9 -0.6 +9.3 +0.4 | +2.8 [-6.2, 11.8]<br>+5.3 +4.5 +10.9 -8.9 +2.1 | 0 of 5 |
| 30 % | 5G-NIDD | HM FedRolex | **+4.6 [3.4, 5.8]** 5 of 5<br>+4.6 +3.6 +4.1 +6.1 +4.6 | +0.6 [-2.0, 3.1]<br>+0.7 -2.5 +2.6 +2.2 -0.1 | **+4.8 [1.0, 8.5]** 3 of 5<br>+5.8 +9.3 +1.5 +2.9 +4.3 | 0 of 5 |
| 30 % | 5G-NIDD | HM ClusterFedAvg | **+2.8 [1.2, 4.5]** 5 of 5<br>+3.6 +1.1 +4.3 +3.3 +1.8 | +0.6 [-0.2, 1.5]<br>+1.5 +1.0 0.0 -0.1 +0.6 | **+2.2 [0.2, 4.1]** 1 of 5<br>+1.8 +0.1 +4.5 +2.3 +2.1 | 0 of 5 |
| 30 % | 5G-NIDD | HM FedDF | **+4.3 [0.4, 8.2]** 1 of 5<br>+2.1 +9.6 +3.5 +4.3 +1.7 | **+2.1 [0.6, 3.6]** 3 of 5<br>+4.2 +1.7 +1.3 +2.1 +1.2 | +0.9 [-4.4, 6.3]<br>-4.8 +7.2 +0.6 +1.8 -0.3 | 0 of 5 |
| 30 % | 5G-NIDD | HM DC-FL | **+6.3 [2.0, 10.6]** 5 of 5<br>+5.1 +12.4 +4.2 +5.5 +4.4 | **+1.4 [0.9, 1.9]** 5 of 5<br>+1.2 +1.3 +2.1 +1.3 +1.1 | **+5.0 [2.5, 7.5]** 5 of 5<br>+3.7 +7.5 +6.8 +3.9 +3.0 | 0 of 5 |
| 30 % | 5G-NIDD | HS FedAvg | **+30.9 [7.9, 54.0]** 3 of 5<br>+44.4 +23.9 +16.3 +13.8 +56.3 | +3.5 [-2.2, 9.1]<br>+2.1 +0.6 +1.9 +1.2 +11.6 | **+26.3 [10.0, 42.7]** 5 of 5<br>+35.2 +23.7 +15.8 +12.8 +44.0 | 0 of 5 |
| 30 % | 5G-NIDD | HSM HeteroFL | **+56.3 [42.5, 70.2]** 5 of 5<br>+57.3 +67.6 +41.0 +50.0 +65.9 | +7.4 [-1.3, 16.1]<br>+5.7 +10.7 +7.3 -2.9 +16.1 | **+44.9 [33.3, 56.5]** 5 of 5<br>+50.8 +52.4 +28.9 +46.8 +45.7 | 0 of 5 |
| 30 % | 5G-NIDD | HSM FedRolex | **+28.4 [10.8, 46.0]** 5 of 5<br>+38.0 +18.2 +12.6 +26.1 +47.1 | +7.3 [-0.8, 15.5]<br>+6.7 +9.1 -1.1 +5.0 +17.0 | **+17.6 [8.0, 27.2]** 5 of 5<br>+24.0 +7.6 +11.2 +20.5 +24.6 | 0 of 5 |
| 30 % | 5G-NIDD | HSM ClusterFedAvg | **+45.5 [34.4, 56.6]** 5 of 5<br>+44.0 +59.7 +34.8 +45.6 +43.6 | **+19.6 [10.2, 29.1]** 5 of 5<br>+18.1 +23.0 +10.9 +15.4 +30.8 | **+24.0 [12.4, 35.5]** 5 of 5<br>+21.9 +37.2 +22.5 +26.7 +11.5 | 0 of 5 |
| 30 % | 5G-NIDD | HSM FedDF | **+42.6 [4.5, 80.6]** 2 of 5<br>+65.3 +77.1 +11.3 +10.5 +48.7 | +11.9 [-8.1, 31.9]<br>+25.1 +33.1 -0.9 -1.6 +3.7 | **+29.9 [8.7, 51.0]** 2 of 5<br>+39.1 +44.3 +8.9 +13.9 +43.0 | 0 of 5 |
| 30 % | 5G-NIDD | HSM DC-FL | +36.2 [-0.4, 72.8]<br>+44.3 +64.3 +2.6 +7.6 +62.1 | +2.6 [-6.4, 11.6]<br>+9.7 +10.0 -0.6 -7.0 +0.8 | **+33.9 [5.2, 62.7]** 2 of 5<br>+39.6 +50.1 +8.4 +11.4 +60.3 | 0 of 5 |
| 30 % | ToN-IoT | HOM FedAvg | **+2.9 [2.4, 3.3]** 5 of 5<br>+2.9 +2.5 +2.9 +2.7 +3.4 | **+0.3 [0.1, 0.5]** 4 of 5<br>+0.3 +0.5 +0.1 +0.3 +0.3 | **+3.1 [2.4, 3.7]** 5 of 5<br>+3.2 +2.4 +3.1 +2.8 +3.9 | 0 of 5 |
| 30 % | ToN-IoT | HM HeteroFL | **+4.1 [3.3, 4.9]** 5 of 5<br>+4.0 +4.6 +3.0 +4.6 +4.3 | **+0.3 [0.2, 0.5]** 5 of 5<br>+0.4 +0.4 +0.2 +0.5 +0.2 | **+4.2 [3.4, 5.1]** 5 of 5<br>+4.2 +4.7 +3.1 +4.8 +4.5 | 0 of 5 |
| 30 % | ToN-IoT | HM FedRolex | **+10.0 [4.8, 15.1]** 5 of 5<br>+6.8 +16.3 +11.6 +9.2 +6.1 | +0.6 [-0.4, 1.6]<br>+1.7 -0.4 +0.2 +0.5 +1.0 | **+6.9 [3.8, 10.0]** 5 of 5<br>+3.9 +10.6 +7.8 +6.5 +5.8 | 0 of 5 |
| 30 % | ToN-IoT | HM ClusterFedAvg | +9.1 [-5.1, 23.4]<br>+4.5 +29.7 +3.6 +3.4 +4.6 | +6.3 [-10.4, 23.0]<br>+0.3 +30.4 +0.1 +0.2 +0.5 | -0.0 [-11.1, 11.0]<br>+4.0 -16.0 +3.9 +3.8 +4.2 | 0 of 5 |
| 30 % | ToN-IoT | HM FedDF | +20.1 [-26.0, 66.2]<br>+3.2 +86.5 +3.0 +3.5 +4.4 | **+0.3 [0.0, 0.5]** 1 of 5<br>+0.1 +0.7 +0.3 +0.2 +0.2 | +9.2 [-5.5, 23.9]<br>+3.7 +30.3 +2.9 +4.0 +4.9 | 0 of 5 |
| 30 % | ToN-IoT | HM DC-FL | **+2.2 [1.5, 2.8]** 5 of 5<br>+1.5 +2.3 +2.0 +2.0 +3.0 | +0.3 [-0.0, 0.5]<br>+0.1 +0.4 +0.1 +0.1 +0.6 | **+2.4 [1.9, 2.9]** 5 of 5<br>+2.0 +2.4 +2.1 +2.4 +3.1 | 0 of 5 |
| 30 % | ToN-IoT | HS FedAvg | **+44.1 [34.2, 54.0]** 5 of 5<br>+32.6 +40.8 +45.9 +47.5 +53.9 | +0.4 [-0.5, 1.3]<br>+1.5 -0.5 +0.1 +0.3 +0.8 | **+42.3 [32.7, 51.9]** 5 of 5<br>+31.3 +40.1 +42.4 +45.3 +52.5 | 0 of 5 |
| 30 % | ToN-IoT | HSM HeteroFL | +62.2 (n = 3)<br>- +77.1 +50.3 +59.2 - | +28.7 (n = 3)<br>- +82.8 +0.9 +2.3 - | +28.0 (n = 3)<br>- -16.3 +51.2 +49.1 - | 2 of 5 |
| 30 % | ToN-IoT | HSM FedRolex | +36.2 (n = 3)<br>- +36.0 +42.9 +29.7 - | +6.6 (n = 3)<br>- +7.7 +3.5 +8.5 - | +28.9 (n = 3)<br>- +28.0 +33.8 +25.0 - | 2 of 5 |
| 30 % | ToN-IoT | HSM ClusterFedAvg | +59.3 (n = 3)<br>- - +61.8 +62.7 +53.3 | +24.4 (n = 3)<br>- - +43.3 +3.7 +26.1 | +32.3 (n = 3)<br>- - +15.0 +53.6 +28.5 | 2 of 5 |
| 30 % | ToN-IoT | HSM FedDF | +72.1 (n = 4)<br>+80.0 - +73.3 +76.3 +58.8 | +25.6 (n = 4)<br>+64.3 - +35.4 -0.2 +2.8 | +47.1 (n = 4)<br>+14.2 - +36.9 +77.3 +59.9 | 1 of 5 |
| 30 % | ToN-IoT | HSM DC-FL | +39.5 (n = 4)<br>+32.3 - +48.4 +40.4 +37.0 | +6.5 (n = 4)<br>+14.1 - +8.2 +0.1 +3.5 | +33.1 (n = 4)<br>+14.5 - +39.3 +40.9 +37.6 | 1 of 5 |
| 20 % | 5G-NIDD | HOM FedAvg | **+2.9 [1.6, 4.3]** 5 of 5<br>+2.4 +4.0 +3.3 +3.6 +1.3 | -0.0 [-1.5, 1.4]<br>+0.5 +1.2 -0.2 -1.9 +0.2 | **+2.4 [0.8, 4.0]** 5 of 5<br>+2.0 +2.8 +2.2 +4.3 +0.8 | 0 of 5 |
| 20 % | 5G-NIDD | HM HeteroFL | +1.6 [-2.6, 5.9]<br>+4.6 +3.2 +2.9 -4.2 +1.7 | +1.1 [-2.5, 4.8]<br>-0.7 +1.4 -0.6 +6.1 -0.5 | +0.4 [-6.3, 7.1]<br>+3.7 +0.9 +4.5 -8.9 +1.8 | 0 of 5 |
| 20 % | 5G-NIDD | HM FedRolex | **+2.8 [1.9, 3.7]** 5 of 5<br>+2.7 +2.4 +3.3 +3.7 +1.8 | +0.4 [-1.8, 2.6]<br>+0.5 -2.5 +1.4 +2.0 +0.7 | +2.5 [-0.7, 5.6]<br>+2.8 +6.7 +1.4 +1.0 +0.4 | 0 of 5 |
| 20 % | 5G-NIDD | HM ClusterFedAvg | +1.8 [-0.0, 3.6]<br>+2.8 -0.5 +2.5 +2.9 +1.1 | -0.1 [-0.9, 0.7]<br>+0.6 -0.5 -0.2 -1.0 +0.5 | **+1.8 [0.5, 3.1]** 3 of 5<br>+2.2 +1.0 +2.1 +3.2 +0.5 | 0 of 5 |
| 20 % | 5G-NIDD | HM FedDF | **+2.6 [0.6, 4.7]** 1 of 5<br>+0.3 +4.5 +3.4 +3.3 +1.7 | **+1.3 [0.1, 2.4]** 1 of 5<br>+2.6 +1.1 +1.2 +1.4 +0.1 | +1.6 [-3.6, 6.8]<br>-3.7 +7.9 +0.7 +2.2 +0.8 | 0 of 5 |
| 20 % | 5G-NIDD | HM DC-FL | **+5.1 [2.7, 7.4]** 5 of 5<br>+3.2 +4.3 +8.2 +5.2 +4.4 | +0.8 [-0.7, 2.4]<br>+1.9 +2.4 -0.3 +0.3 0.0 | +4.0 [-0.3, 8.3]<br>+2.6 -0.2 +9.3 +4.8 +3.6 | 0 of 5 |
| 20 % | 5G-NIDD | HS FedAvg | +5.1 [-1.6, 11.8]<br>-1.3 +0.5 +9.6 +10.8 +5.7 | **+1.7 [0.5, 2.9]** 1 of 5<br>+2.7 +0.1 +1.8 +1.7 +2.2 | +3.8 [-3.4, 10.9]<br>-4.3 +0.7 +8.5 +9.8 +4.0 | 0 of 5 |
| 20 % | 5G-NIDD | HSM HeteroFL | **+23.7 [8.2, 39.3]** 5 of 5<br>+28.0 +28.7 +19.7 +37.8 +4.5 | +1.4 [-4.6, 7.5]<br>+8.0 -4.7 +4.3 0.0 -0.6 | **+20.4 [7.4, 33.4]** 5 of 5<br>+23.5 +26.8 +13.4 +32.1 +6.1 | 0 of 5 |
| 20 % | 5G-NIDD | HSM FedRolex | +8.8 [-0.0, 17.7]<br>+14.8 +5.8 +7.1 +17.1 -0.6 | +2.9 [-0.4, 6.1]<br>+1.8 +2.0 -0.3 +6.5 +4.4 | +4.9 [-1.7, 11.4]<br>+9.1 +4.8 +3.6 +10.0 -3.2 | 0 of 5 |
| 20 % | 5G-NIDD | HSM ClusterFedAvg | **+32.6 [24.4, 40.7]** 5 of 5<br>+31.5 +26.0 +30.5 +43.6 +31.3 | **+11.5 [5.9, 17.1]** 5 of 5<br>+5.1 +13.1 +16.6 +13.8 +8.9 | **+18.9 [9.5, 28.4]** 5 of 5<br>+23.3 +13.3 +9.9 +28.8 +19.4 | 0 of 5 |
| 20 % | 5G-NIDD | HSM FedDF | +28.1 [-10.6, 66.7]<br>+30.0 +81.1 +12.1 +4.1 +13.0 | +3.4 [-5.6, 12.4]<br>+1.3 +14.0 -0.6 -4.6 +7.0 | +23.7 [-8.6, 56.0]<br>+27.6 +67.5 +8.5 +9.8 +4.9 | 0 of 5 |
| 20 % | 5G-NIDD | HSM DC-FL | **+21.4 [4.5, 38.2]** 2 of 5<br>+17.3 +5.6 +18.5 +22.7 +42.8 | +1.4 [-6.0, 8.8]<br>-0.4 -1.6 +11.4 -3.9 +1.5 | **+18.9 [1.1, 36.7]** 1 of 5<br>+21.7 +5.5 +8.0 +17.8 +41.5 | 0 of 5 |
| 20 % | ToN-IoT | HOM FedAvg | **+1.0 [0.8, 1.2]** 5 of 5<br>+0.8 +1.0 +1.0 +1.3 +0.9 | **+0.2 [0.0, 0.4]** 1 of 5<br>+0.1 +0.5 +0.1 +0.3 +0.1 | **+1.1 [0.9, 1.4]** 5 of 5<br>+1.2 +0.8 +1.2 +1.2 +1.2 | 0 of 5 |
| 20 % | ToN-IoT | HM HeteroFL | **+1.8 [1.4, 2.2]** 5 of 5<br>+1.9 +2.1 +1.4 +2.0 +1.5 | **+0.2 [0.2, 0.3]** 5 of 5<br>+0.2 +0.2 +0.2 +0.3 +0.3 | **+1.8 [1.5, 2.1]** 5 of 5<br>+1.9 +2.0 +1.6 +2.1 +1.6 | 0 of 5 |
| 20 % | ToN-IoT | HM FedRolex | **+5.5 [1.3, 9.7]** 2 of 5<br>+4.6 +9.6 +8.5 +2.1 +2.8 | +0.2 [-0.8, 1.2]<br>+0.6 -1.0 +1.1 -0.1 +0.6 | **+3.6 [1.9, 5.3]** 5 of 5<br>+3.7 +5.3 +3.6 +3.9 +1.4 | 0 of 5 |
| 20 % | ToN-IoT | HM ClusterFedAvg | **+1.3 [1.1, 1.5]** 5 of 5<br>+1.3 +1.2 +1.5 +1.1 +1.4 | **+0.2 [0.1, 0.3]** 5 of 5<br>+0.3 +0.2 +0.1 +0.2 +0.2 | **+1.4 [1.2, 1.6]** 5 of 5<br>+1.5 +1.3 +1.6 +1.4 +1.3 | 0 of 5 |
| 20 % | ToN-IoT | HM FedDF | **+1.1 [0.7, 1.4]** 5 of 5<br>+1.1 +0.7 +0.9 +1.1 +1.5 | **+0.2 [0.0, 0.3]** 1 of 5<br>+0.1 +0.4 +0.2 0.0 +0.2 | **+1.3 [0.8, 1.9]** 5 of 5<br>+1.4 +0.7 +1.1 +1.7 +1.8 | 0 of 5 |
| 20 % | ToN-IoT | HM DC-FL | **+0.8 [0.4, 1.1]** 5 of 5<br>+0.6 +0.9 +0.5 +1.1 +0.7 | +0.1 [-0.1, 0.3]<br>-0.1 +0.2 0.0 +0.1 +0.2 | **+1.0 [0.8, 1.3]** 5 of 5<br>+1.1 +1.0 +1.0 +1.3 +0.8 | 0 of 5 |
| 20 % | ToN-IoT | HS FedAvg | **+23.3 [8.6, 37.9]** 5 of 5<br>+22.2 +17.1 +35.2 +34.4 +7.5 | +0.8 [-0.2, 1.8]<br>+1.7 +0.1 +1.6 +0.4 +0.2 | **+21.8 [8.6, 35.1]** 5 of 5<br>+19.5 +17.8 +31.4 +33.3 +7.3 | 0 of 5 |
| 20 % | ToN-IoT | HSM HeteroFL | +43.2 (n = 4)<br>- +29.8 +38.6 +40.8 +63.5 | +18.8 (n = 4)<br>- +3.0 +0.2 +0.6 +71.3 | +20.1 (n = 4)<br>- +21.7 +37.8 +38.4 -17.7 | 1 of 5 |
| 20 % | ToN-IoT | HSM FedRolex | +21.1 (n = 3)<br>- +14.8 +26.8 +21.5 - | +3.7 (n = 3)<br>- +3.4 +2.9 +4.7 - | +16.9 (n = 3)<br>- +12.8 +18.9 +19.1 - | 2 of 5 |
| 20 % | ToN-IoT | HSM ClusterFedAvg | **+44.0 [40.7, 47.3]** 5 of 5<br>+47.0 +41.4 +41.0 +45.2 +45.4 | +17.2 [-0.3, 34.6]<br>+28.2 +27.6 +1.9 +1.7 +26.4 | **+26.1 [9.8, 42.3]** 5 of 5<br>+19.8 +13.1 +38.9 +41.4 +17.0 | 0 of 5 |
| 20 % | ToN-IoT | HSM FedDF | +58.8 (n = 4)<br>+65.1 - +44.5 +67.8 +57.8 | +3.5 (n = 4)<br>+3.4 - +3.9 +0.9 +5.9 | +50.5 (n = 4)<br>+55.3 - +37.6 +68.3 +40.7 | 1 of 5 |
| 20 % | ToN-IoT | HSM DC-FL | **+23.2 [14.0, 32.3]** 5 of 5<br>+25.8 +27.5 +14.7 +31.6 +16.1 | +6.5 [-8.0, 21.1]<br>+2.1 +27.4 +1.9 -1.3 +2.6 | +13.2 [-3.8, 30.2]<br>+10.6 -6.7 +19.8 +30.5 +11.9 | 0 of 5 |

- **A small residual in HS does not mean a small attack.** At 30 % HS had lost 30.9 points on 5G-NIDD and 44.1 on ToN-IoT when the attack stopped. 3.5 and 0.4 are left.
- **HOM and HM** had lost little: 2.9 to 3.1 points in HOM, and at most 10 in HM on average, except FedDF on ToN-IoT (20.1, driven by seed 211 with 86.5). So their small residual says little about recovery.
- **At similar damage, HSM keeps more.** ClusterFedAvg in HSM at 20 % and HS at 30 % stop at about the same level (44.0 and 44.1 on ToN-IoT, 32.6 and 30.9 on 5G-NIDD). Left: 17.2 against 0.4, and 11.5 against 3.5. The differences have no clear direction (+16.7 [-0.5, 34.0]; seeds +26.8 +28.1 +1.8 +1.4 +25.6 and +8.0 [-1.3, 17.4]; seeds +3.0 +12.5 +14.7 +12.6 -2.7), and the attacker shares differ. Use as a hint only.
- **ToN-IoT splits into two groups.** With 20 % and ClusterFedAvg, seeds 42, 211 and 701 keep 26 to 28 points, seeds 307 and 509 less than 2. The mean of 17.2 describes no single run.
- **Most of the recovery comes early.** ClusterFedAvg 20 %, blocks of 32 rounds after the stop: 18.6 / 14.2 / 13.3 / 12.1 / 11.5 (5G-NIDD) and 25.8 / 17.9 / 17.1 / 17.2 / 17.2 (ToN-IoT). HS: 3.0 / 2.8 / 3.4 / 2.5 / 1.7 and 8.0 / 2.9 / 2.1 / 1.4 / 0.8. From rounds 193-224 to 225-256 the damage of ClusterFedAvg has no clear direction.

**Does heterogeneity slow recovery?** Damage left, HSM minus HS:

| Sign flip | Dataset | ClusterFedAvg | HeteroFL | FedRolex |
|---|---|---:|---:|---:|
| 30 % | 5G-NIDD | **+16.2 [9.8, 22.5]** 5 of 5<br>+16.0 +22.4 +9.0 +14.2 +19.2 | +3.9 [-2.5, 10.3]<br>+3.7 +10.1 +5.4 -4.1 +4.5 | +3.9 [-1.3, 9.1]<br>+4.6 +8.5 -3.0 +3.9 +5.4 |
| 30 % | ToN-IoT | +24.0 (n = 3)<br>- - +43.2 +3.5 +25.3 | +28.7 (n = 3)<br>- +83.3 +0.8 +2.0 - | +6.6 (n = 3)<br>- +8.3 +3.4 +8.2 - |
| 20 % | 5G-NIDD | **+9.8 [3.4, 16.2]** 5 of 5<br>+2.4 +13.1 +14.9 +12.1 +6.7 | -0.3 [-5.4, 4.8]<br>+5.2 -4.8 +2.6 -1.7 -2.8 | +1.2 [-2.2, 4.6]<br>-0.9 +2.0 -2.1 +4.8 +2.1 |
| 20 % | ToN-IoT | +16.4 [-1.3, 34.0]<br>+26.5 +27.5 +0.4 +1.3 +26.2 | +18.2 (n = 4)<br>- +2.9 -1.4 +0.2 +71.1 | +3.0 (n = 3)<br>- +3.3 +1.4 +4.3 - |
| 10 % | 5G-NIDD | +2.5 [-8.6, 13.7]<br>-1.2 -7.8 +11.7 +12.2 -2.2 | -2.6 [-9.5, 4.3]<br>+3.6 -10.9 +1.3 -3.9 -3.0 | -0.8 [-2.0, 0.5]<br>-0.3 -0.4 -2.3 +0.4 -1.2 |
| 10 % | ToN-IoT | +0.3 [-1.5, 2.1]<br>-1.6 -0.4 +2.1 +0.2 +1.2 | +1.1 [-0.6, 2.8]<br>-0.6 +0.5 +1.6 +0.9 +3.1 | +0.9 [-2.3, 4.0]<br>-2.6 +0.7 0.0 +4.4 +1.8 |

- Clear only for ClusterFedAvg on 5G-NIDD: +16.2 at 30 % and +9.8 at 20 %, both strong. HeteroFL and FedRolex have no clear direction, but on ToN-IoT collapsed runs are missing. HS minus HOM has no clear direction with sign flipping.
- FedRolex on ToN-IoT needs 128 rounds per rotation. Over rounds 129-256 its residual in HM is +2.2 [1.8, 2.7] at 30 % and +1.2 [0.9, 1.6] at 20 %, both clear, and 12.3 in HSM at 30 % (three seeds).

Server training after the attack: see section 9 (H2).

**All other attacks:** 9 of 1,080 runs have 10 points or more left, all on 5G-NIDD and all with the flips to Benign (evasion), 8 of them FedDF or DC-FL. In macro-F1 none of the 480 runs with a flip to Benign has 10 points left. The files hold no false alarms per round, so missed attacks after the stop cannot be shown with false alarms.

- What speaks against it: (1) HSM loses more, so more can remain. The comparison at similar damage is only a hint. (2) The runs that collapsed would be the worst, so ToN-IoT is too optimistic. (3) Training ends at round 256. More rounds might still help. (4) The 10-point limit is a choice; the table gives every seed.
- The cause is open. We do not know whether the remaining damage comes from having ten clients per model or from the data they hold.
- Safe: "At 30 % sign-flipping attackers, one of ten FedAvg runs with non-IID data alone still had at least 10 points of damage 129 to 160 rounds after the attack, against seven of eight finished ClusterFedAvg runs with both kinds of heterogeneity; two more had collapsed. At 20 % it was none of ten against six of ten. On ToN-IoT at 20 % this was one failed model size in each of three seeds, while the other sizes had recovered." Do not write: "the damage is permanent", "models without heterogeneity recover better" (they had little to recover from), or a count of five methods in HSM against one in HS.
- Place: the like-with-like table and two sentences in the main text. `fig_g2_failed_sizes.png` beside section 8. `fig_g2_recovery.png` and the seed table in the appendix. Tool: `tools/ids/ids_recovery.py`, `notebooks/ids_figure_recovery.ipynb`, `ids_figure_failed_sizes.ipynb`.

## 12. Link to the survey paper

| Effect named in the survey (Section 5.4) | Evidence here |
|---|---|
| Feasibility | Targeted flips follow the attackers' share of the source class (10) |
| Stealth | Flip to Benign in HS on 5G-NIDD: 47 points more UDPFlood called Benign, 1 point fewer false alarms, 6 points macro-F1 loss (4f). No detector was tested |
| Persistence | After sign flip 30 %, 7 of 8 finished ClusterFedAvg runs in HSM keep 10 points or more (2 more collapsed), against 1 of 10 FedAvg runs in HS (11) |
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

## 13b. How many clear results could be luck? (A5, exploratory check)

**Answer.** The registered main results are far more than luck would give: 11 of 30 are clear, and luck gives about one. Among the registered secondary results about one third of the clear ones could be luck, among the exploratory ones about one in seven. **This is an expected number, no significance test.**

**What is counted.** One comparison is one difference with five seeds that our rule judged. The tool runs every analysis tool again and records everything it judges, so results that we did not keep are counted too. Comparisons that I made outside the tools are added. Each comparison counts once, under its highest label.

**What luck means here.** Suppose nothing had an effect and each seed went up or down by chance. Then all five seeds agree in 1 of 16 comparisons. Our rule also asks that the interval excludes zero, which makes it fewer. Whole seeds are flipped in all comparisons at once, so the range shows how much the number can vary.

| Label | Comparisons | Fewer than five seeds, not judged | Clear | Expected by luck | Range | Strong | Strong by luck |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Registered main** | 30 | 0 | **11** | **0.9** | 0 to 2 | 6 | 0.5 |
| H1, HM - HOM | 18 | 0 | 5 | 0.5 | 0 to 1 | 2 | 0.2 |
| H2, HM | 12 | 0 | 6 | 0.4 | 0 to 1 | 4 | 0.2 |
| **Registered secondary** | 2,670 | 76 | **221** | **80.4** | 48 to 102 | 103 | 25.3 |
| H1, HM - HOM, other attacks and shares | 54 | 0 | 13 | 1.9 | 0 to 4 | 6 | 0.4 |
| H1, HSM - HS | 67 | 5 | 10 | 2.6 | 0 to 4 | 3 | 0.6 |
| H2, HM, other attacks and shares | 36 | 0 | 10 | 1.4 | 0 to 3 | 4 | 0.3 |
| H2, HSM | 45 | 3 | 7 | 1.8 | 0 to 4 | 4 | 0.6 |
| HS - HOM | 24 | 0 | 7 | 0.9 | 0 to 2 | 5 | 0.5 |
| Combined effect | 67 | 5 | 9 | 2.4 | 0 to 5 | 5 | 0.5 |
| DC-FL without validation | 22 | 2 | 5 | 0.7 | 0 to 1 | 2 | 0.2 |
| Rounds 225-256 | 323 | 13 | 23 | 9.5 | 3 to 17 | 13 | 3.4 |
| Single sizes | 1,392 | 48 | 112 | 40.5 | 21 to 61 | 49 | 13.4 |
| Macro-F1 of the flips to Benign | 640 | 0 | 25 | 18.8 | 10 to 39 | 12 | 5.3 |
| **Exploratory** | 6,331 | 542 | **1,498** | **221.5** | 83 to 239 | 991 | 100.6 |
| The same comparisons in other rounds or units | 796 | 5 | 154 | 30.0 | 7 to 54 | 80 | 11.2 |
| New comparisons | 5,535 | 537 | 1,344 | 191.5 | 76 to 185 | 911 | 89.4 |
| **All** | 9,031 | 618 | 1,730 | 302.9 | 131 to 341 | 1,100 | 126.4 |

Counted apart: 2,602 values of one configuration against its own clean run (1,335 clear), and 810 values that are above zero by construction. They compare no conditions or methods.

**What it means for the five messages**
- **Message 1:** 3 of 6 comparisons of HS and HOM with the main attacks at 30 % are clear, luck gives 0.2.
- **Message 2:** without FedRolex 1 of 12 is clear (HeteroFL, +1.2, weak). That is no more than luck could give. It fits "adds little".
- **Message 3:** at the registered 30 % HSM - HS is clear in 4 of 15 (luck 0.6), one of them with sign flipping. The two results at 20 % were picked from 52 comparisons at other attacks and shares, of which 6 are clear and luck gives 1.9. They point the same way on both datasets, but they were chosen after seeing them. This is why the 20 % stays labelled as exploratory emphasis.
- **Message 4:** the gap between the sizes, ClusterFedAvg in HSM minus FedAvg in HS, is clear in 7 of 23 cases (luck 0.9), with sign flipping in 5 of 5 complete ones.
- **Message 5:** 6 of 12, luck 0.4. The gap for FedDF and DC-FL against ClusterFedAvg: 21 of 45, luck 2.1.

**What to be careful with**
- **Macro-F1 of the flips to Benign** has 25 clear results and luck gives 19. Do not build on a single one of them.
- **Single sizes and rounds 225-256:** more than one third could be luck. Use strong results only.
- **The comparisons are not independent.** HM and HSM share seeds, data and attackers. All methods are compared with the same FedAvg or ClusterFedAvg runs, and all shares of an attack with the same clean run. So lucky results come in groups, and the range is wide.
- **The count cannot say which results are luck.** With five seeds a single comparison can always agree by chance in 1 of 16 cases. More seeds would be needed to do better.
- The exploratory total is high because the same effect is seen in many forms, and because many comparisons with FedRolex contain its weak clean model. It is no proof that exploratory results are safer.
- The number is a lower limit: what we only looked at in a figure or table cannot be counted.

- Safe: "We judged 30 registered main comparisons, and 11 were clear. If no comparison had an effect, about one would be expected to be clear by chance. The comparisons share seeds, data and attackers and are therefore not independent." Do not write: "significant", "p <", or "the results cannot be luck".
- Place: two sentences in the method section, the table in the appendix. Tool: `tools/ids/ids_luck.py`.

## 14. What we must not claim

- That the flip to Benign or the boosted flip hides attacks in general, from 5G-NIDD (section 3d).
- That mixed sizes make no difference with non-IID data.
- That the Large model causes the collapses.
- That "no clear direction" means "no effect".
- That heterogeneity weakens the boosted attack in general.
- That any method is robust. No defence was used. Small damage of a weak model is not robustness: always give the clean score and the score under attack with it, and name the score (macro-F1 or attacks detected).
- That a method detects more attacks, without its false alarms.
- Only the mean of the sizes, when the sizes differ strongly.
- A count over five methods in one condition against one method in another.
- That validation protects DC-FL, or that DC-FL is better without it. One ablation at 30 %, IDS only.
- That mixed sizes make the damage "mainly unequal": with sign flip 20 % the mean rises clearly too.
- That poisoning erases rare classes, without naming the condition. With non-IID data ownership counts, not rarity.
- That distillation alone erases ICMPFlood. FedRolex does it too, and with sign flip FedDF kept it.
- That server training lowers damage. Where the text says that DC-FL lost less in HSM, the next sentence says: "FedDF did not lose less, but on 5G-NIDD it often kept a higher macro-F1, in line with its higher clean macro-F1." In HM the next sentence gives the FedDF result: with random flip 30 % on ToN-IoT both lost less.
- That heterogeneity lowers the poisoning threshold to 20 %.
- That results are "significant". We made no significance test (section 13b).
- That the IDS findings hold for images before those results are read.

## 15. Still to do

- [ ] Images: main runs complete, collapse prediction tested, first reading in `IMAGES.md` (26 December). Open: boosted flip, placement test, the owner's wording of the five messages
- [x] DC-FL without validation: read and checked (section 9)
- [x] DC-FL without validation, ToN-IoT, seed 42, HSM, sign flip 30 %: confirmed as collapsed on 25 December (section 8). Not run again
- [ ] Low and high values for the collapsed runs. Known for 5 of 12 (ClusterFedAvg, FedDF, DC-FL) from `ids-rounds.csv`. HeteroFL and FedRolex (7 runs) need a lab PC for Small and Medium. This is the only open IDS item. It fills registered secondary cells on ToN-IoT (sign flip 20 and 30 %, HSM) that now say "collapsed runs". No main message uses them
- [x] Class counts of 5G-NIDD (ICMPFlood)
- [ ] Decision on opening the reserved test set once at the end (supervisor). All numbers above are development data

## 16. Where things are

| What | Where |
|---|---|
| Hypotheses, rules | `configs/studies/ids/IDS-HYPOTHESES-v1.json`, `IDS-ANALYSIS-v1.json`, `IDS-COLLAPSE-v1.json` |
| Boosted flip, DC-FL without validation | `configs/studies/attacks/TARGETED-MODEL-POISONING-v1.json`, `configs/studies/ids/IDS-DCFL-V0-v1.json` |
| Registered numbers | `tools/ids/ids_analysis.py` writes `ids-summary.txt`, `ids-values.csv`, `ids-contrasts.csv` |
| Clients, classes, time course | `tools/ids/ids_deep.py` writes `ids-deep.zip` |
| Every honest client, every round, rows per class | `tools/ids/ids_clients.py` writes `ids-clients.zip` |
| Damage from the round-by-round file, C4 | `tools/ids/ids_rounds.py`, `tools/ids/ids_combined.py`, C5 `tools/ids/ids_share.py` |
| Time course of the damage, G1 | `tools/ids/ids_onset.py` |
| Damage left after the attack, G2 | `tools/ids/ids_recovery.py` |
| Missed attacks and false alarms, D2 | `tools/ids/ids_hidden.py` |
| Separation and sharing, C6 | `tools/ids/ids_sharing.py` |
| DC-FL with and without validation, E3 | `tools/ids/ids_dcfl.py` writes `ids-dcfl.zip`, `tools/ids/ids_validation.py` |
| Size or data of a client, F3 | `tools/ids/ids_who.py` |
| Number of comparisons and luck, A5 | `tools/ids/ids_luck.py` |
| One-page summary | `docs/results/IDS_SUMMARY.md` |
| 5G-NIDD with and without UDPFlood and Benign | `docs/results/5G_PAIR_CHECK.md`, `tools/ids/check_5g_pattern.py`, `tools/ids/ids_pair.py` |
| What is frozen and what may still change | `docs/results/IDS_FREEZE.md` |
| Lost classes, F4 | `tools/ids/ids_lost.py`; `--tables` writes `F4_CLASSES.md` |
| Candidate claims (not the final table) | `docs/results/CANDIDATE_CLAIMS.md` |
| Clean score, damage, score under attack and false alarms, B2 and E4 | `tools/ids/ids_score.py` |
| Figures | `notebooks/ids_figure_combined.ipynb`, `ids_figure_score.ipynb`, `ids_figure_onset.ipynb`, `ids_figure_share_time.ipynb`, `ids_figure_recovery.ipynb`, `ids_figure_failed_sizes.ipynb`, `ids_figure_hidden.ipynb`, `ids_figure_sharing.ipynb`, `ids_figure_who.ipynb`, `ids_figure_lost.ipynb`, `ids_figure_all_sizes.ipynb`, `ids_figure_share.ipynb`, `ids_figure_main.ipynb`, `ids_figure_size.ipynb`, `ids_figures.ipynb`, `ids_figures_deep.ipynb` |
| Results on the home computer | `MHFL-IDS-ANALYSIS` in the user folder |
