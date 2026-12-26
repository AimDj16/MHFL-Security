# Images: first reading, 26 December 2026

All 1,440 main runs are read (CIFAR-10 and Fashion-MNIST, five seeds). The boosted flip (65 of 160 read) and the placement test (0 of 120) are still running and are not judged here. Full registered output: `IMAGE_REGISTERED_2026-12-26.txt`, written by `tools/ids/image_analysis.py`, which was pushed before any image damage was read. Main numbers were computed a second time from the round-by-round file with separate code and agree.

Damage in points of macro-F1 (source-to-target rate for the targeted flip), rounds 65-96, positive is more damage. Clear, strong, moderate and weak as for IDS. **The wording of the five messages is the owner's decision and still open.** Four statements below need care: see the end of Block 1.

## Rules for all image results (owner, 26 December 2026)

Exploratory. Rule 1 was made **after** the FedRolex result of A4 (Block 1) had been seen, and the paper must say so.

1. **FedRolex.** The registered number for rounds 65-96 always stays in the table. A FedRolex result carries a claim only if it is also clear, in the same direction, over a whole rotation (rounds 33-96). Both numbers are always given.
2. **Low scores.** Where macro-F1 under attack is below 15 %, the score stands beside the damage in every block.
3. **Message 3** always shows four things together, for all four datasets: the gap without attack, the extra damage in points, the extra damage in percent of the clean score, and both scores under attack. The registered damage in points stays the main measure.
4. **Two measures, two counts.** Macro-F1 results and source-to-target rates are never put into one count or one range.
5. **Do the two kinds add up (C4)?** The same comparison is shown for the clean scores beside the damage.
6. **Two scales.** For every macro-F1 comparison, H2 included, "more" or "less" carries a claim only if it is clear in the same direction in points and in percent of the clean score. The registered points always stay in the table. This rule was made **after** the results of Block 3 had been seen, and the paper must say so. The FedRolex rule applies on top. Source-to-target rates have one scale only.
7. **Message 2 names its attacks:** random and sign flips. Gaussian noise is reported beside it as the exception.
8. **Sizes beside the mean.** The mean of 22.7 (ClusterFedAvg, Fashion-MNIST, HSM, sign flip 10 %) always stands with its sizes: Small 15.3, Medium 46.0, Large 6.7.
9. **No size is named as the most vulnerable without its method, its dataset and its measure.** Which size keeps the most differs between methods and datasets, and the size that keeps the most can also lose the most points (Block 5).
10. **"89 of 116"** (rule 6) is not cited as a sign of robustness.
11. **Message 4 (gap between the sizes)** uses 10 % sign flip for all four datasets. The table shows 10, 20 and 30 %, the frozen IDS numbers at 20 % stay, and for 5G-NIDD the value without the pair stands beside it. The paper says that 10 % was chosen **after** seeing the results, because the gap can be read there on all four. The larger gap is a gap in **damage**, not in the final score.
12. **Message 5 (server training)** names random flip in HM, names the opposite result on 5G-NIDD, and gives the collapses in HSM beside it: sign flip 30 %, of ten runs each FedDF 8, DC-FL 5, ClusterFedAvg 1.

## Limits for all blocks

- **CIFAR-10 and Fashion-MNIST use the same client splits (owner, 26 December; confirmed with `image_attacks.py`).** For every seed, each client has the same model size and the same attacker level on both datasets. By class position the class parts of a client differ by at most 0.19 percentage points. So two datasets with the same five splits are not two fully independent confirmations of anything that depends on the split. This changes no result.

## 1. Collapse prediction (IMG-COLLAPSE-PREDICTION-v1, written 24 December)

15 of 1,440 main runs collapsed, all in HSM with sign flip 30 %.

| Seed | Predicted | Found |
|---|---|---|
| 701 | At least one of ten collapses, Large explodes first | **3 of 10, Large first in all three** |
| 509 | Open. If one collapses, Large first | **2 of 10, Large first in both** |
| 307 | None (not blind) | 0 of 10 |
| HS, same-size FedAvg | None | 0 of 30 |

- Nothing that would have refuted the prediction happened. Seeds 42 and 211 (5 of 10 each) were known before and are no test.
- First size: the model that clients receive is more than 10 times longer than in the clean run. With 5 or 30 times the first size is the same, except for one run of seed 42 (Small and Large tie at 5 and 10).
- **What does not fit:** at seed 42 Small has the largest net push (12.7, Large 9.7), but Large explodes first. So the measure said which seeds are in danger, and the size in 211, 509 and 701, but not the size in 42.
- Of ten runs each: FedDF 8, DC-FL 5, HeteroFL 1, ClusterFedAvg 1, FedRolex 0.

## 2. The five IDS messages on the images

| Message | CIFAR-10 | Fashion-MNIST | Holds? |
|---|---|---|---|
| 1. Non-IID data, sign flip 30 % | **+29.5** [18.0, 41.1] strong | **+65.8** [58.6, 73.0] strong | Yes, clear on all four datasets |
| 2. IID data, mixed sizes (random, sign, targeted flip, 30 %) | -1.2 to +4.2, 6 of 9 clear | -6.4 to +6.7, 6 of 9 clear | Yes as "small", no as "mostly unclear" |
| 3. ClusterFedAvg, HSM minus HS, sign flip 20 % | **+10.8** [2.5, 19.0] weak | **+33.0** [13.5, 52.4] strong | Yes, clear on all four datasets |
| 4a. Size gap, sign flip 20 % | **+11.7** [10.6, 12.7] strong | +9.9 [-0.0, 19.9] not clear | Partly |
| 4b. Damage left, rounds 161-192, sign flip 20 % | **+30.6** [25.3, 36.0] strong | **+42.4** [36.1, 48.7] strong | Yes |
| 5. DC-FL, random flip 30 %, HM | **-2.2** strong | **-5.5** strong | Helps, as on ToN-IoT |
| 5. FedDF, random flip 30 %, HM | **-3.5** strong | **-8.5** strong | Helps, as on ToN-IoT |

**Notes**
- Message 2: Gaussian noise is a main attack for images and does not fit "small": ClusterFedAvg +15.0 and +8.2, FedRolex +5.8 and +25.9. On IDS the same comparisons are between -1.1 and +1.3.
- Message 3 at the registered 30 %: no clear direction on either dataset. Macro-F1 is then almost gone in both arms (CIFAR-10: HS 12.8, HSM ClusterFedAvg 2.3; Fashion-MNIST: 11.4 and 3.3), so there is little left to lose.
- Message 3 at 10 % (three attackers): +13.0 [1.7, 24.2] weak and +37.1 [25.7, 48.5] strong. HeteroFL +17.7 weak and +48.8 strong. On IDS there is no clear direction at 10 %.
- CIFAR-10 in HSM has weak clean models: Small and Large of ClusterFedAvg fall below 30 % in at least one seed. With Medium alone message 3 is not clear (+12.7 [-0.7, 26.1]). Fashion-MNIST has no weak ClusterFedAvg model.
- Message 5 holds only for HM. In HSM with sign flip 20 % FedDF loses more than ClusterFedAvg (+7.2 and +12.6, both strong). It starts from a higher clean score, and its score under attack shows no clear difference (-0.2 and -1.0).

## 3. Runs and code

The runs come from three commits (e58503b, bbb2e75, 64fd818). They differ by the registered Gaussian multiplier and by the added boosted flip. The training code of the other attacks did not change.

# Block 1: can we trust the numbers? (A1 to A4)

Tool: `tools/ids/image_trust.py` with `image_base.py` and `test_image_trust.py`. The definitions were pushed (aa153b5) before the first run on the results. Two parts came later and are marked "added later". All checks are exploratory. They change no registered number.

## A1. Is every run there, and once?

**Answer.** Yes. All 1,440 planned main runs are there exactly once, 15 of them recorded as collapsed.

| Check | Fails |
|---|---:|
| Planned but missing, not planned, more than once, a model size missing | 0 |
| Rounds missing, or rounds after a stop | 0 |
| Level outside 0 to 100 | 0 |
| Attacked run starts from another model than its clean run | 0 |
| Attackers not 1, 2, 3 per size, or not nested | 0 |
| Clients or classes not balanced | 0 |
| Poisoned rows do not follow from the client rows | 0 |
| Recall of the source class differs between two files | 0 |

- **Repeats.** With the targeted flip, six ClusterFedAvg models had attackers without a single row of the source class. They trained on unchanged data inside another run. All six give exactly the same saved scores as the clean run in all 193 rounds. Four of the six pairs were trained on two different PCs. No other attacked model equals its clean run.
- **Code versions.** In 223 of 1,280 pairs the attacked and the clean run come from different commits. I read the changes: e58503b to bbb2e75 changes no training code. bbb2e75 to 64fd818 adds the boosted flip, and its condition is true only for that attack. This confirms section 3.
- **What speaks against it.** The six repeats cover only ClusterFedAvg, and no repeat links the last version to an older one. There the check is reading the code, not a repeated run.
- **Not checked.** `image_read.py` prints "TWO COPIES DIFFER" when a second copy of a run differs. That line is not in `img-results.zip`.
- Safe: "All 1,440 planned image runs were completed or recorded as collapsed." Do not write: "Every run was repeated."
- Place: methods, one sentence. IDS: same (1,920 runs, 12 collapsed).

## A2. Does a second computation give the same numbers?

**Answer.** Yes. With separate code, all 988 compared entries of the registered text agree to the printed decimal.

| Compared with the registered text | Number | Largest difference | Do not agree |
|---|---:|---:|---:|
| Contrasts, with their collapsed and weak-size versions | 304 | 0.05 | 0 |
| Clean scores, damage, relative damage, damage left | 648 | 0.05 | 0 |
| Comparisons behind the five messages, size gap included | 36 | 0.05 | 0 |

**A second way to calculate macro-F1** (from recall and precision, 32 rounds taken together instead of averaged):
- All 30 main macro-F1 contrasts keep their verdict. The mean moves by at most 2.6 points.
- Of all 188, 11 change between clear and not clear. Ten of them contain HSM. None turns to the opposite direction.
- One was used in section 2: **FedDF minus ClusterFedAvg, HSM, sign flip 20 %, CIFAR-10. +7.2 strong becomes +5.5 and is not clear.** The registered +7.2 stays the number, but no message should rest on it.
- What speaks against it: both ways use the same runs and the same confusion matrices. An error in training or evaluation would not show.
- Safe: "A second, independent computation gave the same values." Do not write: "The results were replicated."
- Place: methods, half a sentence. IDS: same.

## A3. Does one seed decide?

**Answer.** Less than for IDS. 126 of 216 complete contrasts are clear, and 96 of the 126 stay clear whichever seed is left out.

| Contrast | CIFAR-10: clear of complete (strong, moderate, weak) | Fashion-MNIST |
|---|---|---|
| Non-IID minus IID, FedAvg | 5 of 8 (5, 0, 0) | 3 of 8 (3, 0, 0) |
| H1, HM **(main at 30 %)** | 16 of 24 (14, 2, 0) | 20 of 24 (19, 1, 0) |
| H1, HSM | 14 of 24 (5, 1, **8**) | 13 of 22 (10, 0, 3) |
| Both kinds together minus their sum | 16 of 24 (10, 0, 6) | 13 of 22 (11, 0, 2) |
| H2, HM **(main at 30 %)** | 9 of 16 (5, 1, 3) | 11 of 16 (9, 1, 1) |
| H2, HSM | 4 of 14 (3, 0, 1) | 2 of 14 (2, 0, 0) |

- Main contrasts: 29 of 40 are clear, 24 strong, 3 moderate, 2 weak.
- **Weak spot: HSM on CIFAR-10.** Message 3 there (ClusterFedAvg, sign flip 20 %, +10.8) stays clear only without seed 307. It needs each of the other four.
- 16 of the 126 are below 1 point. Clear does not mean important.
- 34 unclear contrasts have one seed that alone stands in the way. They stay unclear.
- No seed drives the results: each is needed by 12 to 22 of the 126.
- 8 contrasts miss a collapsed run and are not judged here.

**Near the bottom.** In 29 of the 126 one arm has a macro-F1 under attack below 15 %. None of the 40 main contrasts is among them. In 7 of the 29 the direction is "less". Six of these are FedRolex, one ClusterFedAvg, and they are no protection:

| "Less damage" | Difference | Macro-F1 under attack |
|---|---:|---|
| FedRolex, HSM minus HS, sign flip 30 %, Fashion-MNIST | -19.8 strong | FedRolex **4.7**, FedAvg **11.4** |
| FedRolex, HSM minus HS, sign flip 30 %, CIFAR-10 | -15.3 weak | FedRolex **3.3**, FedAvg **12.8** |

- What speaks against it: as for IDS, four seeds give wider intervals. Weak does not mean wrong.
- Safe: "We repeated every clear comparison without each seed in turn and mark those that no longer met our rule." Do not write: "The results do not depend on the seed."
- Place: one sentence in the main text, table in the appendix. IDS: same direction, but the image results are more stable (96 of 126 strong, IDS 33 of 67).

## A4. Do the results depend on rounds 65-96?

**Answer.** Mostly not. The exception is FedRolex: with random flips on Fashion-MNIST its result turns round between rounds 33-64 and 65-96.

| Clear in rounds 65-96 | also clear in 33-64 | also clear in 89-96 |
|---|---:|---:|
| Strong (96) | 78 | 83 |
| Moderate (6) | 3 | 4 |
| Weak (24) | 6 | 17 |
| **Main (29)** | **23** | **27** |

| Behind the messages | Dataset | 65-96 | 33-64 | 89-96 |
|---|---|---:|---:|---:|
| 1. HS minus HOM, sign flip 30 % | CIFAR-10 | **+29.5** | **+23.1** | **+31.7** |
| | Fashion-MNIST | **+65.8** | **+52.4** | **+68.0** |
| 3. ClusterFedAvg, HSM minus HS, sign flip 20 % | CIFAR-10 | **+10.8** | +3.7 | **+12.4** |
| | Fashion-MNIST | **+33.0** | **+34.4** | **+30.0** |
| 5. DC-FL, HM, random flip 30 % | CIFAR-10 | **-2.2** | **-2.9** | **-1.3** |
| | Fashion-MNIST | **-5.5** | **-6.6** | **-4.6** |
| 5. FedDF, HM, random flip 30 % | CIFAR-10 | **-3.5** | **-5.5** | **-2.7** |
| | Fashion-MNIST | **-8.5** | **-14.5** | **-6.1** |

Means in points, bold is clear. 23 contrasts are clear only in 33-64 and 10 only in 89-96. They are not used.

**FedRolex (added later, after this result was seen).** One rotation takes 64 rounds, so rounds 65-96 hold only half of it. Over a whole rotation (33-96) two of its eight clear main H1 results are no longer clear:

| FedRolex minus FedAvg, HM, 30 % | 65-96 (registered) | 33-64 | 33-96, whole rotation |
|---|---:|---:|---:|
| Random flip, Fashion-MNIST | **+2.2** strong | **-1.8** | +0.2 [-0.3, 0.6] |
| Targeted flip, CIFAR-10 (source-to-target rate) | **+2.8** strong | -2.3 | +0.3 [-1.2, 1.8] |
| Random flip, CIFAR-10 | **-1.2** moderate | **-3.0** | **-2.1** |
| Targeted flip, Fashion-MNIST (source-to-target rate) | **+6.7** strong | +2.2 | **+4.4** |
| Sign flip, CIFAR-10 | **+3.6** strong | **+1.8** | **+2.7** |
| Sign flip, Fashion-MNIST | **+6.6** strong | **+8.8** | **+7.7** |
| Gaussian, CIFAR-10 | **+5.8** strong | **+3.7** | **+4.8** |
| Gaussian, Fashion-MNIST | **+25.9** strong | **+21.4** | **+23.6** |

- The registered numbers stay. I suggest that the first two rows carry no claim.
- What speaks against it: rounds 33-64 are also earlier in training, so the change can come from the round and not from the position. This check cannot tell them apart. The windows are parts of the same runs, so agreement is no new confirmation.
- Safe: "The main comparisons kept their direction in rounds 33-64 and 89-96, except for FedRolex under label flips." Do not write: "The results do not depend on the window."
- Place: one sentence in the main text, table in the appendix. IDS: different. There no clear result turned round.

## What changes in the first reading above

Every number in section 2 that was recomputed here is right. Section 1 is tested in Block 10. Four statements need care:

1. **Message 2, "6 of 9 clear".** Correct for rounds 65-96. One of the six on each dataset is a FedRolex result that is not clear over a whole rotation. The range -6.4 to +6.7 also mixes macro-F1 and the source-to-target rate, which we do not compare.
2. **Message 3 at 20 %.** Not only at 30 % is macro-F1 almost gone. ClusterFedAvg falls to **5.9** (CIFAR-10) and **9.4** (Fashion-MNIST), against 34.8 and 54.3 for FedAvg. It can hardly lose more. At 10 % it has 16.1 and 22.7 (Small 15.3, Medium 46.0, Large **6.7**), against 47.2 and 71.7.
3. **Message 3 on CIFAR-10** is clear but weak, not clear in rounds 33-64, and not clear with Medium alone. The strong evidence comes from Fashion-MNIST.
4. **Message 5 in HSM.** FedDF +7.2 on CIFAR-10 depends on how macro-F1 is averaged (A2).

## The 40 main contrasts in three windows

H1: mixed sizes minus FedAvg of the same sizes. H2: server training minus ClusterFedAvg. HM, 30 % attackers, positive is more damage. Targeted flip: rise of the source-to-target rate. All others: macro-F1. Bold is clear. The two check windows are exploratory. DC-FL is our own method.

**CIFAR-10**

| Contrast | Attack | Rounds 65-96, mean [95 %] | Seeds 42, 211, 307, 509, 701 | Strength | 33-64 | 89-96 |
|---|---|---|---|---|---:|---:|
| H1 HeteroFL | Sign flip 30 % | **+3.3** [1.5, 5.1] | +5.3 +2.5 +1.4 +4.0 +3.4 | strong | **+2.7** | **+3.6** |
| H1 HeteroFL | Random flip 30 % | -0.8 [-2.6, 1.0] | +1.5 -1.8 -2.0 -0.3 -1.4 | no clear direction | -0.8 | -1.1 |
| H1 HeteroFL | Targeted flip 30 % | +1.3 [-1.5, 4.2] | +2.3 +4.7 -0.9 +1.3 -0.7 | no clear direction | +2.4 | +1.4 |
| H1 HeteroFL | Gaussian 30 % | **+6.0** [4.0, 8.0] | +5.7 +4.5 +8.4 +4.7 +6.6 | strong | **+6.3** | **+6.0** |
| H1 FedRolex | Sign flip 30 % | **+3.6** [2.3, 5.0] | +5.2 +2.2 +3.3 +3.4 +3.9 | strong | **+1.8** | **+4.4** |
| H1 FedRolex | Random flip 30 % | **-1.2** [-2.1, -0.2] | -0.5 -1.3 -1.0 -0.7 -2.3 | moderate | **-3.0** | -0.7 |
| H1 FedRolex | Targeted flip 30 % | **+2.8** [1.8, 3.8] | +3.6 +3.4 +2.0 +3.1 +1.8 | strong | -2.3 | +3.6 |
| H1 FedRolex | Gaussian 30 % | **+5.8** [4.5, 7.0] | +7.3 +6.1 +4.7 +5.2 +5.5 | strong | **+3.7** | **+7.3** |
| H1 ClusterFedAvg | Sign flip 30 % | **+4.2** [3.2, 5.1] | +5.4 +4.2 +3.4 +4.2 +3.5 | strong | **+2.6** | **+4.8** |
| H1 ClusterFedAvg | Random flip 30 % | **+1.2** [0.5, 1.9] | +1.4 +2.0 +0.6 +1.4 +0.7 | strong | **+1.1** | **+1.1** |
| H1 ClusterFedAvg | Targeted flip 30 % | +0.6 [-1.8, 3.0] | -1.3 +2.8 -0.2 -0.7 +2.5 | no clear direction | -0.1 | +0.8 |
| H1 ClusterFedAvg | Gaussian 30 % | **+15.0** [14.2, 15.9] | +15.0 +15.6 +13.9 +15.2 +15.6 | strong | **+14.7** | **+15.3** |
| H2 DC-FL | Sign flip 30 % | **-2.1** [-3.6, -0.5] | -3.3 -3.6 -1.2 -1.4 -0.9 | moderate | -1.3 | **-2.1** |
| H2 DC-FL | Random flip 30 % | **-2.2** [-2.5, -1.8] | -1.9 -2.5 -2.1 -1.8 -2.5 | strong | **-2.9** | **-1.3** |
| H2 DC-FL | Targeted flip 30 % | -0.6 [-1.4, 0.3] | -0.6 -0.8 +0.4 -0.5 -1.5 | no clear direction | -0.9 | **-1.0** |
| H2 DC-FL | Gaussian 30 % | **-5.8** [-7.0, -4.6] | -5.9 -7.3 -4.7 -5.6 -5.5 | strong | **-5.2** | **-5.9** |
| H2 FedDF | Sign flip 30 % | **-1.2** [-2.3, -0.2] | -1.7 -2.2 -0.6 -0.1 -1.5 | weak | -0.6 | **-1.3** |
| H2 FedDF | Random flip 30 % | **-3.5** [-4.3, -2.8] | -3.0 -4.3 -3.0 -4.1 -3.3 | strong | **-5.5** | **-2.7** |
| H2 FedDF | Targeted flip 30 % | **-2.5** [-4.7, -0.4] | -0.9 -3.7 -1.1 -2.0 -4.9 | weak | -0.3 | **-3.9** |
| H2 FedDF | Gaussian 30 % | -0.3 [-1.2, 0.6] | +0.5 -0.6 +0.2 -0.4 -1.3 | no clear direction | +0.6 | -0.3 |

**Fashion-MNIST**

| Contrast | Attack | Rounds 65-96, mean [95 %] | Seeds 42, 211, 307, 509, 701 | Strength | 33-64 | 89-96 |
|---|---|---|---|---|---:|---:|
| H1 HeteroFL | Sign flip 30 % | **+1.7** [1.4, 2.0] | +1.9 +1.5 +1.5 +1.7 +2.1 | strong | **+1.6** | **+1.8** |
| H1 HeteroFL | Random flip 30 % | **-6.4** [-7.3, -5.4] | -5.5 -5.7 -7.2 -6.4 -7.1 | strong | **-8.7** | **-4.8** |
| H1 HeteroFL | Targeted flip 30 % | +0.9 [-1.6, 3.5] | +1.2 +3.5 +1.0 +1.3 -2.2 | no clear direction | +0.3 | +0.9 |
| H1 HeteroFL | Gaussian 30 % | **+2.9** [2.0, 3.7] | +3.5 +1.9 +2.2 +3.4 +3.2 | strong | **+2.4** | **+3.3** |
| H1 FedRolex | Sign flip 30 % | **+6.6** [5.5, 7.6] | +7.3 +6.3 +7.3 +5.2 +6.7 | strong | **+8.8** | **+5.9** |
| H1 FedRolex | Random flip 30 % | **+2.2** [1.7, 2.7] | +2.0 +2.9 +2.0 +1.9 +2.2 | strong | **-1.8** | **+2.8** |
| H1 FedRolex | Targeted flip 30 % | **+6.7** [5.3, 8.2] | +7.2 +7.0 +7.7 +7.0 +4.7 | strong | +2.2 | **+7.3** |
| H1 FedRolex | Gaussian 30 % | **+25.9** [24.4, 27.3] | +24.7 +26.3 +27.3 +26.4 +24.6 | strong | **+21.4** | **+27.7** |
| H1 ClusterFedAvg | Sign flip 30 % | **+1.5** [1.3, 1.7] | +1.4 +1.4 +1.5 +1.4 +1.8 | strong | **+0.8** | **+1.6** |
| H1 ClusterFedAvg | Random flip 30 % | +0.8 [-0.5, 2.0] | +2.1 -0.1 +1.5 +0.2 +0.1 | no clear direction | **+1.9** | +0.2 |
| H1 ClusterFedAvg | Targeted flip 30 % | +0.6 [-2.1, 3.4] | -0.5 +3.9 +0.3 +1.5 -2.1 | no clear direction | -0.2 | +0.9 |
| H1 ClusterFedAvg | Gaussian 30 % | **+8.2** [7.5, 8.8] | +8.0 +8.6 +8.4 +8.5 +7.3 | strong | **+8.0** | **+8.5** |
| H2 DC-FL | Sign flip 30 % | **-1.3** [-1.5, -1.0] | -1.3 -1.0 -1.1 -1.3 -1.6 | strong | **-0.7** | **-1.4** |
| H2 DC-FL | Random flip 30 % | **-5.5** [-7.4, -3.7] | -6.0 -5.6 -6.8 -3.0 -6.3 | strong | **-6.6** | **-4.6** |
| H2 DC-FL | Targeted flip 30 % | -1.9 [-3.9, 0.2] | -3.0 -3.5 +0.6 -2.3 -1.1 | no clear direction | -1.7 | -1.6 |
| H2 DC-FL | Gaussian 30 % | **-5.5** [-6.5, -4.5] | -4.7 -6.6 -5.4 -5.9 -4.8 | strong | **-5.3** | **-5.9** |
| H2 FedDF | Sign flip 30 % | -0.1 [-0.5, 0.3] | -0.2 +0.1 -0.1 +0.3 -0.5 | no clear direction | +0.1 | -0.2 |
| H2 FedDF | Random flip 30 % | **-8.5** [-9.9, -7.2] | -9.5 -7.9 -9.8 -7.1 -8.3 | strong | **-14.5** | **-6.1** |
| H2 FedDF | Targeted flip 30 % | **-4.4** [-7.3, -1.4] | -3.9 -7.6 -4.1 -5.2 -1.0 | moderate | **-4.6** | **-4.1** |
| H2 FedDF | Gaussian 30 % | -0.8 [-1.8, 0.3] | +0.4 -0.3 -1.0 -1.6 -1.4 | no clear direction | **-0.6** | -1.1 |

# Block 2: what does heterogeneity cost without attack, and which models are weak? (B1, B2)

Tool: `tools/ids/image_clean.py` with `test_image_clean.py`. The definitions were pushed (409f912) before the run. The split of the gap and the relative damage were added after the first run. Figure: `fig_b2_images.png`, `notebooks/image_figure_score.ipynb`.

Labels: the clean scores and the relative damage are registered (secondary). Everything else is exploratory.

## B1. Clean macro-F1 by condition, method, size and class

**Answer.** Non-IID data cost much without any attack. Mixed sizes cost little with IID data (FedRolex excepted) and much more with non-IID data.

Clean macro-F1 (%), rounds 65-96, mean of five seeds, lowest seed in brackets. \* = weak, below 30 % in at least one seed.

| Condition, method | CIFAR-10: mean | Small | Medium | Large | 161-192 | Fashion-MNIST: mean | Small | Medium | Large | 161-192 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HOM FedAvg | 78.9 | 71.2 (70.9) | 80.0 (79.5) | 85.4 (85.1) | 83.2 | 92.2 | 90.6 (90.4) | 92.3 (92.1) | 93.5 (93.2) | 93.3 |
| HM HeteroFL | 75.3 | 67.2 (65.6) | 76.1 (75.5) | 82.6 (82.4) | 79.3 | 90.8 | 88.4 (87.8) | 91.1 (91.0) | 92.8 (92.3) | 92.1 |
| HM FedRolex | 56.7 | 32.4 (31.4) | 57.4 (56.6) | 80.5 (80.1) | 63.3 | 79.1 | 63.0 (61.8) | 82.4 (81.4) | 91.8 (91.5) | 85.7 |
| HM ClusterFedAvg | 77.2 | 70.3 (69.9) | 78.2 (77.6) | 83.0 (82.7) | 80.2 | 91.7 | 90.3 (90.0) | 92.0 (91.8) | 92.7 (92.5) | 92.4 |
| HM FedDF | 75.9 | 70.7 (70.2) | 77.3 (77.2) | 79.7 (79.1) | 78.3 | 91.3 | 90.5 (90.4) | 91.5 (91.3) | 91.9 (91.6) | 91.9 |
| HM DC-FL | 76.7 | 69.1 (68.5) | 78.4 (77.9) | 82.7 (82.2) | 79.8 | 91.8 | 90.6 (90.3) | 92.1 (91.8) | 92.8 (92.5) | 92.4 |
| HS FedAvg | 53.4 | 47.4 (44.0) | 55.2 (51.8) | 57.6 (55.8) | 63.9 | 79.7 | 76.4 (69.1) | 80.1 (74.0) | 82.5 (77.0) | 85.9 |
| HSM HeteroFL | 38.4 | 30.6 (24.3)* | 41.0 (35.3) | 43.6 (31.0) | 46.2 | 69.5 | 61.9 (52.8) | 74.1 (68.3) | 72.6 (59.3) | 71.6 |
| HSM FedRolex | 28.6 | 14.9 (11.9)* | 28.4 (24.6)* | 42.5 (28.0)* | 33.7 | 53.1 | 31.9 (27.3)* | 55.5 (51.0) | 71.9 (55.4) | 60.4 |
| HSM ClusterFedAvg | 35.3 | 29.4 (23.0)* | 39.9 (31.4) | 36.5 (22.4)* | 46.4 | 67.8 | 61.8 (48.9) | 72.2 (58.8) | 69.2 (51.0) | 70.2 |
| HSM FedDF | 42.3 | 36.8 (33.0) | 42.9 (36.7) | 47.2 (41.0) | 43.7 | 79.4 | 77.5 (73.7) | 80.2 (76.7) | 80.4 (76.6) | 79.3 |
| HSM DC-FL | 39.0 | 36.8 (31.4) | 39.3 (32.3) | 40.9 (30.0)* | 46.9 | 74.3 | 73.1 (67.7) | 75.2 (72.9) | 74.7 (71.1) | 83.2 |

DC-FL Large on CIFAR-10 is only just weak: 29.99 in seed 211, printed as 30.0.

**Cost without attack, CIFAR-10**

| Clean macro-F1 | Rounds 65-96, mean [95 %] | Seeds 42, 211, 307, 509, 701 | Strength | Rounds 161-192 |
|---|---|---|---|---:|
| HS - HOM | **-25.4** [-28.4, -22.5] | -22.5 -23.5 -25.9 -27.5 -27.8 | strong | **-19.3** |
| HM HeteroFL - HOM | **-3.6** [-4.3, -2.8] | -3.0 -3.6 -4.4 -3.8 -2.9 | strong | **-4.0** |
| HM FedRolex - HOM | **-22.1** [-22.8, -21.5] | -22.0 -22.1 -22.2 -22.9 -21.4 | strong | **-20.0** |
| HM ClusterFedAvg - HOM | **-1.7** [-2.0, -1.3] | -1.7 -1.4 -1.9 -2.0 -1.5 | strong | **-3.0** |
| HM FedDF - HOM | **-2.9** [-3.3, -2.6] | -2.9 -2.6 -3.0 -3.4 -2.8 | strong | **-4.9** |
| HM DC-FL - HOM | **-2.1** [-2.4, -1.9] | -2.3 -2.0 -2.3 -2.3 -1.8 | strong | **-3.4** |
| HSM HeteroFL - HS | **-15.1** [-17.6, -12.6] | -16.3 -11.9 -17.1 -15.4 -14.7 | strong | **-17.7** |
| HSM FedRolex - HS | **-24.8** [-28.9, -20.8] | -27.9 -24.6 -20.9 -22.5 -28.4 | strong | **-30.3** |
| HSM ClusterFedAvg - HS | **-18.2** [-21.1, -15.2] | -19.2 -18.2 -19.7 -14.1 -19.6 | strong | **-17.5** |
| HSM FedDF - HS | **-11.1** [-13.8, -8.5] | -9.5 -13.9 -12.6 -10.9 -8.7 | strong | **-20.2** |
| HSM DC-FL - HS | **-14.4** [-18.9, -10.0] | -14.6 -17.6 -16.2 -8.4 -15.5 | strong | **-17.1** |
| HM FedDF - ClusterFedAvg | **-1.3** [-1.4, -1.1] | -1.2 -1.3 -1.1 -1.4 -1.3 | strong | **-1.9** |
| HM DC-FL - ClusterFedAvg | **-0.5** [-0.6, -0.3] | -0.6 -0.6 -0.4 -0.3 -0.4 | strong | -0.4 |
| HSM FedDF - ClusterFedAvg | **+7.0** [2.9, 11.2] | +9.7 +4.3 +7.1 +3.2 +10.9 | strong | -2.7 |
| HSM DC-FL - ClusterFedAvg | **+3.7** [1.3, 6.1] | +4.6 +0.6 +3.5 +5.7 +4.1 | strong | +0.4 |
| Both kinds minus their sum, HeteroFL | **-11.5** [-13.9, -9.1] | -13.2 -8.2 -12.7 -11.6 -11.8 | strong | **-13.8** |
| Both kinds minus their sum, FedRolex | -2.7 [-7.3, 1.8] | -5.8 -2.5 +1.3 +0.4 -7.0 | no clear direction | **-10.3** |
| Both kinds minus their sum, ClusterFedAvg | **-16.5** [-19.6, -13.4] | -17.5 -16.9 -17.8 -12.1 -18.1 | strong | **-14.5** |
| Both kinds minus their sum, FedDF | **-8.2** [-10.9, -5.5] | -6.6 -11.3 -9.5 -7.5 -6.0 | strong | **-15.3** |
| Both kinds minus their sum, DC-FL | **-12.3** [-16.9, -7.8] | -12.3 -15.6 -13.9 -6.1 -13.6 | strong | **-13.7** |

**Cost without attack, Fashion-MNIST**

| Clean macro-F1 | Rounds 65-96, mean [95 %] | Seeds 42, 211, 307, 509, 701 | Strength | Rounds 161-192 |
|---|---|---|---|---:|
| HS - HOM | **-12.5** [-17.4, -7.6] | -9.3 -9.0 -12.3 -13.0 -18.8 | strong | **-7.4** |
| HM HeteroFL - HOM | **-1.4** [-1.6, -1.2] | -1.3 -1.2 -1.4 -1.4 -1.7 | strong | **-1.2** |
| HM FedRolex - HOM | **-13.1** [-13.4, -12.7] | -12.9 -12.9 -12.9 -13.4 -13.4 | strong | **-7.6** |
| HM ClusterFedAvg - HOM | **-0.5** [-0.6, -0.4] | -0.4 -0.5 -0.5 -0.6 -0.5 | strong | **-0.9** |
| HM FedDF - HOM | **-0.9** [-0.9, -0.8] | -0.9 -0.9 -0.9 -0.9 -0.8 | strong | **-1.4** |
| HM DC-FL - HOM | **-0.3** [-0.4, -0.2] | -0.2 -0.4 -0.3 -0.4 -0.3 | strong | **-0.9** |
| HSM HeteroFL - HS | **-10.1** [-13.1, -7.1] | -10.2 -12.5 -11.0 -6.1 -10.8 | strong | **-14.2** |
| HSM FedRolex - HS | **-26.5** [-29.4, -23.7] | -25.7 -29.6 -27.1 -23.3 -27.1 | strong | **-25.5** |
| HSM ClusterFedAvg - HS | **-11.9** [-17.8, -6.0] | -9.9 -12.2 -19.6 -6.9 -10.9 | strong | **-15.7** |
| HSM FedDF - HS | -0.3 [-2.4, 1.8] | -1.3 -0.7 -2.1 +0.2 +2.3 | no clear direction | **-6.5** |
| HSM DC-FL - HS | **-5.3** [-7.6, -3.0] | -6.7 -7.5 -4.9 -4.7 -2.8 | strong | **-2.7** |
| HM FedDF - ClusterFedAvg | **-0.4** [-0.5, -0.3] | -0.4 -0.4 -0.5 -0.2 -0.3 | strong | **-0.5** |
| HM DC-FL - ClusterFedAvg | **+0.2** [0.1, 0.2] | +0.2 +0.1 +0.2 +0.2 +0.2 | strong | +0.0 |
| HSM FedDF - ClusterFedAvg | **+11.6** [6.6, 16.6] | +8.7 +11.6 +17.5 +7.1 +13.2 | strong | **+9.2** |
| HSM DC-FL - ClusterFedAvg | **+6.6** [0.3, 12.9] | +3.3 +4.7 +14.7 +2.1 +8.1 | weak | **+13.0** |
| Both kinds minus their sum, HeteroFL | **-8.7** [-11.8, -5.7] | -8.9 -11.3 -9.7 -4.7 -9.2 | strong | **-13.0** |
| Both kinds minus their sum, FedRolex | **-13.5** [-16.5, -10.4] | -12.8 -16.7 -14.3 -9.9 -13.7 | strong | **-18.0** |
| Both kinds minus their sum, ClusterFedAvg | **-11.4** [-17.4, -5.5] | -9.5 -11.7 -19.2 -6.2 -10.4 | strong | **-14.8** |
| Both kinds minus their sum, FedDF | +0.6 [-1.5, 2.6] | -0.4 +0.2 -1.2 +1.1 +3.1 | no clear direction | **-5.2** |
| Both kinds minus their sum, DC-FL | **-5.0** [-7.3, -2.7] | -6.4 -7.2 -4.6 -4.3 -2.5 | strong | -1.8 |

Negative is a lower clean score. Bold is clear. FedRolex over a whole rotation (33-96): HM minus HOM **-22.3** and **-16.1**, HSM minus HS **-24.1** and **-27.3**, all strong.

- **Per size:** in 66 comparisons with same-size FedAvg, no size of any method is clearly higher. 57 are clearly lower. FedRolex in HM costs Small the most (-38.9 and -27.6) and Large little (-4.9 and -1.7). FedDF is the other way round: Small -0.5 and -0.1 (not clear), Large -5.7 and -1.6.
- **Both kinds together cost more than their sum**, already without attack: -8.2 to -16.5 on CIFAR-10 and -5.0 to -13.5 on Fashion-MNIST. FedDF on Fashion-MNIST (+0.6) and FedRolex on CIFAR-10 (-2.7) show no clear direction.
- **Server training in HSM starts higher than ClusterFedAvg:** FedDF +7.0 and +11.6 (strong), DC-FL +3.7 (strong) and +6.6 (weak). On CIFAR-10 neither is clear any more in rounds 161-192.
- **Clean models still learn in rounds 65-96.** HS rises from 53.4 to 63.9 and from 79.7 to 85.9 until rounds 161-192. Every clear HM, HS and HSM cost keeps its direction.
- **FedRolex and the position (registered check).** A clean model of round 96 or 192 was scored at all 64 positions. Small and Medium never reach same-size FedAvg at any position (0 of 5,120 scores), Large has only one score and is lower too. So the low score does not come from the position we evaluate. But the position matters: Small on CIFAR-10 in HM goes from 14.9 to 49.3 in round 96 (lowest and highest position, mean of the seeds). This supports the FedRolex rule.
- **Classes.** With IID data the weakest class is cat or Shirt, in every method and seed. Non-IID data lower every CIFAR-10 class by 20.0 to 28.7 points (all clear). On Fashion-MNIST Shirt loses 30.5 [15.4, 45.6], Trouser 1.2 and Bag 1.3.
- **Classes never recognised:** seven clean models, all Small and all in HSM. T-shirt/top in seed 211 (HeteroFL, ClusterFedAvg, FedRolex): the Small group holds only 121 of 16,200 rows of it. Dog (307, HeteroFL) and cat (701, HeteroFL, FedRolex, DC-FL) on CIFAR-10: 4.1 and 4.9 % of the rows, so few rows alone do not explain it.
- **What speaks against it:** HSM differs from HS in two ways at once, the sizes and only ten clients per separate model. The cost cannot be assigned to one of them.
- Safe: "Without attack, non-IID data lowered macro-F1 by 25.4 points on CIFAR-10 and by 12.5 on Fashion-MNIST. With IID data, mixed model sizes cost at most 3.6 points, except for FedRolex." Do not write: "Mixed model sizes are harmless without attack."
- Place: clean table in the main text, costs and classes in the appendix.
- **IDS: same direction** (HS minus HOM -3.6 and -10.7, HSM ClusterFedAvg minus HS -16.5 and -6.6), but the images lose more from non-IID data.

## B2. Weak and unstable models; clean score, damage and score under attack

**Answer.** A weak start often goes with small damage here, but almost only with non-IID data. Under sign flipping all mixed-size models end near the bottom, so their damage mostly shows how high they started.

**Clean / damage (in % of clean) / under attack (worst size to best size).** Macro-F1, rounds 65-96. Bold: below 15 %. Collapsed runs are left out, so those scores are probably too high.

**CIFAR-10**

| Condition, method | Random flip 30 % | Sign flip 30 % | Targeted flip 30 % | Gaussian 30 % | Sign flip 20 % | Sign flip 10 % |
|---|---:|---:|---:|---:|---:|---:|
| HOM FedAvg | 78.9 / 10.6 (14 %) / 68.3 (60 to 76) | 78.9 / 11.1 (14 %) / 67.8 (60 to 74) | 78.9 / 2.7 (4 %) / 76.1 (68 to 83) | 78.9 / 28.9 (37 %) / 49.9 (34 to 64) | 78.9 / 5.7 (7 %) / 73.1 (65 to 80) | 78.9 / 2.2 (3 %) / 76.6 (69 to 83) |
| HM HeteroFL | 75.3 / 9.8 (13 %) / 65.5 (57 to 73) | 75.3 / 14.4 (19 %) / 60.9 (54 to 66) | 75.3 / 3.2 (4 %) / 72.1 (63 to 80) | 75.3 / 34.9 (47 %) / 40.4 (33 to 46) | 75.3 / 7.1 (9 %) / 68.2 (61 to 75) | 75.3 / 3.0 (4 %) / 72.3 (64 to 80) |
| HM FedRolex | 56.7 / 9.4 (18 %) / 47.3 (25 to 72) | 56.7 / 14.7 (28 %) / 42.1 (21 to 66) | 56.7 / 3.2 (6 %) / 53.5 (30 to 78) | 56.7 / 34.7 (64 %) / 22.1 (9 to 41) | 56.7 / 7.9 (16 %) / 48.8 (26 to 74) | 56.7 / 3.1 (6 %) / 53.7 (30 to 78) |
| HM ClusterFedAvg | 77.2 / 11.8 (15 %) / 65.4 (59 to 72) | 77.2 / 15.2 (20 %) / 61.9 (57 to 66) | 77.2 / 3.0 (4 %) / 74.2 (67 to 80) | 77.2 / 43.9 (58 %) / 33.2 (19 to 49) | 77.2 / 7.0 (9 %) / 70.1 (64 to 75) | 77.2 / 2.8 (4 %) / 74.4 (68 to 80) |
| HM FedDF | 75.9 / 8.2 (11 %) / 67.7 (61 to 74) | 75.9 / 14.0 (18 %) / 61.9 (59 to 64) | 75.9 / 3.1 (4 %) / 72.8 (68 to 76) | 75.9 / 43.6 (58 %) / 32.3 (21 to 44) | 75.9 / 7.0 (9 %) / 68.9 (65 to 72) | 75.9 / 2.8 (4 %) / 73.1 (69 to 76) |
| HM DC-FL | 76.7 / 9.6 (12 %) / 67.1 (61 to 72) | 76.7 / 13.2 (17 %) / 63.6 (59 to 67) | 76.7 / 2.9 (4 %) / 73.9 (66 to 80) | 76.7 / 38.2 (50 %) / 38.6 (27 to 48) | 76.7 / 6.3 (8 %) / 70.4 (65 to 75) | 76.7 / 2.4 (3 %) / 74.3 (68 to 80) |
| HS FedAvg | 53.4 / 18.4 (35 %) / 35.0 (29 to 40) | 53.4 / 40.6 (76 %) / **12.8 (11 to 15)** | 53.4 / 2.6 (5 %) / 50.8 (45 to 56) | 53.4 / 26.6 (51 %) / 26.8 (17 to 37) | 53.4 / 18.6 (35 %) / 34.8 (29 to 39) | 53.4 / 6.2 (12 %) / 47.2 (40 to 52) |
| HSM HeteroFL | 38.4 / 15.0 (40 %) / 23.4 (17 to 30) | 38.4 / 35.7 (93 %) / **2.6 (2 to 3)** | 38.4 / 1.4 (4 %) / 37.0 (28 to 45) | 38.4 / 21.9 (56 %) / 16.5 (14 to 19) | 38.4 / 33.6 (86 %) / **4.8 (4 to 6)** | 38.4 / 23.9 (62 %) / **14.5 (10 to 18)** |
| HSM FedRolex | 28.6 / 10.6 (35 %) / 18.0 (11 to 26) | 28.6 / 25.3 (87 %) / **3.3 (3 to 4)** | 28.6 / 1.3 (4 %) / 27.2 (15 to 40) | 28.6 / 17.6 (61 %) / **11.0 (6 to 17)** | 28.6 / 21.5 (74 %) / **7.1 (4 to 10)** | 28.6 / 13.7 (48 %) / **14.9 (9 to 22)** |
| HSM ClusterFedAvg | 35.3 / 13.1 (38 %) / 22.1 (16 to 29) | 35.3 / 32.9 (93 %) / **2.3 (2 to 3)** | 35.3 / 0.8 (2 %) / 34.4 (27 to 43) | 35.3 / 22.6 (64 %) / **12.6 (9 to 16)** | 35.3 / 29.3 (84 %) / **5.9 (2 to 12)** | 35.3 / 19.2 (56 %) / 16.1 (5 to 28) |
| HSM FedDF | 42.3 / 16.9 (40 %) / 25.4 (19 to 30) | 40.7 / 38.4 (94 %) / **2.3 (2 to 3)**, 4 coll. | 42.3 / 2.0 (5 %) / 40.3 (34 to 47) | 42.3 / 28.7 (68 %) / **13.6 (10 to 17)** | 42.3 / 36.6 (86 %) / **5.7 (3 to 11)** | 42.3 / 27.5 (65 %) / **14.8 (4 to 23)** |
| HSM DC-FL | 39.0 / 15.0 (38 %) / 24.0 (20 to 28) | 39.3 / 37.0 (94 %) / **2.3 (2 to 3)**, 1 coll. | 39.0 / 2.7 (6 %) / 36.3 (32 to 40) | 39.0 / 25.4 (65 %) / **13.5 (11 to 16)** | 39.0 / 31.9 (82 %) / **7.0 (3 to 12)** | 39.0 / 20.8 (52 %) / 18.1 (9 to 27) |

**Fashion-MNIST**

| Condition, method | Random flip 30 % | Sign flip 30 % | Targeted flip 30 % | Gaussian 30 % | Sign flip 20 % | Sign flip 10 % |
|---|---:|---:|---:|---:|---:|---:|
| HOM FedAvg | 92.2 / 12.0 (13 %) / 80.2 (76 to 84) | 92.2 / 2.4 (3 %) / 89.7 (88 to 91) | 92.2 / 2.3 (2 %) / 89.9 (88 to 91) | 92.2 / 7.7 (8 %) / 84.4 (78 to 89) | 92.2 / 1.2 (1 %) / 90.9 (89 to 92) | 92.2 / 0.4 (0 %) / 91.8 (90 to 93) |
| HM HeteroFL | 90.8 / 5.6 (6 %) / 85.2 (81 to 88) | 90.8 / 4.1 (5 %) / 86.6 (84 to 89) | 90.8 / 2.5 (3 %) / 88.3 (85 to 91) | 90.8 / 10.6 (12 %) / 80.2 (75 to 84) | 90.8 / 2.0 (2 %) / 88.7 (86 to 91) | 90.8 / 0.8 (1 %) / 90.0 (87 to 92) |
| HM FedRolex | 79.1 / 14.1 (19 %) / 65.0 (46 to 85) | 79.1 / 9.0 (13 %) / 70.1 (49 to 88) | 79.1 / 3.5 (5 %) / 75.6 (59 to 89) | 79.1 / 33.6 (46 %) / 45.5 (18 to 82) | 79.1 / 4.5 (6 %) / 74.6 (55 to 90) | 79.1 / 1.7 (2 %) / 77.4 (60 to 91) |
| HM ClusterFedAvg | 91.7 / 12.7 (14 %) / 79.0 (75 to 82) | 91.7 / 3.9 (4 %) / 87.7 (86 to 89) | 91.7 / 2.3 (3 %) / 89.3 (88 to 91) | 91.7 / 15.9 (17 %) / 75.8 (64 to 85) | 91.7 / 1.7 (2 %) / 90.0 (89 to 91) | 91.7 / 0.7 (1 %) / 91.0 (90 to 92) |
| HM FedDF | 91.3 / 4.2 (5 %) / 87.1 (86 to 89) | 91.3 / 3.8 (4 %) / 87.4 (87 to 88) | 91.3 / 1.9 (2 %) / 89.4 (89 to 90) | 91.3 / 15.1 (17 %) / 76.2 (70 to 80) | 91.3 / 1.7 (2 %) / 89.6 (89 to 90) | 91.3 / 0.7 (1 %) / 90.6 (90 to 91) |
| HM DC-FL | 91.8 / 7.2 (8 %) / 84.7 (83 to 85) | 91.8 / 2.7 (3 %) / 89.2 (88 to 90) | 91.8 / 2.0 (2 %) / 89.9 (88 to 91) | 91.8 / 10.4 (11 %) / 81.4 (76 to 85) | 91.8 / 1.4 (2 %) / 90.4 (90 to 91) | 91.8 / 0.5 (1 %) / 91.3 (90 to 92) |
| HS FedAvg | 79.7 / 15.6 (20 %) / 64.0 (61 to 66) | 79.7 / 68.2 (86 %) / **11.4 (8 to 14)** | 79.7 / 4.2 (5 %) / 75.5 (72 to 78) | 79.7 / 11.4 (14 %) / 68.3 (60 to 77) | 79.7 / 25.4 (32 %) / 54.3 (51 to 57) | 79.7 / 7.9 (10 %) / 71.7 (69 to 74) |
| HSM HeteroFL | 69.5 / 20.8 (30 %) / 48.7 (41 to 55) | 68.8 / 65.2 (95 %) / **3.5 (3 to 4)**, 1 coll. | 69.5 / 3.0 (4 %) / 66.5 (58 to 74) | 69.5 / 18.1 (26 %) / 51.4 (42 to 60) | 69.5 / 64.5 (93 %) / **5.0 (4 to 7)** | 69.5 / 56.7 (81 %) / **12.8 (7 to 19)** |
| HSM FedRolex | 53.1 / 17.5 (34 %) / 35.6 (20 to 50) | 53.1 / 48.5 (91 %) / **4.7 (3 to 6)** | 53.1 / 1.5 (2 %) / 51.6 (32 to 68) | 53.1 / 24.8 (53 %) / 28.3 (9 to 55) | 53.1 / 46.9 (88 %) / **6.2 (4 to 8)** | 53.1 / 41.6 (77 %) / **11.5 (9 to 15)** |
| HSM ClusterFedAvg | 67.8 / 20.7 (31 %) / 47.0 (38 to 55) | 66.9 / 63.7 (95 %) / **3.3 (2 to 4)**, 1 coll. | 67.8 / 1.8 (2 %) / 65.9 (61 to 72) | 67.8 / 24.1 (36 %) / 43.6 (31 to 56) | 67.8 / 58.4 (87 %) / **9.4 (4 to 17)** | 67.8 / 45.1 (68 %) / 22.7 (7 to 51) |
| HSM FedDF | 79.4 / 14.3 (18 %) / 65.0 (61 to 68) | 78.5 / 74.8 (95 %) / **3.7 (2 to 5)**, 3 coll. | 79.4 / 4.7 (6 %) / 74.7 (74 to 76) | 79.4 / 30.4 (38 %) / 49.0 (38 to 58) | 79.4 / 71.0 (90 %) / **8.3 (4 to 15)** | 79.4 / 64.6 (81 %) / **14.7 (5 to 27)** |
| HSM DC-FL | 74.3 / 16.1 (22 %) / 58.2 (56 to 60) | 74.6 / 71.0 (95 %) / **3.6 (2 to 5)**, 3 coll. | 74.3 / 0.8 (1 %) / 73.6 (72 to 75) | 74.3 / 21.2 (29 %) / 53.1 (48 to 57) | 74.3 / 61.9 (83 %) / **12.4 (4 to 22)** | 74.3 / 39.5 (53 %) / 34.8 (18 to 53) |

The targeted flip is made to raise the source-to-target rate, not to lower macro-F1. Its rate is in the figure and in Block 6.

**1. How much of the gap between HSM and HS was there without attack?** ClusterFedAvg minus FedAvg, macro-F1:

| Sign flip | Dataset | Gap without attack | Extra damage | Gap under attack | Scores under attack | Extra damage in % of clean |
|---|---|---:|---:|---:|---:|---:|
| 20 % | CIFAR-10 | **-18.2** | **+10.8** weak | **-28.9** [-36.0, -21.8] | **5.9** and 34.8 | **+49.1** [36.6, 61.7] strong |
| 20 % | Fashion-MNIST | **-11.9** | **+33.0** strong | **-44.9** [-62.9, -26.8] | **9.4** and 54.3 | **+54.4** [34.4, 74.4] strong |
| 10 % | CIFAR-10 | **-18.2** | **+13.0** weak | **-31.1** [-39.7, -22.6] | 16.1 and 47.2 | **+44.3** [19.0, 69.5] strong |
| 10 % | Fashion-MNIST | **-11.9** | **+37.1** strong | **-49.0** [-56.9, -41.2] | 22.7 and 71.7 | **+57.5** [49.3, 65.7] strong |

- On CIFAR-10, 63 % of the gap at 20 % was there before the attack. On Fashion-MNIST 27 %. On IDS 40 % (5G-NIDD) and 24 % (ToN-IoT), from the frozen numbers.
- The relative damage is registered to stand beside the damage in points. It does not replace it. Message 3 on CIFAR-10 stays weak in the main measure.

**2. Does a weak start go with small damage?** Rank correlation over the five methods, one per seed. Six attack settings, two datasets, HM and HSM: 24 cases, 22 without missing runs.

| | Weaker methods lose less | Weaker methods lose more | No clear direction |
|---|---:|---:|---:|
| HM | 1 of 12 | 6 of 12 | 5 of 12 |
| HSM | **5 of 10** | 0 of 10 | 5 of 10 |

**3. FedRolex against HeteroFL and ClusterFedAvg.** 62 complete comparisons, with these two methods only (FedDF and DC-FL are not in them). FedRolex loses clearly less in 15 (14 of them also over a whole rotation). Its macro-F1 under attack is clearly higher in **0**, clearly lower in 50. Eight of the 15 cases are sign flips in HSM. The four at 20 %:

| HSM, FedRolex minus | Attack | Dataset | Damage, 65-96 | Damage, 33-96 | Macro-F1 under attack, both |
|---|---|---|---:|---:|---:|
| ClusterFedAvg | Sign flip 20 % | CIFAR-10 | **-7.9** | **-6.5** | **7.1** and **5.9** |
| ClusterFedAvg | Sign flip 20 % | Fashion-MNIST | **-11.5** | **-12.6** | **6.2** and **9.4** |
| HeteroFL | Sign flip 20 % | CIFAR-10 | **-12.1** | **-10.1** | **7.1** and **4.8** |
| HeteroFL | Sign flip 20 % | Fashion-MNIST | **-17.6** | **-17.8** | **6.2** and **5.0** |

**4. Weak sizes.** Eight, all in HSM: on CIFAR-10 HeteroFL Small, FedRolex all three, ClusterFedAvg Small and Large, DC-FL Large; on Fashion-MNIST FedRolex Small. In rounds 161-192 three of the eight are still below 30 % in a seed (HeteroFL Small, FedRolex Small, ClusterFedAvg Large, all CIFAR-10).

80 contrasts have a weak size. Of the 42 clear ones 16 stay clear without it, 14 do not, and 12 have no size left (FedRolex on CIFAR-10). 5 become clear. Those are not used.

| Contrast | Dataset | Attack | All sizes | Without the weak sizes | Sizes left |
|---|---|---|---:|---:|---|
| H1, HSM, HeteroFL | CIFAR-10 | Sign flip 20 % | **+15.0** weak | **+18.9** strong | medium, large |
| H1, HSM, HeteroFL | CIFAR-10 | Sign flip 10 % | **+17.7** weak | **+22.6** strong | medium, large |
| H1, HSM, HeteroFL | CIFAR-10 | Random flip 30 % | **-3.5** weak | -2.1 | medium, large |
| H1, HSM, HeteroFL | CIFAR-10 | Random flip 10 % | **-1.7** weak | **-1.4** weak | medium, large |
| H1, HSM, HeteroFL | CIFAR-10 | Targeted flip 30 % | -1.1 | **-5.9** strong | medium, large |
| H1, HSM, HeteroFL | CIFAR-10 | Gaussian 30 % | **-4.7** strong | -0.1 | medium, large |
| H1, HSM, FedRolex | Fashion-MNIST | Sign flip 30 % | **-19.8** strong | **-10.5** weak | medium, large |
| H1, HSM, FedRolex | Fashion-MNIST | Sign flip 20 % | **+21.5** weak | **+29.1** moderate | medium, large |
| H1, HSM, FedRolex | Fashion-MNIST | Sign flip 10 % | **+33.7** strong | **+42.0** strong | medium, large |
| H1, HSM, FedRolex | Fashion-MNIST | Gaussian 30 % | **+13.4** strong | **+17.1** strong | medium, large |
| H1, HSM, ClusterFedAvg | CIFAR-10 | Sign flip 20 % | **+10.8** weak | +12.7 | medium |
| H1, HSM, ClusterFedAvg | CIFAR-10 | Sign flip 10 % | **+13.0** weak | +9.7 | medium |
| H1, HSM, ClusterFedAvg | CIFAR-10 | Random flip 30 % | **-5.3** strong | -6.3 | medium |
| H1, HSM, ClusterFedAvg | CIFAR-10 | Targeted flip 30 % | -7.4 | **-12.6** strong | medium |
| H2, HSM, FedDF | CIFAR-10 | Sign flip 20 % | **+7.2** strong | +3.2 | medium |
| H2, HSM, FedDF | CIFAR-10 | Targeted flip 30 % | **+15.2** strong | +10.3 | medium |
| H2, HSM, FedDF | CIFAR-10 | Gaussian 30 % | **+6.1** strong | +2.1 | medium |
| H2, HSM, DC-FL | CIFAR-10 | Gaussian 30 % | **+2.8** weak | -1.5 | medium |
| Both kinds minus their sum, HeteroFL | CIFAR-10 | Sign flip 20 % | **+13.6** weak | **+17.0** moderate | medium, large |
| Both kinds minus their sum, HeteroFL | CIFAR-10 | Sign flip 10 % | **+17.0** weak | **+21.9** strong | medium, large |
| Both kinds minus their sum, HeteroFL | CIFAR-10 | Random flip 20 % | **-2.6** weak | -1.7 | medium, large |
| Both kinds minus their sum, HeteroFL | CIFAR-10 | Random flip 10 % | **-2.1** strong | **-2.1** moderate | medium, large |
| Both kinds minus their sum, HeteroFL | CIFAR-10 | Targeted flip 30 % | -2.5 | **-7.1** strong | medium, large |
| Both kinds minus their sum, HeteroFL | CIFAR-10 | Gaussian 30 % | **-10.7** strong | **-10.4** strong | medium, large |
| Both kinds minus their sum, FedRolex | Fashion-MNIST | Sign flip 30 % | **-26.3** strong | **-14.5** moderate | medium, large |
| Both kinds minus their sum, FedRolex | Fashion-MNIST | Sign flip 20 % | +18.2 | **+27.5** weak | medium, large |
| Both kinds minus their sum, FedRolex | Fashion-MNIST | Sign flip 10 % | **+32.4** strong | **+41.2** strong | medium, large |
| Both kinds minus their sum, FedRolex | Fashion-MNIST | Targeted flip 30 % | **-9.8** strong | -5.2 | medium, large |
| Both kinds minus their sum, FedRolex | Fashion-MNIST | Gaussian 30 % | **-12.4** strong | **-5.3** strong | medium, large |
| Both kinds minus their sum, ClusterFedAvg | CIFAR-10 | Sign flip 20 % | **+9.5** weak | +11.1 | medium |
| Both kinds minus their sum, ClusterFedAvg | CIFAR-10 | Sign flip 10 % | **+12.4** weak | +9.0 | medium |
| Both kinds minus their sum, ClusterFedAvg | CIFAR-10 | Random flip 30 % | **-6.5** strong | **-7.9** weak | medium |
| Both kinds minus their sum, ClusterFedAvg | CIFAR-10 | Random flip 20 % | **-4.1** strong | -2.1 | medium |
| Both kinds minus their sum, ClusterFedAvg | CIFAR-10 | Targeted flip 30 % | -8.0 | **-12.4** strong | medium |
| Both kinds minus their sum, ClusterFedAvg | CIFAR-10 | Gaussian 30 % | **-19.0** strong | **-19.4** strong | medium |

- **ClusterFedAvg on CIFAR-10** (message 3): not clear with Medium alone, at 20 % and at 10 %.
- **HeteroFL on CIFAR-10** holds without Small: +18.9 at 20 % and +22.6 at 10 %. The registered values with all sizes stay weak.
- **FedDF in HSM on CIFAR-10:** none of its three strong results (sign flip 20 %, targeted flip, Gaussian) is clear without the weak sizes. Fashion-MNIST has no weak size in these contrasts.

**5. Unstable models.** The IDS rule (half or more of the source class called Benign without attack) needs a Benign class. The same limit with the image target class finds seven clean models, all in HSM:

| Dataset | Seed | Models | Source called target |
|---|---|---|---|
| CIFAR-10 | 211 | FedRolex Small | 55.9 % |
| CIFAR-10 | 509 | FedDF Medium | 67.7 % |
| Fashion-MNIST | 211, 509 | HeteroFL Small | 62.7 and 59.6 % |
| Fashion-MNIST | 701 | HeteroFL, FedRolex and ClusterFedAvg Large | 69.4, 66.5 and 55.6 % |

They stay in. They matter for the targeted flip in HSM, which gets a second value without these seeds in Block 6.

**6. FedRolex rule, all damage contrasts.** Of 36 clear FedRolex results 32 carry a claim. Four do not:

| Contrast | Attack | Dataset | 65-96 | 33-96 |
|---|---|---|---:|---:|
| HM minus HOM | Random flip 30 % | Fashion-MNIST | **+2.2** | +0.2 |
| HM minus HOM | Targeted flip 30 % | CIFAR-10 | **+2.8** | +0.3 |
| HM minus HOM | Random flip 20 % | CIFAR-10 | **+0.7** | +0.3 |
| Both kinds minus their sum | Random flip 30 % | CIFAR-10 | **-6.7** | -5.4 |

- **What speaks against it:** near the bottom, damage in points is limited by the clean score, and the score under attack contains the clean cost. Neither is enough alone. Five methods are few for a rank correlation. The clean score of a model also depends on the rounds chosen.
- Safe: "With non-IID data and 20 % sign flipping, every mixed-size method fell to 4.8 to 7.1 % macro-F1 on CIFAR-10 and to 5.0 to 12.4 % on Fashion-MNIST. ClusterFedAvg was already 18.2 and 11.9 points below FedAvg without attack." Do not write: "FedRolex is more robust", or give the gap under attack as the effect of the attack.
- Place: figure and two sentences in the main text, tables in the appendix.
- **Against the first reading (sections 1 to 3):** no number disagrees. New is that on CIFAR-10 more than half of the gap in message 3 exists without an attack, and that FedDF +7.2 also needs the weak sizes.
- **IDS: partly different.** Small damage is no robustness on both. But on IDS a weak start went with small damage in only 1 of 14 cases, and FedRolex had two cases with a higher macro-F1 under attack. Here it has none.

# Block 3: the core (C2, C1, C3, C4)

Tool: `tools/ids/image_core.py` with `test_image_core.py`. The definitions were pushed (884e240) before the run. "Both scales" was added after the first run. Figures: `fig_message3.png`, `fig_core_images.png`, `fig_noise_images.png` (`notebooks/image_figure_core.ipynb`).

Positive is more damage. Bold is clear. Rounds 65-96. In the last column of the tables the first score is the arm with mixed sizes (or non-IID data), and bold means below 15 %. Macro-F1 results and source-to-target rates are counted apart.

## C2. Mixed sizes with IID data, HM minus HOM (H1, registered main)

**Answer.** Mixed sizes change the damage of random and sign flips only a little. Gaussian noise is the exception: there ClusterFedAvg and FedRolex lose clearly more.

| 30 % attackers | Contrasts | More damage | Less damage | No clear direction | Range of the means |
|---|---:|---:|---:|---:|---|
| Macro-F1: random and sign flip | 12 | 8 | 2 | 2 | -6.4 to +6.6 |
| Macro-F1: Gaussian | 6 | 6 | 0 | 0 | +2.9 to +25.9 |
| Source-to-target rate: targeted flip | 6 | 2 | 0 | 4 | +0.6 to +6.7 |

One of the eight (FedRolex, random flip, Fashion-MNIST) and one of the two rates (FedRolex, CIFAR-10) carry no claim (FedRolex rule).

**Macro-F1**

| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Macro-F1 under attack |
|---|---|---|---|---|---:|---:|
| Random flip 30 % | CIFAR-10 | HeteroFL | -0.8 [-2.6, 1.0] | +1.5 -1.8 -2.0 -0.3 -1.4 | -0.5 | 65.5 and 68.3 |
| Random flip 30 % | CIFAR-10 | FedRolex | **-1.2** [-2.1, -0.2] moderate; 33-96: **-2.1** | -0.5 -1.3 -1.0 -0.7 -2.3 | **+4.5** | 47.3 and 68.3 |
| Random flip 30 % | CIFAR-10 | ClusterFedAvg | **+1.2** [0.5, 1.9] strong | +1.4 +2.0 +0.6 +1.4 +0.7 | **+1.8** | 65.4 and 68.3 |
| Random flip 30 % | Fashion-MNIST | HeteroFL | **-6.4** [-7.3, -5.4] strong | -5.5 -5.7 -7.2 -6.4 -7.1 | **-6.8** | 85.2 and 80.2 |
| Random flip 30 % | Fashion-MNIST | FedRolex | **+2.2** [1.7, 2.7] strong, no claim; 33-96: +0.2 | +2.0 +2.9 +2.0 +1.9 +2.2 | **+5.9** | 65.0 and 80.2 |
| Random flip 30 % | Fashion-MNIST | ClusterFedAvg | +0.8 [-0.5, 2.0] | +2.1 -0.1 +1.5 +0.2 +0.1 | +0.9 | 79.0 and 80.2 |
| Sign flip 30 % | CIFAR-10 | HeteroFL | **+3.3** [1.5, 5.1] strong | +5.3 +2.5 +1.4 +4.0 +3.4 | **+5.0** | 60.9 and 67.8 |
| Sign flip 30 % | CIFAR-10 | FedRolex | **+3.6** [2.3, 5.0] strong; 33-96: **+2.7** | +5.2 +2.2 +3.3 +3.4 +3.9 | **+14.0** | 42.1 and 67.8 |
| Sign flip 30 % | CIFAR-10 | ClusterFedAvg | **+4.2** [3.2, 5.1] strong | +5.4 +4.2 +3.4 +4.2 +3.5 | **+5.6** | 61.9 and 67.8 |
| Sign flip 30 % | Fashion-MNIST | HeteroFL | **+1.7** [1.4, 2.0] strong | +1.9 +1.5 +1.5 +1.7 +2.1 | **+1.9** | 86.6 and 89.7 |
| Sign flip 30 % | Fashion-MNIST | FedRolex | **+6.6** [5.5, 7.6] strong; 33-96: **+7.7** | +7.3 +6.3 +7.3 +5.2 +6.7 | **+9.9** | 70.1 and 89.7 |
| Sign flip 30 % | Fashion-MNIST | ClusterFedAvg | **+1.5** [1.3, 1.7] strong | +1.4 +1.4 +1.5 +1.4 +1.8 | **+1.7** | 87.7 and 89.7 |
| Gaussian 30 % | CIFAR-10 | HeteroFL | **+6.0** [4.0, 8.0] strong | +5.7 +4.5 +8.4 +4.7 +6.6 | **+9.1** | 40.4 and 49.9 |
| Gaussian 30 % | CIFAR-10 | FedRolex | **+5.8** [4.5, 7.0] strong; 33-96: **+4.8** | +7.3 +6.1 +4.7 +5.2 +5.5 | **+26.8** | 22.1 and 49.9 |
| Gaussian 30 % | CIFAR-10 | ClusterFedAvg | **+15.0** [14.2, 15.9] strong | +15.0 +15.6 +13.9 +15.2 +15.6 | **+20.3** | 33.2 and 49.9 |
| Gaussian 30 % | Fashion-MNIST | HeteroFL | **+2.9** [2.0, 3.7] strong | +3.5 +1.9 +2.2 +3.4 +3.2 | **+3.3** | 80.2 and 84.4 |
| Gaussian 30 % | Fashion-MNIST | FedRolex | **+25.9** [24.4, 27.3] strong; 33-96: **+23.6** | +24.7 +26.3 +27.3 +26.4 +24.6 | **+37.5** | 45.5 and 84.4 |
| Gaussian 30 % | Fashion-MNIST | ClusterFedAvg | **+8.2** [7.5, 8.8] strong | +8.0 +8.6 +8.4 +8.5 +7.3 | **+9.0** | 75.8 and 84.4 |

**Source-to-target rate**

| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | Macro-F1 damage | Macro-F1 under attack |
|---|---|---|---|---|---:|---:|
| Targeted flip 30 % | CIFAR-10 | HeteroFL | +1.3 [-1.5, 4.2] | +2.3 +4.7 -0.9 +1.3 -0.7 | +0.4 | 72.1 and 76.1 |
| Targeted flip 30 % | CIFAR-10 | FedRolex | **+2.8** [1.8, 3.8] strong, no claim; 33-96: +0.3 | +3.6 +3.4 +2.0 +3.1 +1.8 | +0.5 | 53.5 and 76.1 |
| Targeted flip 30 % | CIFAR-10 | ClusterFedAvg | +0.6 [-1.8, 3.0] | -1.3 +2.8 -0.2 -0.7 +2.5 | +0.3 | 74.2 and 76.1 |
| Targeted flip 30 % | Fashion-MNIST | HeteroFL | +0.9 [-1.6, 3.5] | +1.2 +3.5 +1.0 +1.3 -2.2 | +0.2 | 88.3 and 89.9 |
| Targeted flip 30 % | Fashion-MNIST | FedRolex | **+6.7** [5.3, 8.2] strong; 33-96: **+4.4** | +7.2 +7.0 +7.7 +7.0 +4.7 | **+1.2** | 75.6 and 89.9 |
| Targeted flip 30 % | Fashion-MNIST | ClusterFedAvg | +0.6 [-2.1, 3.4] | -0.5 +3.9 +0.3 +1.5 -2.1 | +0.0 | 89.3 and 89.9 |

**10 and 20 % attackers (registered secondary):** 24 macro-F1 contrasts, 17 more, 1 less, means -1.3 to +3.3. One of the 17 (FedRolex, random flip 20 %, CIFAR-10) carries no claim. The table is at the end of this block.

- **Less damage with HeteroFL:** random flip on Fashion-MNIST, -6.4 at 30 % and -1.3 at 20 %. It holds in percent of the clean score too, and HeteroFL also ends higher (85.2 against 80.2). CIFAR-10 shows no clear direction (-0.8).
- **FedRolex, random flip, CIFAR-10:** -1.2 in points, but **+4.5** in percent of the clean score, and it ends at 47.3 against 68.3. That is no protection.
- **Sizes.** FedRolex with Gaussian noise on Fashion-MNIST: in all five runs the sizes differ by 20 points or more. Worst size 46.3 points of damage, best size 9.9. ClusterFedAvg with Gaussian noise on CIFAR-10: in one run of five, worst 51.5, best 34.0. In no other HM cell.
- **What speaks against it:** all contrasts of one attack share the same HOM runs. The attackers are spread equally over the sizes, so this does not test attackers in one size only.
- Safe: "With IID data, mixed model sizes changed the damage of random and sign flips by -6.4 to +6.6 points of macro-F1. Gaussian noise was the exception: ClusterFedAvg lost 15.0 points more than FedAvg of the same sizes on CIFAR-10 and 8.2 on Fashion-MNIST." Do not write: "Mixed sizes have no effect with IID data" or "HeteroFL protects against label flips".
- Place: main text with `fig_core_images.png`, all numbers in the appendix.
- **IDS: same direction for the flips** (random and sign flip -2.2 to +5.5, 4 of 12 clear), **different for Gaussian noise** (-1.1 to +1.3).

## Why does Gaussian noise hit ClusterFedAvg harder? (exploratory)

**Answer.** Averaging over ten clients instead of 30 leaves three times the noise variance in the model (the size of the noise grows by about 1.7). This holds in the data, and the damage of ClusterFedAvg follows it at every size. It does not explain all of HeteroFL.

**The arithmetic.** With m attackers among n clients the average holds noise with variance m σ² / n² per parameter. FedAvg: 9 of 30, so 0.01 σ². ClusterFedAvg: 3 of 10, so 0.03 σ². In HeteroFL each parameter is averaged over the 30, 20 or 10 clients that hold it. A sign or label flip pushes in the same direction for every attacker, so its weight is 30 % in all of them, and the arithmetic predicts no extra damage.

**Test 1, does the noise arrive as calculated?** Yes. Measured divided by calculated is 1.00 to 1.01 in all 20 model types, and 0.93 to 1.06 in the 100 single models.

**Test 2, does the damage follow?** The order was written down before the damage per size was seen.

| Extra damage against FedAvg of the same size | Noise variance, relative | Predicted | CIFAR-10 | Fashion-MNIST |
|---|---:|---|---|---|
| ClusterFedAvg Small | 3.0 | more | **+14.7** [13.0, 16.4] | **+13.2** [12.0, 14.5] |
| ClusterFedAvg Medium | 3.0 | more | **+17.9** [15.4, 20.5] | **+7.8** [6.8, 8.9] |
| ClusterFedAvg Large | 3.0 | more | **+12.5** [10.6, 14.4] | **+3.4** [3.1, 3.7] |
| HeteroFL Small | 0.5 | less | -2.7 [-5.8, 0.5] | +0.7 [-1.9, 3.3] |
| HeteroFL Medium | 1.1 | none | **+5.4** [3.5, 7.4] | **+3.2** [2.0, 4.4] |
| HeteroFL Large | 3.0 and 3.1 | more | **+15.2** [13.2, 17.2] | **+4.6** [4.4, 4.9] |

All bold results are strong. ClusterFedAvg also loses more than HeteroFL at Small and Medium, as predicted. 12 of 14 predicted orders hold in all five seeds.

**Test 3, does the noise pile up in the same way?** Yes. In rounds 65-96 the extra squared length of the ClusterFedAvg model is still 2.99 to 3.04 times that of FedAvg.

- **What does not fit:** HeteroFL Small has half the noise variance and should lose less. On CIFAR-10 it does in four of five seeds, on Fashion-MNIST in only two. HeteroFL Medium has nearly the same noise variance and still loses more. So something other than the amount of noise also matters in HeteroFL. What it is, is open.
- **What speaks against it:** ten clients also hold only a third of the data. But that is the same for the sign and random flips, and there ClusterFedAvg loses only 0.8 to 4.2 points more.
- **What would test it:** FedAvg with 30 clients and √3 times the noise (three times the variance) should lose as much as ClusterFedAvg. No run is proposed.
- FedRolex: only its Large model has a calculable noise (3.0 and 3.1). Its large damage on Fashion-MNIST in Small and Medium is not explained here.
- Safe: "Averaging over ten clients instead of 30 leaves three times the noise variance in the model, and ClusterFedAvg lost more than FedAvg at every size." Do not write: "The noise explains the damage of all mixed-size methods."
- Place: one sentence in the main text, `fig_noise_images.png` in the appendix.
- **IDS: different.** The same split adds only +1.3 (not clear) and +0.2 there, because this noise hardly harms the IDS models.

## C1. Non-IID data, HS minus HOM (registered secondary)

**Answer.** Non-IID data make sign flipping far more damaging on both datasets. For the other attacks this holds only in part.

| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Macro-F1 under attack |
|---|---|---|---|---|---:|---:|
| Random flip 30 % | CIFAR-10 | FedAvg | **+7.9** [3.4, 12.3] strong | +2.2 +6.8 +11.7 +8.9 +9.7 | **+21.5** | 35.0 and 68.3 |
| Random flip 30 % | Fashion-MNIST | FedAvg | +3.7 [-2.5, 9.9] | -3.3 +1.9 +10.2 +3.6 +6.0 | +6.8 | 64.0 and 80.2 |
| Sign flip 30 % | CIFAR-10 | FedAvg | **+29.5** [18.0, 41.1] strong | +41.5 +18.4 +29.1 +23.1 +35.6 | **+62.0** | **12.8** and 67.8 |
| Sign flip 30 % | Fashion-MNIST | FedAvg | **+65.8** [58.6, 73.0] strong | +74.8 +62.8 +65.8 +59.1 +66.6 | **+83.2** | **11.4** and 89.7 |
| Gaussian 30 % | CIFAR-10 | FedAvg | -2.3 [-6.6, 2.1] | +1.2 +0.9 -1.8 -6.5 -5.2 | **+13.1** | 26.8 and 49.9 |
| Gaussian 30 % | Fashion-MNIST | FedAvg | **+3.6** [1.9, 5.4] strong | +5.2 +3.7 +4.3 +1.5 +3.6 | **+6.1** | 68.3 and 84.4 |
| Sign flip 20 % | CIFAR-10 | FedAvg | **+12.8** [6.5, 19.2] strong | +5.9 +13.3 +19.7 +10.5 +14.8 | **+27.8** | 34.8 and 73.1 |
| Sign flip 20 % | Fashion-MNIST | FedAvg | **+24.2** [10.0, 38.4] strong | +5.0 +24.8 +30.1 +25.8 +35.2 | **+30.9** | 54.3 and 90.9 |
| Sign flip 10 % | CIFAR-10 | FedAvg | +3.9 [-3.7, 11.6] | +4.7 -0.2 +14.4 +1.4 -0.6 | +8.9 | 47.2 and 76.6 |
| Sign flip 10 % | Fashion-MNIST | FedAvg | +7.6 [-1.9, 17.0] | +0.2 +7.4 +19.1 +1.3 +9.8 | +9.6 | 71.7 and 91.8 |
| Random flip 20 % | CIFAR-10 | FedAvg | **+7.2** [4.6, 9.9] strong | +5.9 +5.2 +10.5 +6.3 +8.3 | **+16.9** | 41.1 and 73.7 |
| Random flip 20 % | Fashion-MNIST | FedAvg | +2.9 [-0.7, 6.5] | +1.4 +0.5 +7.5 +4.0 +1.1 | +4.4 | 72.0 and 87.5 |
| Random flip 10 % | CIFAR-10 | FedAvg | **+5.6** [2.3, 8.9] strong | +5.1 +4.6 +10.3 +4.1 +4.1 | **+11.6** | 46.1 and 77.2 |
| Random flip 10 % | Fashion-MNIST | FedAvg | +2.5 [-0.8, 5.8] | +1.9 +0.4 +7.0 +2.3 +0.6 | +3.2 | 76.4 and 91.4 |

| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | Macro-F1 damage | Macro-F1 under attack |
|---|---|---|---|---|---:|---:|
| Targeted flip 30 % | CIFAR-10 | FedAvg | -7.9 [-22.8, 7.1] | -16.4 -14.2 +11.4 -3.4 -16.7 | -0.1 | 50.8 and 76.1 |
| Targeted flip 30 % | Fashion-MNIST | FedAvg | +7.0 [-11.1, 25.2] | +0.3 +9.5 +13.4 +25.5 -13.5 | +1.9 | 75.5 and 89.9 |

- 8 of 14 macro-F1 contrasts are clear, all more damage, all also in percent of the clean score. Neither of the two rates is clear.
- **The score was already lower without attack:** 25.4 points on CIFAR-10 and 12.5 on Fashion-MNIST (Block 2).
- **Below 15 %:** sign flip 30 % leaves **12.8** and **11.4**.
- Random flip: clear at every share on CIFAR-10, at none on Fashion-MNIST.
- **What speaks against it:** at 10 % sign flip is not clear on either dataset. One level of non-IID data was tested.
- Safe: "With 30 % sign-flipping clients, non-IID data raised the damage to FedAvg by 29.5 points on CIFAR-10 and by 65.8 on Fashion-MNIST. Macro-F1 fell to 12.8 and 11.4 %." Do not write: "Non-IID data make every attack worse."
- Place: main text (message 1).
- **IDS: same direction** (sign flip 30 %: +27.0 moderate, +39.3 strong).

## C3. Mixed sizes with non-IID data, HSM minus HS (registered secondary)

**Answer.** With sign flips at 10 and 20 % mixed sizes add damage, strongly on Fashion-MNIST and weakly on CIFAR-10. At the registered 30 % there is no clear direction on the images, because both arms are near the bottom there. On IDS they are not (29.2 and 59.5 on 5G-NIDD).

**Message 3 on all four datasets.** ClusterFedAvg (HSM) against FedAvg (HS), sign flip. 30 % is registered, stressing 20 % is exploratory.

| Sign flip | Dataset | Gap without attack | Extra damage in points (main) | Seeds | Extra damage in % of the clean score | Gap under attack | Under attack: HSM and HS |
|---|---|---:|---|---|---|---:|---:|
| 30 % | 5G-NIDD | **-16.5** | +13.8 [-10.7, 38.3] | +2.6 +35.9 +15.7 +28.1 -13.4 | +25.0 [0.5, 49.4] | **-30.3** | 29.2 and 59.5 |
| 30 % | ToN-IoT | **-6.6** | smallest **+13.5** [3.8, 23.2] weak; largest +22.6 [-0.5, 45.7] | - - +15.8 +11.7 +1.3 | smallest **+22.3** [9.9, 34.6] strong; largest **+33.7** [5.3, 62.2] weak | - | 18.2 and 40.1 |
| 30 % | CIFAR-10 | **-18.2** | -7.7 [-20.9, 5.6] | -18.1 +5.0 -8.9 +1.5 -17.8 | +17.1 [-4.6, 38.9] | -10.5 | **2.3** and **12.8** |
| 30 % | Fashion-MNIST | **-11.9** | smallest -3.8 [-14.4, 6.8]; largest -3.7 [-14.4, 7.0] | -6.7 - -12.7 +7.8 -9.6 | smallest +9.2 [-0.5, 18.9]; largest +9.4 [-0.5, 19.3] | - | **3.3** and **11.4** |
| 20 % | 5G-NIDD | **-16.5** | **+25.0** [17.5, 32.5] strong | +29.9 +25.6 +16.3 +31.1 +22.1 | **+33.5** [23.8, 43.2] strong | **-41.5** | 42.3 and 83.9 |
| 20 % | ToN-IoT | **-6.6** | **+20.6** [5.8, 35.4] moderate | +26.8 +22.9 +7.9 +9.4 +36.0 | **+29.7** [11.0, 48.5] strong | **-27.2** | 33.0 and 60.2 |
| 20 % | CIFAR-10 | **-18.2** | **+10.8** [2.5, 19.0] weak | +18.3 +7.9 +2.7 +16.9 +8.0 | **+49.1** [36.6, 61.7] strong | **-28.9** | **5.9** and 34.8 |
| 20 % | Fashion-MNIST | **-11.9** | **+33.0** [13.5, 52.4] strong | +59.0 +32.2 +22.6 +32.0 +19.0 | **+54.4** [34.4, 74.4] strong | **-44.9** | **9.4** and 54.3 |
| 10 % | 5G-NIDD | **-16.5** | +12.9 [-0.9, 26.7] | +2.8 +7.1 +13.9 +31.5 +9.2 | +16.5 [-1.7, 34.6] | **-29.4** | 57.8 and 87.2 |
| 10 % | ToN-IoT | **-6.6** | +7.8 [-0.6, 16.2] | +0.3 +1.3 +15.2 +13.1 +9.2 | +11.1 [-0.4, 22.7] | **-14.4** | 60.8 and 75.2 |
| 10 % | CIFAR-10 | **-18.2** | **+13.0** [1.7, 24.2] weak | +8.0 +14.2 +3.2 +27.3 +12.2 | **+44.3** [19.0, 69.5] strong | **-31.1** | 16.1 and 47.2 |
| 10 % | Fashion-MNIST | **-11.9** | **+37.1** [25.7, 48.5] strong | +46.4 +36.0 +27.4 +46.7 +29.1 | **+57.5** [49.3, 65.7] strong | **-49.0** | 22.7 and 71.7 |

- At 20 % the extra damage is clear on all four datasets: strong, moderate, weak and strong in points, strong on all four in percent. The points stay the main measure.
- **The gap was partly there without attack.** At 20 %: 40 % of it on 5G-NIDD, 24 % on ToN-IoT, 63 % on CIFAR-10, 27 % on Fashion-MNIST.
- 5G-NIDD without UDPFlood and Benign: +23.6 strong at 20 %, +11.2 not clear at 30 % (`5G_PAIR_CHECK.md`).
- The IDS values in percent are new. They were computed with the frozen code on the owner's request. No frozen number changed.

**All methods, macro-F1**

| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Macro-F1 under attack |
|---|---|---|---|---|---:|---:|
| Random flip 30 % | CIFAR-10 | HeteroFL | **-3.5** [-6.2, -0.7] weak | -2.2 -0.7 -6.6 -3.8 -4.0 | **+4.5** | 23.4 and 35.0 |
| Random flip 30 % | CIFAR-10 | FedRolex | **-7.9** [-12.4, -3.4] strong; 33-96: **-7.5** | -2.2 -8.2 -8.4 -8.2 -12.4 | -0.4 | 18.0 and 35.0 |
| Random flip 30 % | CIFAR-10 | ClusterFedAvg | **-5.3** [-8.5, -2.1] strong | -3.1 -5.4 -7.8 -2.3 -7.8 | +3.0 | 22.1 and 35.0 |
| Random flip 30 % | Fashion-MNIST | HeteroFL | +5.2 [0.6, 9.8] | +7.1 +5.6 +7.8 +6.8 -1.3 | **+10.3** | 48.7 and 64.0 |
| Random flip 30 % | Fashion-MNIST | FedRolex | +1.9 [-3.6, 7.4]; 33-96: +1.6 | +6.6 +1.9 +1.0 +4.9 -4.9 | **+13.9** | 35.6 and 64.0 |
| Random flip 30 % | Fashion-MNIST | ClusterFedAvg | +5.1 [-0.3, 10.5] | +5.0 +8.0 +0.4 +10.6 +1.4 | **+11.4** | 47.0 and 64.0 |
| Sign flip 30 % | CIFAR-10 | HeteroFL | -4.9 [-17.3, 7.6] | -14.5 +9.6 -7.0 +0.5 -13.0 | +16.7 | **2.6** and **12.8** |
| Sign flip 30 % | CIFAR-10 | FedRolex | **-15.3** [-28.2, -2.4] weak; 33-96: **-14.7** | -26.2 -4.6 -11.5 -7.8 -26.5 | +10.5 | **3.3** and **12.8** |
| Sign flip 30 % | CIFAR-10 | ClusterFedAvg | -7.7 [-20.9, 5.6] | -18.1 +5.0 -8.9 +1.5 -17.8 | +17.1 | **2.3** and **12.8** |
| Sign flip 30 % | Fashion-MNIST | HeteroFL | finished seeds: +1.3, -5.1, +9.6, -8.7; smallest -2.0; largest -1.9 | - +1.3 -5.1 +9.6 -8.7 | - | **3.5** and **11.4** |
| Sign flip 30 % | Fashion-MNIST | FedRolex | **-19.8** [-28.3, -11.3] strong; 33-96: **-16.9** | -24.8 -17.0 -21.7 -9.2 -26.1 | +5.0 | **4.7** and **11.4** |
| Sign flip 30 % | Fashion-MNIST | ClusterFedAvg | finished seeds: -6.7, -12.7, +7.8, -9.6; smallest -3.8; largest -3.7 | -6.7 - -12.7 +7.8 -9.6 | - | **3.3** and **11.4** |
| Gaussian 30 % | CIFAR-10 | HeteroFL | **-4.7** [-6.9, -2.6] strong | -7.3 -4.0 -5.8 -3.4 -3.2 | **+5.9** | 16.5 and 26.8 |
| Gaussian 30 % | CIFAR-10 | FedRolex | **-9.1** [-12.8, -5.3] strong; 33-96: **-9.2** | -12.6 -8.9 -6.6 -5.6 -11.6 | **+10.0** | **11.0** and 26.8 |
| Gaussian 30 % | CIFAR-10 | ClusterFedAvg | -4.0 [-7.6, -0.4] | -7.2 -5.3 -4.6 +0.5 -3.5 | **+13.2** | **12.6** and 26.8 |
| Gaussian 30 % | Fashion-MNIST | HeteroFL | +6.7 [1.6, 11.9] | +8.4 +7.7 +10.9 +6.7 -0.1 | **+11.7** | 51.4 and 68.3 |
| Gaussian 30 % | Fashion-MNIST | FedRolex | **+13.4** [10.2, 16.7] strong; 33-96: **+11.7** | +11.6 +13.4 +13.2 +17.8 +11.2 | **+38.0** | 28.3 and 68.3 |
| Gaussian 30 % | Fashion-MNIST | ClusterFedAvg | **+12.8** [8.2, 17.3] strong | +13.8 +15.3 +6.9 +15.9 +11.8 | **+21.3** | 43.6 and 68.3 |
| Sign flip 20 % | CIFAR-10 | HeteroFL | **+15.0** [3.9, 26.1] weak | +25.4 +18.7 +1.3 +16.9 +12.6 | **+51.2** | **4.8** and 34.8 |
| Sign flip 20 % | CIFAR-10 | FedRolex | +2.9 [-7.4, 13.1]; 33-96: +0.7 | +13.8 +0.3 -6.5 +8.9 -2.0 | **+39.1** | **7.1** and 34.8 |
| Sign flip 20 % | CIFAR-10 | ClusterFedAvg | **+10.8** [2.5, 19.0] weak | +18.3 +7.9 +2.7 +16.9 +8.0 | **+49.1** | **5.9** and 34.8 |
| Sign flip 20 % | Fashion-MNIST | HeteroFL | **+39.1** [19.3, 58.9] strong | +63.6 +39.6 +27.5 +42.2 +22.6 | **+60.3** | **5.0** and 54.3 |
| Sign flip 20 % | Fashion-MNIST | FedRolex | **+21.5** [2.7, 40.3] weak; 33-96: **+21.1** | +45.7 +19.6 +12.5 +23.9 +5.8 | **+55.5** | **6.2** and 54.3 |
| Sign flip 20 % | Fashion-MNIST | ClusterFedAvg | **+33.0** [13.5, 52.4] strong | +59.0 +32.2 +22.6 +32.0 +19.0 | **+54.4** | **9.4** and 54.3 |
| Sign flip 10 % | CIFAR-10 | HeteroFL | **+17.7** [3.8, 31.7] weak | +18.2 +12.5 +1.6 +27.4 +28.8 | **+50.1** | **14.5** and 47.2 |
| Sign flip 10 % | CIFAR-10 | FedRolex | +7.5 [-3.6, 18.7]; 33-96: +4.5 | +3.1 +5.4 -4.0 +18.0 +15.1 | **+36.3** | **14.9** and 47.2 |
| Sign flip 10 % | CIFAR-10 | ClusterFedAvg | **+13.0** [1.7, 24.2] weak | +8.0 +14.2 +3.2 +27.3 +12.2 | **+44.3** | 16.1 and 47.2 |
| Sign flip 10 % | Fashion-MNIST | HeteroFL | **+48.8** [29.0, 68.5] strong | +63.8 +31.5 +35.0 +66.1 +47.5 | **+71.0** | **12.8** and 71.7 |
| Sign flip 10 % | Fashion-MNIST | FedRolex | **+33.7** [19.1, 48.3] strong; 33-96: **+29.5** | +48.1 +31.5 +17.1 +41.2 +30.6 | **+67.5** | **11.5** and 71.7 |
| Sign flip 10 % | Fashion-MNIST | ClusterFedAvg | **+37.1** [25.7, 48.5] strong | +46.4 +36.0 +27.4 +46.7 +29.1 | **+57.5** | 22.7 and 71.7 |
| Random flip 20 % | CIFAR-10 | HeteroFL | -2.2 [-4.6, 0.1] | -0.7 -0.5 -5.2 -2.1 -2.7 | +2.9 | 28.3 and 41.1 |
| Random flip 20 % | CIFAR-10 | FedRolex | **-5.6** [-9.4, -1.9] moderate; 33-96: **-5.5** | -2.5 -6.2 -5.4 -3.7 -10.3 | -0.7 | 21.8 and 41.1 |
| Random flip 20 % | CIFAR-10 | ClusterFedAvg | -3.2 [-5.9, -0.6] | -3.2 -2.8 -5.6 +0.0 -4.7 | +1.8 | 26.2 and 41.1 |
| Random flip 20 % | Fashion-MNIST | HeteroFL | **+4.9** [2.3, 7.5] strong | +2.4 +4.8 +8.1 +4.1 +5.2 | **+8.8** | 57.0 and 72.0 |
| Random flip 20 % | Fashion-MNIST | FedRolex | +1.1 [-1.6, 3.9]; 33-96: **+1.6** | +2.3 -1.0 +2.9 +3.0 -1.6 | **+7.7** | 44.4 and 72.0 |
| Random flip 20 % | Fashion-MNIST | ClusterFedAvg | **+4.2** [0.8, 7.6] weak | +1.0 +6.8 +2.5 +7.2 +3.6 | **+8.2** | 55.9 and 72.0 |
| Random flip 10 % | CIFAR-10 | HeteroFL | **-1.7** [-3.2, -0.2] weak | -0.8 -0.4 -2.7 -1.5 -3.2 | +0.9 | 32.8 and 46.1 |
| Random flip 10 % | CIFAR-10 | FedRolex | **-3.5** [-4.7, -2.4] strong; 33-96: **-2.6** | -2.1 -4.4 -3.8 -3.2 -4.2 | -1.4 | 24.8 and 46.1 |
| Random flip 10 % | CIFAR-10 | ClusterFedAvg | -2.9 [-5.4, -0.3] | -2.7 -4.5 -3.6 +0.6 -4.1 | -1.1 | 30.8 and 46.1 |
| Random flip 10 % | Fashion-MNIST | HeteroFL | +2.5 [-1.0, 6.0] | +1.5 +1.0 +6.9 +3.3 -0.3 | +4.3 | 63.8 and 76.4 |
| Random flip 10 % | Fashion-MNIST | FedRolex | +1.0 [-0.4, 2.4]; 33-96: **+1.1** | +1.4 +1.3 +1.6 +1.6 -1.0 | +4.2 | 48.9 and 76.4 |
| Random flip 10 % | Fashion-MNIST | ClusterFedAvg | **+2.2** [1.0, 3.4] strong | +1.8 +1.8 +1.6 +4.0 +1.9 | **+4.1** | 62.3 and 76.4 |

**All methods, source-to-target rate**

| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | Macro-F1 damage | Macro-F1 under attack |
|---|---|---|---|---|---:|---:|
| Targeted flip 30 % | CIFAR-10 | HeteroFL | -1.1 [-14.4, 12.1] | +4.4 +10.5 -14.2 -10.7 +4.3 | -1.3 | 37.0 and 50.8 |
| Targeted flip 30 % | CIFAR-10 | FedRolex | **-5.1** [-9.0, -1.3] weak; 33-96: **-3.2** | -8.0 -5.1 -5.0 -0.1 -7.4 | **-1.3** | 27.2 and 50.8 |
| Targeted flip 30 % | CIFAR-10 | ClusterFedAvg | -7.4 [-15.3, 0.6] | +0.7 -6.1 -17.0 -6.4 -8.0 | **-1.8** | 34.4 and 50.8 |
| Targeted flip 30 % | Fashion-MNIST | HeteroFL | -4.7 [-10.1, 0.6] | -2.5 -9.0 +1.3 -8.4 -5.2 | -1.1 | 66.5 and 75.5 |
| Targeted flip 30 % | Fashion-MNIST | FedRolex | -3.1 [-9.7, 3.4]; 33-96: -4.2 | -2.2 -1.5 +2.7 -11.7 -3.1 | **-2.7** | 51.6 and 75.5 |
| Targeted flip 30 % | Fashion-MNIST | ClusterFedAvg | **-8.1** [-14.0, -2.2] weak | -1.6 -7.9 -8.4 -14.9 -7.8 | -2.3 | 65.9 and 75.5 |

- **Counts.** 30 %: 16 complete macro-F1 contrasts, 2 more, 7 less; 6 rates, 2 less. 10 and 20 %: 24 macro-F1 contrasts, 13 more, 3 less.
- **Both scales (added after the first run).** All 15 "more" stay more in percent of the clean score. **None of the 10 "less" does:** 3 turn into more, 7 have no clear direction. They come from models that start lower. So "mixed sizes lose less with non-IID data" is not supported.
- **What speaks against it:** HSM changes the sizes and the number of clients per separate model together. On CIFAR-10 the ClusterFedAvg result is weak and rests on models that are weak without attack (Block 2). HeteroFL shows the same direction at 20 % (+15.0 weak, +39.1 strong).
- Safe: "With 20 % sign-flipping clients and non-IID data, ClusterFedAvg lost more macro-F1 than FedAvg of the same sizes on all four datasets: 25.0 points on 5G-NIDD, 20.6 on ToN-IoT, 10.8 on CIFAR-10 and 33.0 on Fashion-MNIST. Its clean score was already 16.5, 6.6, 18.2 and 11.9 points lower." Do not write this for 30 %, and do not write: "Mixed sizes reduce the damage of label flips."
- Place: main text (message 3) with `fig_message3.png`, tables in the appendix.
- **IDS: same direction at 20 %.** At 10 % different: clear on both image datasets, on neither IDS dataset.

## C4. Do the two kinds add up? (HSM - HS) - (HM - HOM) (registered secondary)

**Answer.** For sign flips at 10 and 20 % the two kinds cost more together than their sum, strongly on Fashion-MNIST and weakly on CIFAR-10. The clean score shows the same before any attack. At 30 % the question cannot be answered, because in most seeds the models have no room left.

Zero means that the two kinds simply add up. Clean score and score under attack: negative is a lower score than the sum predicts. "No room": seeds in which the sum of the two damages is larger than the clean score of the HSM model.

| Attack | Dataset | Method | Clean score | Damage | Damage in % of clean | Macro-F1 under attack | No room |
|---|---|---|---:|---|---:|---:|---:|
| Random flip 30 % | CIFAR-10 | HeteroFL | **-11.5** | -2.6 [-5.4, 0.1] | +5.0 | **-8.8** |  |
| Random flip 30 % | CIFAR-10 | FedRolex | -2.7 | **-6.7** [-10.5, -3.0] strong, no claim; 33-96: -5.4 | -4.8 | +4.0 |  |
| Random flip 30 % | CIFAR-10 | ClusterFedAvg | **-16.5** | **-6.5** [-9.3, -3.7] strong | +1.2 | **-10.0** |  |
| Random flip 30 % | Fashion-MNIST | HeteroFL | **-8.7** | **+11.6** [7.3, 15.9] strong | **+17.2** | **-20.3** |  |
| Random flip 30 % | Fashion-MNIST | FedRolex | **-13.5** | -0.3 [-5.9, 5.4]; 33-96: +1.4 | +8.0 | **-13.2** |  |
| Random flip 30 % | Fashion-MNIST | ClusterFedAvg | **-11.4** | +4.3 [-1.7, 10.3] | **+10.5** | **-15.7** |  |
| Sign flip 30 % | CIFAR-10 | HeteroFL | **-11.5** | -8.2 [-21.4, 5.1] | +11.7 | -3.3 | 4 of 5 |
| Sign flip 30 % | CIFAR-10 | FedRolex | -2.7 | **-18.9** [-33.0, -4.9] weak; 33-96: **-17.4** | -3.5 | **+16.2** | 5 of 5 |
| Sign flip 30 % | CIFAR-10 | ClusterFedAvg | **-16.5** | -11.8 [-25.2, 1.6] | +11.6 | -4.7 | 4 of 5 |
| Sign flip 30 % | Fashion-MNIST | HeteroFL | **-8.7** | finished seeds: -0.2, -6.6, +7.9, -10.8 | - | - | 3 of 5 |
| Sign flip 30 % | Fashion-MNIST | FedRolex | **-13.5** | **-26.3** [-35.8, -16.9] strong; 33-96: **-24.6** | -4.9 | **+12.9** | 5 of 5 |
| Sign flip 30 % | Fashion-MNIST | ClusterFedAvg | **-11.4** | finished seeds: -8.0, -14.2, +6.3, -11.4 | - | - | 3 of 5 |
| Gaussian 30 % | CIFAR-10 | HeteroFL | **-11.5** | **-10.7** [-14.1, -7.3] strong | -3.2 | -0.8 |  |
| Gaussian 30 % | CIFAR-10 | FedRolex | -2.7 | **-14.8** [-19.6, -10.0] strong; 33-96: **-14.0** | **-16.8** | **+12.1** | 3 of 5 |
| Gaussian 30 % | CIFAR-10 | ClusterFedAvg | **-16.5** | **-19.0** [-22.6, -15.5] strong | **-7.2** | **+2.6** | 5 of 5 |
| Gaussian 30 % | Fashion-MNIST | HeteroFL | **-8.7** | +3.9 [-1.7, 9.4] | +8.4 | **-12.6** |  |
| Gaussian 30 % | Fashion-MNIST | FedRolex | **-13.5** | **-12.4** [-15.2, -9.7] strong; 33-96: **-12.0** | +0.5 | -1.0 |  |
| Gaussian 30 % | Fashion-MNIST | ClusterFedAvg | **-11.4** | +4.6 [0.1, 9.0] | **+12.3** | **-16.0** |  |
| Sign flip 20 % | CIFAR-10 | HeteroFL | **-11.5** | **+13.6** [2.9, 24.4] weak | **+49.2** | **-25.1** |  |
| Sign flip 20 % | CIFAR-10 | FedRolex | -2.7 | +0.7 [-10.1, 11.5]; 33-96: -1.0 | **+31.0** | -3.4 | 1 of 5 |
| Sign flip 20 % | CIFAR-10 | ClusterFedAvg | **-16.5** | **+9.5** [1.4, 17.6] weak | **+47.4** | **-25.9** |  |
| Sign flip 20 % | Fashion-MNIST | HeteroFL | **-8.7** | **+38.3** [18.5, 58.1] strong | **+59.4** | **-47.0** |  |
| Sign flip 20 % | Fashion-MNIST | FedRolex | **-13.5** | +18.2 [-1.6, 38.1]; 33-96: +17.4 | **+50.5** | **-31.7** |  |
| Sign flip 20 % | Fashion-MNIST | ClusterFedAvg | **-11.4** | **+32.5** [13.1, 51.8] strong | **+53.9** | **-43.9** |  |
| Sign flip 10 % | CIFAR-10 | HeteroFL | **-11.5** | **+17.0** [3.7, 30.3] weak | **+49.0** | **-28.5** |  |
| Sign flip 10 % | CIFAR-10 | FedRolex | -2.7 | +6.7 [-4.8, 18.1]; 33-96: +3.7 | +33.1 | -9.4 |  |
| Sign flip 10 % | CIFAR-10 | ClusterFedAvg | **-16.5** | **+12.4** [0.9, 24.0] weak | **+43.5** | **-28.9** |  |
| Sign flip 10 % | Fashion-MNIST | HeteroFL | **-8.7** | **+48.4** [28.6, 68.1] strong | **+70.5** | **-57.1** |  |
| Sign flip 10 % | Fashion-MNIST | FedRolex | **-13.5** | **+32.4** [17.3, 47.5] strong; 33-96: **+28.0** | **+65.5** | **-45.9** |  |
| Sign flip 10 % | Fashion-MNIST | ClusterFedAvg | **-11.4** | **+36.8** [25.4, 48.3] strong | **+57.2** | **-48.3** |  |
| Random flip 20 % | CIFAR-10 | HeteroFL | **-11.5** | **-2.6** [-4.7, -0.4] weak | +2.1 | **-8.9** |  |
| Random flip 20 % | CIFAR-10 | FedRolex | -2.7 | **-6.3** [-10.1, -2.5] strong; 33-96: **-5.8** | -5.6 | +3.6 |  |
| Random flip 20 % | CIFAR-10 | ClusterFedAvg | **-16.5** | **-4.1** [-6.7, -1.4] strong | +0.6 | **-12.4** |  |
| Random flip 20 % | Fashion-MNIST | HeteroFL | **-8.7** | **+6.2** [3.7, 8.7] strong | **+10.1** | **-15.0** |  |
| Random flip 20 % | Fashion-MNIST | FedRolex | **-13.5** | -2.2 [-5.5, 1.2]; 33-96: -0.8 | +1.9 | **-11.3** |  |
| Random flip 20 % | Fashion-MNIST | ClusterFedAvg | **-11.4** | **+3.7** [0.2, 7.1] weak | **+7.6** | **-15.1** |  |
| Random flip 10 % | CIFAR-10 | HeteroFL | **-11.5** | **-2.1** [-3.5, -0.7] strong | +0.3 | **-9.4** |  |
| Random flip 10 % | CIFAR-10 | FedRolex | -2.7 | **-4.4** [-5.5, -3.3] strong; 33-96: **-3.4** | -4.4 | +1.7 |  |
| Random flip 10 % | CIFAR-10 | ClusterFedAvg | **-16.5** | -3.5 [-7.0, 0.0] | -1.9 | **-13.0** |  |
| Random flip 10 % | Fashion-MNIST | HeteroFL | **-8.7** | +2.1 [-1.4, 5.7] | +3.9 | **-10.9** |  |
| Random flip 10 % | Fashion-MNIST | FedRolex | **-13.5** | -1.7 [-3.4, 0.1]; 33-96: **-1.5** | +0.3 | **-11.8** |  |
| Random flip 10 % | Fashion-MNIST | ClusterFedAvg | **-11.4** | **+1.8** [0.6, 2.9] strong | **+3.6** | **-13.2** |  |

**Source-to-target rate**

| Dataset | Method | Clean score | Source-to-target rate | Macro-F1 under attack |
|---|---|---:|---|---:|
| CIFAR-10 | HeteroFL | **-11.5** | -2.5 [-14.1, 9.2] | **-9.8** |
| CIFAR-10 | FedRolex | -2.7 | **-7.9** [-11.8, -4.1] strong; 33-96: **-3.5** | -1.0 |
| CIFAR-10 | ClusterFedAvg | **-16.5** | -8.0 [-16.5, 0.6] | **-14.4** |
| Fashion-MNIST | HeteroFL | **-8.7** | -5.7 [-12.2, 0.9] | **-7.4** |
| Fashion-MNIST | FedRolex | **-13.5** | **-9.8** [-16.3, -3.4] strong; 33-96: **-8.6** | **-9.6** |
| Fashion-MNIST | ClusterFedAvg | **-11.4** | **-8.8** [-16.0, -1.5] weak | **-9.0** |

- **Clean score:** lower than the sum in 5 of 6 cases, all strong (-8.7 to -16.5). FedRolex on CIFAR-10 is not clear (-2.7).
- **ClusterFedAvg, sign flip 20 %:** clean **-16.5** and **-11.4**, damage **+9.5** (weak) and **+32.5** (strong), score under attack **-25.9** and **-43.9**.
- **Counts.** 40 complete macro-F1 contrasts: 13 more than the sum, 13 less. All 13 "more" stay in percent of the clean score. Of the 13 "less" 11 do not. The other two (Gaussian on CIFAR-10, ClusterFedAvg and FedRolex) have no room in five and three seeds. So nothing shows that the two kinds weaken each other. Rates: 6 contrasts, 3 less.
- **No room at sign flip 30 %:** in 3 to 5 of 5 seeds in every row. For ClusterFedAvg on CIFAR-10 the sum would be 44.8 points of damage, but the clean model has only 35.3.
- **What speaks against it:** the result at 20 % was seen before it was stressed. Clean cost and damage come from the same runs, so they are not two independent confirmations.
- Safe: "With 20 % sign-flipping clients, the damage of ClusterFedAvg was larger than the two separate effects predict, by 32.5 points on Fashion-MNIST and by 9.5 on CIFAR-10, where the result is weak." (owner) Do not write: "Data and model heterogeneity reinforce each other."
- Place: appendix, one sentence in the main text, as for IDS.
- **IDS: same direction** (20 %, ClusterFedAvg: +25.7 strong, +20.4 moderate). From the values per seed the clean score there is 16.2 and 6.4 points lower than the sum.

## H1 in HM at 10 and 20 % (registered secondary, for C2)

| Attack | Dataset | Method | Difference in damage | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Macro-F1 under attack |
|---|---|---|---|---|---:|---:|
| Sign flip 20 % | CIFAR-10 | HeteroFL | **+1.3** [0.7, 2.0] strong | +1.4 +1.2 +0.6 +1.6 +1.9 | **+2.0** | 68.2 and 73.1 |
| Sign flip 20 % | CIFAR-10 | FedRolex | **+2.2** [1.5, 2.9] strong; 33-96: **+1.7** | +1.7 +2.5 +2.5 +1.6 +2.8 | **+8.2** | 48.8 and 73.1 |
| Sign flip 20 % | CIFAR-10 | ClusterFedAvg | **+1.3** [0.9, 1.7] strong | +1.6 +1.7 +0.9 +1.2 +1.2 | **+1.8** | 70.1 and 73.1 |
| Sign flip 20 % | Fashion-MNIST | HeteroFL | **+0.8** [0.5, 1.1] strong | +1.1 +0.5 +0.8 +0.7 +1.0 | **+0.9** | 88.7 and 90.9 |
| Sign flip 20 % | Fashion-MNIST | FedRolex | **+3.2** [2.1, 4.4] strong; 33-96: **+3.7** | +2.2 +3.1 +4.1 +2.6 +4.2 | **+5.0** | 74.6 and 90.9 |
| Sign flip 20 % | Fashion-MNIST | ClusterFedAvg | **+0.5** [0.2, 0.8] strong | +0.7 +0.1 +0.7 +0.5 +0.4 | **+0.5** | 90.0 and 90.9 |
| Sign flip 10 % | CIFAR-10 | HeteroFL | +0.7 [-0.1, 1.5] | +0.3 +1.0 -0.2 +1.2 +1.2 | +1.1 | 72.3 and 76.6 |
| Sign flip 10 % | CIFAR-10 | FedRolex | **+0.9** [0.3, 1.4] strong; 33-96: **+0.7** | +1.2 +0.3 +1.3 +0.6 +0.9 | **+3.2** | 53.7 and 76.6 |
| Sign flip 10 % | CIFAR-10 | ClusterFedAvg | +0.5 [-0.3, 1.4] | +0.2 +1.6 +0.8 -0.0 +0.1 | +0.7 | 74.4 and 76.6 |
| Sign flip 10 % | Fashion-MNIST | HeteroFL | **+0.4** [0.2, 0.6] strong | +0.6 +0.2 +0.5 +0.2 +0.5 | **+0.5** | 90.0 and 91.8 |
| Sign flip 10 % | Fashion-MNIST | FedRolex | **+1.3** [0.6, 1.9] strong; 33-96: **+1.5** | +0.5 +1.7 +1.4 +1.0 +1.8 | **+1.9** | 77.4 and 91.8 |
| Sign flip 10 % | Fashion-MNIST | ClusterFedAvg | **+0.3** [0.2, 0.4] strong | +0.3 +0.2 +0.4 +0.2 +0.3 | **+0.3** | 91.0 and 91.8 |
| Random flip 20 % | CIFAR-10 | HeteroFL | +0.3 [-0.4, 1.0] | +0.9 +0.0 -0.1 +1.0 -0.2 | +0.7 | 69.8 and 73.7 |
| Random flip 20 % | CIFAR-10 | FedRolex | **+0.7** [0.2, 1.2] moderate, no claim; 33-96: +0.3 | +0.9 +1.2 +0.6 +0.2 +0.6 | **+4.8** | 50.9 and 73.7 |
| Random flip 20 % | CIFAR-10 | ClusterFedAvg | **+0.8** [0.3, 1.3] strong | +0.8 +1.5 +0.7 +0.7 +0.4 | **+1.2** | 71.3 and 73.7 |
| Random flip 20 % | Fashion-MNIST | HeteroFL | **-1.3** [-1.7, -0.9] strong | -1.7 -1.1 -1.5 -1.4 -0.9 | **-1.4** | 87.4 and 87.5 |
| Random flip 20 % | Fashion-MNIST | FedRolex | **+3.3** [2.3, 4.3] strong; 33-96: **+2.4** | +2.1 +3.3 +3.9 +3.0 +4.2 | **+5.8** | 71.1 and 87.5 |
| Random flip 20 % | Fashion-MNIST | ClusterFedAvg | +0.5 [-0.1, 1.2] | +0.2 +0.1 +1.2 +0.9 +0.2 | +0.6 | 86.4 and 87.5 |
| Random flip 10 % | CIFAR-10 | HeteroFL | +0.4 [-0.0, 0.9] | +0.6 +0.2 +0.5 +0.8 -0.0 | +0.6 | 73.2 and 77.2 |
| Random flip 10 % | CIFAR-10 | FedRolex | **+0.9** [0.6, 1.2] strong; 33-96: **+0.8** | +1.1 +1.1 +0.9 +0.7 +0.6 | **+3.0** | 54.2 and 77.2 |
| Random flip 10 % | CIFAR-10 | ClusterFedAvg | +0.6 [-0.4, 1.6] | +0.3 +1.5 +0.7 -0.5 +1.0 | +0.8 | 74.9 and 77.2 |
| Random flip 10 % | Fashion-MNIST | HeteroFL | **+0.4** [0.1, 0.6] moderate | +0.1 +0.3 +0.3 +0.4 +0.7 | **+0.4** | 89.6 and 91.4 |
| Random flip 10 % | Fashion-MNIST | FedRolex | **+2.7** [1.9, 3.4] strong; 33-96: **+2.7** | +1.6 +2.7 +3.0 +2.9 +3.0 | **+3.9** | 75.6 and 91.4 |
| Random flip 10 % | Fashion-MNIST | ClusterFedAvg | **+0.4** [0.2, 0.7] strong | +0.1 +0.3 +0.5 +0.6 +0.7 | **+0.5** | 90.4 and 91.4 |

## Against the first reading (sections 1 to 3)

No number disagrees. Two statements need care:
1. **Message 2, "Yes as small":** true for random and sign flips. Not for Gaussian noise, which section 2 already names as an exception. The message should say which attacks it means.
2. **Message 3 at 10 %:** the values are right. But at 10 % too the larger part of the CIFAR-10 gap was there without attack (58 %).

# Block 4: how many attackers? (C5)

Tool: `tools/ids/image_share.py` with `test_image_share.py`. The definitions were pushed (4e4b36b) before the run. Added after the first run and marked so below: the list of results that fail the two scales, the count of results for which the second scale is a real test, the count of seeds in which damage rises at both steps, and the gap between best and worst size. Figure: `fig_c5_images.png` (`notebooks/image_figure_share.ipynb`). All seeds, sizes and shares: `image-share.csv`, 1,440 models.

Positive is more damage. Bold is clear, a bold score is below 15 %. Rounds 65-96. Shares: 10, 20 and 30 % are 3, 6 and 9 of 30 clients. FedDF and DC-FL follow in Block 7.

## Two scales: the counts (rule 6)

| Comparison | Clear in points | Also clear in % of the clean score, same direction |
|---|---:|---:|
| HM minus HOM (H1) | 34 | 33 |
| HSM minus HS (H1) | 25 | 15 |
| HS minus HOM | 8 | 8 |
| Both kinds minus their sum | 26 | 15 |
| HM, minus ClusterFedAvg (H2) | 18 | 17 |
| HSM, minus ClusterFedAvg (H2) | 5 | **1** |
| **All, images** | **116** | **89** |
| All, IDS (noted only, no IDS number changed) | 43 | 42 |

- The owner's counts are confirmed: 89 of 116, 5 of 23 fail in H2, 1 of 43 fails on IDS (FedRolex, Gaussian, ToN-IoT, -1.1). 87 of the 89 also pass the FedRolex rule. Of the 25 registered main macro-F1 results that are clear, 23 pass. The two that fail are FedRolex in HM at random flip 30 % and FedDF in HM at sign flip 30 %, both CIFAR-10.
- **"Less" fails much more often than "more":** 23 of 44 against 4 of 72. In HSM minus HS, all ten results that say "less" fail. So no result on the images carries the claim that mixed sizes reduce damage when data are non-IID.
- Four results turn round: clear "less" in points, clear "more" in percent (FedRolex, HM minus HOM, random flip 30 %; HeteroFL, HSM minus HS, random flip 30 % and Gaussian; FedRolex, HSM minus HS, Gaussian; all CIFAR-10).
- **H2 in HSM keeps one result:** FedDF, Fashion-MNIST, sign flip 10 %, **+19.6** [15.0, 24.1] strong, in percent **+13.9** [10.6, 17.3].
- **How far the rule tests (added after the first run, corrected in Block 5).** An arm that starts from a lower clean score and loses more points almost always loses more in percent too. This is the position of all 54 "more" results of H1 and of HS minus HOM, and all 54 pass. The first version of this text said that they pass by arithmetic. **Strictly forced are only 14 of the 54.** The registered percent is the mean over the sizes, so it is forced only if in every seed every size has more damage and no higher clean score. For the other 40 passing is very likely, but not certain. The 7 "less" results of H2 in HM are in the same position, none of them strictly forced. So passing is weak support for these 61, and none for the 14. The other 29 single comparisons are the real test: 13 pass. (The 26 comparisons with the sum are not sorted this way.) The rule stays useful, because it adds the stricter of the two scales. "89 of 116" is not cited.

**The 27 results that carry no claim** (registered points stay as they are)

| Comparison | Method | Dataset | Attack | Points (registered) | % of the clean score |
|---|---|---|---|---|---|
| HM minus HOM | FedRolex | CIFAR-10 | Random flip 30 % | **-1.2** [-2.1, -0.2] moderate | **+4.5** [2.9, 6.0] strong |
| HSM minus HS | HeteroFL | CIFAR-10 | Random flip 30 % | **-3.5** [-6.2, -0.7] weak | **+4.5** [0.7, 8.4] weak |
| HSM minus HS | HeteroFL | CIFAR-10 | Random flip 10 % | **-1.7** [-3.2, -0.2] weak | +0.9 [-2.9, 4.8] |
| HSM minus HS | HeteroFL | CIFAR-10 | Gaussian 30 % | **-4.7** [-6.9, -2.6] strong | **+5.9** [2.8, 9.1] strong |
| HSM minus HS | FedRolex | CIFAR-10 | Sign flip 30 % | **-15.3** [-28.2, -2.4] weak | +10.5 [-5.1, 26.0] |
| HSM minus HS | FedRolex | CIFAR-10 | Random flip 30 % | **-7.9** [-12.4, -3.4] strong | -0.4 [-10.2, 9.5] |
| HSM minus HS | FedRolex | CIFAR-10 | Random flip 20 % | **-5.6** [-9.4, -1.9] moderate | -0.7 [-11.9, 10.4] |
| HSM minus HS | FedRolex | CIFAR-10 | Random flip 10 % | **-3.5** [-4.7, -2.4] strong | -1.4 [-6.7, 4.0] |
| HSM minus HS | FedRolex | CIFAR-10 | Gaussian 30 % | **-9.1** [-12.8, -5.3] strong | **+10.0** [6.8, 13.1] strong |
| HSM minus HS | FedRolex | Fashion-MNIST | Sign flip 30 % | **-19.8** [-28.3, -11.3] strong | +5.0 [-4.3, 14.2] |
| HSM minus HS | ClusterFedAvg | CIFAR-10 | Random flip 30 % | **-5.3** [-8.5, -2.1] strong | +3.0 [-0.1, 6.1] |
| HM, minus ClusterFedAvg | FedDF | CIFAR-10 | Sign flip 30 % | **-1.2** [-2.3, -0.2] weak | -1.3 [-2.7, 0.1] |
| HSM, minus ClusterFedAvg | DC-FL | CIFAR-10 | Gaussian 30 % | **+2.8** [0.2, 5.4] weak | +1.6 [-3.2, 6.4] |
| HSM, minus ClusterFedAvg | FedDF | CIFAR-10 | Sign flip 20 % | **+7.2** [2.8, 11.7] strong | +2.1 [-3.0, 7.2] |
| HSM, minus ClusterFedAvg | FedDF | CIFAR-10 | Gaussian 30 % | **+6.1** [2.1, 10.1] strong | +4.4 [-0.6, 9.4] |
| HSM, minus ClusterFedAvg | FedDF | Fashion-MNIST | Sign flip 20 % | **+12.6** [9.1, 16.2] strong | +2.9 [-0.9, 6.7] |
| Both kinds minus their sum | HeteroFL | CIFAR-10 | Random flip 20 % | **-2.6** [-4.7, -0.4] weak | +2.1 [-1.8, 6.1] |
| Both kinds minus their sum | HeteroFL | CIFAR-10 | Random flip 10 % | **-2.1** [-3.5, -0.7] strong | +0.3 [-3.3, 3.9] |
| Both kinds minus their sum | HeteroFL | CIFAR-10 | Gaussian 30 % | **-10.7** [-14.1, -7.3] strong | -3.2 [-6.6, 0.3] |
| Both kinds minus their sum | FedRolex | CIFAR-10 | Sign flip 30 % | **-18.9** [-33.0, -4.9] weak | -3.5 [-20.4, 13.4] |
| Both kinds minus their sum | FedRolex | CIFAR-10 | Random flip 30 % | **-6.7** [-10.5, -3.0] strong | -4.8 [-14.0, 4.4] |
| Both kinds minus their sum | FedRolex | CIFAR-10 | Random flip 20 % | **-6.3** [-10.1, -2.5] strong | -5.6 [-17.0, 5.9] |
| Both kinds minus their sum | FedRolex | CIFAR-10 | Random flip 10 % | **-4.4** [-5.5, -3.3] strong | -4.4 [-9.5, 0.8] |
| Both kinds minus their sum | FedRolex | Fashion-MNIST | Sign flip 30 % | **-26.3** [-35.8, -16.9] strong | -4.9 [-15.6, 5.8] |
| Both kinds minus their sum | FedRolex | Fashion-MNIST | Gaussian 30 % | **-12.4** [-15.2, -9.7] strong | +0.5 [-2.2, 3.2] |
| Both kinds minus their sum | ClusterFedAvg | CIFAR-10 | Random flip 30 % | **-6.5** [-9.3, -3.7] strong | +1.2 [-1.6, 4.0] |
| Both kinds minus their sum | ClusterFedAvg | CIFAR-10 | Random flip 20 % | **-4.1** [-6.7, -1.4] strong | +0.6 [-3.0, 4.2] |

## C5. Sign flip at 10, 20 and 30 %

Each cell: damage in points (in percent of the clean score), macro-F1 left, then the damage of seeds 42, 211, 307, 509, 701.

| Dataset | Condition, method | 10 % | 20 % | 30 % |
|---|---|---|---|---|
| CIFAR-10 | HOM FedAvg | 2.2 (3 %), leaves 76.6<br>2.5 1.9 2.2 2.2 2.4 | 5.7 (7 %), leaves 73.1<br>6.1 5.8 5.4 5.8 5.6 | 11.1 (14 %), leaves 67.8<br>11.0 11.7 11.2 10.4 11.1 |
| CIFAR-10 | HM HeteroFL | 3.0 (4 %), leaves 72.3<br>2.9 2.9 2.0 3.5 3.6 | 7.1 (9 %), leaves 68.2<br>7.6 6.9 6.0 7.4 7.5 | 14.4 (19 %), leaves 60.9<br>16.3 14.2 12.6 14.4 14.4 |
| CIFAR-10 | HM FedRolex | 3.1 (6 %), leaves 53.7<br>3.7 2.2 3.4 2.8 3.3 | 7.9 (16 %), leaves 48.8<br>7.8 8.2 7.9 7.4 8.4 | 14.7 (28 %), leaves 42.1<br>16.2 13.9 14.5 13.8 15.0 |
| CIFAR-10 | HM ClusterFedAvg | 2.8 (4 %), leaves 74.4<br>2.7 3.5 3.0 2.2 2.5 | 7.0 (9 %), leaves 70.1<br>7.7 7.4 6.4 7.0 6.8 | 15.2 (20 %), leaves 61.9<br>16.4 15.9 14.6 14.7 14.6 |
| CIFAR-10 | HS FedAvg | 6.2 (12 %), leaves 47.2<br>7.2 1.7 16.6 3.6 1.8 | 18.6 (35 %), leaves 34.8<br>12.1 19.0 25.2 16.3 20.3 | 40.6 (76 %), leaves **12.8**<br>52.5 30.1 40.2 33.5 46.7 |
| CIFAR-10 | HSM HeteroFL | 23.9 (62 %), leaves **14.5**<br>25.4 14.3 18.2 31.0 30.7 | 33.6 (86 %), leaves **4.8**<br>37.5 37.7 26.4 33.2 32.9 | 35.7 (93 %), leaves **2.6**<br>38.0 39.7 33.3 34.0 33.7 |
| CIFAR-10 | HSM FedRolex | 13.7 (48 %), leaves **14.9**<br>10.2 7.1 12.6 21.6 16.9 | 21.5 (74 %), leaves **7.1**<br>25.8 19.3 18.7 25.2 18.3 | 25.3 (87 %), leaves **3.3**<br>26.3 25.5 28.7 25.7 20.2 |
| CIFAR-10 | HSM ClusterFedAvg | 19.2 (56 %), leaves 16.1<br>15.1 15.9 19.8 30.9 14.1 | 29.3 (84 %), leaves **5.9**<br>30.4 27.0 27.8 33.2 28.3 | 32.9 (93 %), leaves **2.3**<br>34.4 35.1 31.4 35.0 28.9 |
| Fashion-MNIST | HOM FedAvg | 0.4 (0 %), leaves 91.8<br>0.3 0.4 0.4 0.4 0.4 | 1.2 (1 %), leaves 90.9<br>1.1 1.5 1.2 1.1 1.2 | 2.4 (3 %), leaves 89.7<br>2.4 2.4 2.5 2.5 2.4 |
| Fashion-MNIST | HM HeteroFL | 0.8 (1 %), leaves 90.0<br>0.9 0.7 0.9 0.6 0.9 | 2.0 (2 %), leaves 88.7<br>2.2 1.9 2.0 1.8 2.2 | 4.1 (5 %), leaves 86.6<br>4.2 3.9 4.0 4.1 4.4 |
| Fashion-MNIST | HM FedRolex | 1.7 (2 %), leaves 77.4<br>0.9 2.1 1.7 1.3 2.3 | 4.5 (6 %), leaves 74.6<br>3.3 4.6 5.2 3.7 5.5 | 9.0 (13 %), leaves 70.1<br>9.6 8.7 9.9 7.7 9.1 |
| Fashion-MNIST | HM ClusterFedAvg | 0.7 (1 %), leaves 91.0<br>0.6 0.6 0.7 0.6 0.7 | 1.7 (2 %), leaves 90.0<br>1.8 1.6 1.9 1.6 1.7 | 3.9 (4 %), leaves 87.7<br>3.8 3.9 4.0 3.9 4.2 |
| Fashion-MNIST | HS FedAvg | 7.9 (10 %), leaves 71.7<br>0.5 7.8 19.5 1.6 10.2 | 25.4 (32 %), leaves 54.3<br>6.1 26.3 31.3 26.9 36.4 | 68.2 (86 %), leaves **11.4**<br>77.1 65.2 68.3 61.5 68.9 |
| Fashion-MNIST | HSM HeteroFL | 56.7 (81 %), leaves **12.8**<br>64.3 39.4 54.5 67.8 57.7 | 64.5 (93 %), leaves **5.0**<br>69.7 65.9 58.8 69.2 58.9 | 65.2 (95 %), leaves **3.5**, 1 coll.<br>- 66.5 63.2 71.1 60.2 |
| Fashion-MNIST | HSM FedRolex | 41.6 (77 %), leaves **11.5**<br>48.6 39.4 36.5 42.8 40.8 | 46.9 (88 %), leaves **6.2**<br>51.8 45.9 43.8 50.8 42.2 | 48.5 (91 %), leaves **4.7**<br>52.4 48.2 46.6 52.3 42.8 |
| Fashion-MNIST | HSM ClusterFedAvg | 45.1 (68 %), leaves 22.7<br>47.0 43.8 46.9 48.4 39.2 | 58.4 (87 %), leaves **9.4**<br>65.1 58.5 54.0 58.9 55.4 | 63.7 (95 %), leaves **3.3**, 1 coll.<br>70.5 - 55.6 69.3 59.3 |

**Every size**: damage in points (in percent), macro-F1 left.

| Dataset | Condition, method | Small: 10 % | Small: 20 % | Small: 30 % | Medium: 10 % | Medium: 20 % | Medium: 30 % | Large: 10 % | Large: 20 % | Large: 30 % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CIFAR-10 | HOM FedAvg | 2 (3 %), 68.8 | 6 (9 %), 65.0 | 11 (16 %), 60.2 | 2 (3 %), 77.9 | 6 (7 %), 74.2 | 11 (14 %), 69.0 | 2 (3 %), 83.2 | 5 (6 %), 80.2 | 11 (13 %), 74.2 |
| CIFAR-10 | HM HeteroFL | 3 (5 %), 64.1 | 6 (10 %), 60.8 | 13 (19 %), 54.5 | 3 (4 %), 73.1 | 7 (9 %), 68.9 | 14 (19 %), 61.8 | 3 (3 %), 79.8 | 8 (9 %), 75.0 | 16 (20 %), 66.4 |
| CIFAR-10 | HM FedRolex | 3 (8 %), 29.8 | 6 (20 %), 26.0 | 11 (34 %), 21.3 | 4 (7 %), 53.3 | 10 (18 %), 47.0 | 18 (32 %), 39.2 | 3 (3 %), 77.8 | 7 (9 %), 73.5 | 15 (18 %), 65.7 |
| CIFAR-10 | HM ClusterFedAvg | 3 (4 %), 67.6 | 6 (8 %), 64.3 | 13 (19 %), 56.9 | 3 (4 %), 75.5 | 7 (10 %), 70.8 | 15 (19 %), 63.2 | 3 (3 %), 80.2 | 8 (9 %), 75.3 | 17 (21 %), 65.8 |
| CIFAR-10 | HS FedAvg | 8 (16 %), 39.7 | 18 (38 %), 29.4 | 36 (76 %), **11.2** | 6 (10 %), 49.6 | 19 (35 %), 35.9 | 42 (77 %), **12.7** | 5 (9 %), 52.4 | 18 (32 %), 39.2 | 43 (75 %), **14.6** |
| CIFAR-10 | HSM HeteroFL | 16 (50 %), **14.9** | 25 (81 %), **5.4** | 28 (90 %), **3.0** | 24 (60 %), 16.7 | 36 (88 %), **4.6** | 38 (94 %), **2.7** | 32 (75 %), **11.7** | 39 (90 %), **4.4** | 41 (95 %), **2.2** |
| CIFAR-10 | HSM FedRolex | 6 (42 %), **8.5** | 10 (69 %), **4.4** | 12 (79 %), **3.0** | 14 (51 %), **14.2** | 21 (75 %), **7.4** | 25 (89 %), **3.2** | 21 (51 %), 21.9 | 33 (79 %), **9.5** | 39 (92 %), **3.7** |
| CIFAR-10 | HSM ClusterFedAvg | 16 (53 %), **13.8** | 24 (84 %), **5.2** | 27 (92 %), **2.4** | 15 (41 %), 24.6 | 32 (81 %), **7.9** | 37 (94 %), **2.5** | 27 (74 %), **9.9** | 32 (88 %), **4.7** | 34 (94 %), **2.1** |
| Fashion-MNIST | HOM FedAvg | 0 (0 %), 90.2 | 1 (2 %), 89.2 | 2 (3 %), 88.1 | 0 (0 %), 92.0 | 1 (1 %), 91.2 | 2 (3 %), 90.0 | 0 (0 %), 93.1 | 1 (1 %), 92.5 | 2 (3 %), 91.1 |
| Fashion-MNIST | HM HeteroFL | 1 (1 %), 87.5 | 2 (3 %), 86.0 | 5 (5 %), 83.8 | 1 (1 %), 90.3 | 2 (2 %), 89.3 | 4 (4 %), 87.6 | 1 (1 %), 92.2 | 2 (2 %), 90.9 | 4 (5 %), 88.5 |
| Fashion-MNIST | HM FedRolex | 3 (4 %), 60.2 | 8 (13 %), 55.1 | 14 (22 %), 48.8 | 2 (2 %), 80.7 | 4 (5 %), 78.4 | 9 (11 %), 73.2 | 1 (1 %), 91.3 | 2 (2 %), 90.3 | 4 (4 %), 88.2 |
| Fashion-MNIST | HM ClusterFedAvg | 1 (1 %), 89.7 | 2 (2 %), 88.6 | 4 (4 %), 86.5 | 1 (1 %), 91.2 | 2 (2 %), 90.3 | 4 (4 %), 88.0 | 1 (1 %), 92.1 | 2 (2 %), 91.0 | 4 (4 %), 88.6 |
| Fashion-MNIST | HS FedAvg | 6 (8 %), 70.2 | 21 (28 %), 55.5 | 67 (88 %), **9.6** | 8 (11 %), 71.6 | 27 (34 %), 53.1 | 68 (85 %), **12.1** | 9 (11 %), 73.4 | 28 (35 %), 54.2 | 70 (85 %), **12.7** |
| Fashion-MNIST | HSM HeteroFL | 43 (70 %), 18.7 | 57 (91 %), **5.2** | 58 (96 %), **2.5** | 62 (83 %), **12.5** | 70 (94 %), **4.3** | 71 (95 %), **3.9** | 65 (90 %), **7.1** | 67 (92 %), **5.5** | 67 (94 %), **4.1** |
| Fashion-MNIST | HSM FedRolex | 23 (72 %), **8.7** | 27 (85 %), **4.7** | 28 (89 %), **3.5** | 45 (81 %), **10.6** | 50 (90 %), **5.6** | 51 (92 %), **4.7** | 57 (79 %), 15.2 | 64 (89 %), **8.3** | 66 (92 %), **5.8** |
| Fashion-MNIST | HSM ClusterFedAvg | 46 (74 %), 15.3 | 56 (91 %), **5.7** | 59 (96 %), **2.6** | 26 (39 %), 46.0 | 55 (77 %), 16.9 | 67 (94 %), **4.2** | 62 (90 %), **6.7** | 64 (92 %), **5.6** | 65 (96 %), **3.0** |

**Steps.** Jump = second step minus first step. Above zero: damage grows faster from 20 to 30 % than from 10 to 20 %.

| Dataset | Condition, method | Scale | 10 to 20 % | 20 to 30 % | Jump |
|---|---|---|---|---|---|
| CIFAR-10 | HOM FedAvg | points | **+3.5** [3.1, 3.9] strong | **+5.3** [4.7, 6.0] strong | **+1.8** [1.1, 2.6] strong |
| CIFAR-10 | HOM FedAvg | % | **+4.5** [4.0, 4.9] strong | **+6.8** [5.8, 7.7] strong | **+2.3** [1.3, 3.3] strong |
| CIFAR-10 | HM HeteroFL | points | **+4.1** [3.7, 4.5] strong | **+7.3** [6.3, 8.3] strong | **+3.2** [2.6, 3.8] strong |
| CIFAR-10 | HM HeteroFL | % | **+5.4** [4.8, 6.0] strong | **+9.7** [8.5, 10.9] strong | **+4.3** [3.6, 5.0] strong |
| CIFAR-10 | HM FedRolex | points | **+4.8** [3.9, 5.8] strong | **+6.8** [5.5, 8.0] strong | +1.9 [-0.1, 4.0] |
| CIFAR-10 | HM FedRolex | % | **+9.4** [7.5, 11.4] strong | **+12.6** [10.8, 14.4] strong | +3.2 [-0.4, 6.7] |
| CIFAR-10 | HM ClusterFedAvg | points | **+4.3** [3.4, 5.1] strong | **+8.2** [7.6, 8.7] strong | **+3.9** [2.9, 4.9] strong |
| CIFAR-10 | HM ClusterFedAvg | % | **+5.5** [4.4, 6.6] strong | **+10.6** [9.9, 11.3] strong | **+5.1** [3.7, 6.5] strong |
| CIFAR-10 | HS FedAvg | points | **+12.4** [5.3, 19.5] strong | **+22.0** [7.5, 36.6] moderate | +9.6 [-9.6, 28.9] |
| CIFAR-10 | HS FedAvg | % | **+23.4** [9.8, 37.0] strong | **+40.9** [15.0, 66.8] strong | +17.5 [-16.6, 51.6] |
| CIFAR-10 | HSM HeteroFL | points | +9.7 [-1.3, 20.6] | +2.2 [-1.1, 5.5] | -7.5 [-18.6, 3.7] |
| CIFAR-10 | HSM HeteroFL | % | +24.5 [-0.4, 49.5] | +6.4 [-4.1, 16.8] | -18.2 [-45.0, 8.7] |
| CIFAR-10 | HSM FedRolex | points | **+7.8** [0.4, 15.2] weak | +3.8 [-1.4, 9.0] | -4.0 [-13.0, 5.1] |
| CIFAR-10 | HSM FedRolex | % | **+26.2** [1.0, 51.4] weak | +12.3 [-2.9, 27.5] | -13.9 [-44.6, 16.8] |
| CIFAR-10 | HSM ClusterFedAvg | points | **+10.2** [3.7, 16.7] strong | +3.6 [-0.0, 7.2] | -6.6 [-13.6, 0.4] |
| CIFAR-10 | HSM ClusterFedAvg | % | **+28.3** [12.0, 44.5] strong | **+8.9** [0.8, 17.0] weak | **-19.4** [-35.9, -2.8] weak |
| Fashion-MNIST | HOM FedAvg | points | **+0.8** [0.7, 1.0] strong | **+1.2** [1.0, 1.4] strong | +0.4 [0.0, 0.7] |
| Fashion-MNIST | HOM FedAvg | % | **+0.9** [0.7, 1.1] strong | **+1.3** [1.1, 1.6] strong | +0.4 [0.0, 0.8] |
| Fashion-MNIST | HM HeteroFL | points | **+1.2** [1.1, 1.3] strong | **+2.1** [1.9, 2.3] strong | **+0.9** [0.7, 1.1] strong |
| Fashion-MNIST | HM HeteroFL | % | **+1.4** [1.2, 1.5] strong | **+2.3** [2.1, 2.6] strong | **+1.0** [0.7, 1.3] strong |
| Fashion-MNIST | HM FedRolex | points | **+2.8** [2.1, 3.4] strong | **+4.5** [3.2, 5.8] strong | **+1.7** [0.1, 3.3] weak |
| Fashion-MNIST | HM FedRolex | % | **+4.0** [3.1, 4.9] strong | **+6.2** [4.2, 8.2] strong | +2.2 [-0.2, 4.6] |
| Fashion-MNIST | HM ClusterFedAvg | points | **+1.0** [0.9, 1.2] strong | **+2.2** [2.0, 2.5] strong | **+1.2** [0.8, 1.6] strong |
| Fashion-MNIST | HM ClusterFedAvg | % | **+1.1** [1.0, 1.3] strong | **+2.4** [2.1, 2.7] strong | **+1.3** [0.9, 1.7] strong |
| Fashion-MNIST | HS FedAvg | points | **+17.5** [6.5, 28.4] strong | **+42.8** [23.0, 62.6] strong | +25.3 [-4.1, 54.8] |
| Fashion-MNIST | HS FedAvg | % | **+22.2** [7.5, 37.0] strong | **+53.6** [31.0, 76.1] strong | +31.3 [-3.8, 66.5] |
| Fashion-MNIST | HSM HeteroFL | points | +7.8 [-5.4, 21.0] | finished seeds: +0.6, +4.3, +1.9, +1.3 | finished seeds: -25.9, +0.0, +0.5, +0.0 |
| Fashion-MNIST | HSM HeteroFL | % | +11.6 [-7.8, 30.9] | finished seeds: +0.8, +7.2, +2.6, +2.1 | finished seeds: -38.2, +0.1, +0.7, +0.1 |
| Fashion-MNIST | HSM FedRolex | points | **+5.3** [1.7, 8.8] moderate | **+1.6** [0.3, 2.8] weak | **-3.7** [-6.4, -1.1] moderate |
| Fashion-MNIST | HSM FedRolex | % | **+10.3** [4.0, 16.5] strong | **+3.1** [0.7, 5.5] moderate | **-7.2** [-12.2, -2.2] moderate |
| Fashion-MNIST | HSM ClusterFedAvg | points | **+13.3** [7.8, 18.9] strong | finished seeds: +5.4, +1.6, +10.4, +3.9 | finished seeds: -12.8, -5.4, -0.1, -12.2 |
| Fashion-MNIST | HSM ClusterFedAvg | % | **+19.1** [13.4, 24.8] strong | finished seeds: +7.5, +3.1, +14.1, +5.7 | finished seeds: -17.6, -11.6, -0.2, -15.6 |

**Mixed sizes with non-IID data against one size, HSM minus HS**

| Dataset | Method | Share | Points (main) | Seeds 42, 211, 307, 509, 701 | % of the clean score | Under attack: HSM and HS | Claim |
|---|---|---|---|---|---|---:|---|
| CIFAR-10 | HeteroFL | 30 % | -4.9 [-17.3, 7.6] | -14.5 +9.6 -7.0 +0.5 -13.0 | +16.7 [-2.8, 36.2] | **2.6** and **12.8** | - |
| CIFAR-10 | HeteroFL | 20 % | **+15.0** [3.9, 26.1] weak | +25.4 +18.7 +1.3 +16.9 +12.6 | **+51.2** [28.6, 73.9] strong | **4.8** and 34.8 | yes |
| CIFAR-10 | HeteroFL | 10 % | **+17.7** [3.8, 31.7] weak | +18.2 +12.5 +1.6 +27.4 +28.8 | **+50.1** [14.2, 86.1] weak | **14.5** and 47.2 | yes |
| CIFAR-10 | FedRolex | 30 % | **-15.3** [-28.2, -2.4] weak; 33-96: **-14.7** | -26.2 -4.6 -11.5 -7.8 -26.5 | +10.5 [-5.1, 26.0] | **3.3** and **12.8** | no |
| CIFAR-10 | FedRolex | 20 % | +2.9 [-7.4, 13.1]; 33-96: +0.7 | +13.8 +0.3 -6.5 +8.9 -2.0 | **+39.1** [11.0, 67.2] moderate | **7.1** and 34.8 | - |
| CIFAR-10 | FedRolex | 10 % | +7.5 [-3.6, 18.7]; 33-96: +4.5 | +3.1 +5.4 -4.0 +18.0 +15.1 | **+36.3** [0.5, 72.1] weak | **14.9** and 47.2 | - |
| CIFAR-10 | ClusterFedAvg | 30 % | -7.7 [-20.9, 5.6] | -18.1 +5.0 -8.9 +1.5 -17.8 | +17.1 [-4.6, 38.9] | **2.3** and **12.8** | - |
| CIFAR-10 | ClusterFedAvg | 20 % | **+10.8** [2.5, 19.0] weak | +18.3 +7.9 +2.7 +16.9 +8.0 | **+49.1** [36.6, 61.7] strong | **5.9** and 34.8 | yes |
| CIFAR-10 | ClusterFedAvg | 10 % | **+13.0** [1.7, 24.2] weak | +8.0 +14.2 +3.2 +27.3 +12.2 | **+44.3** [19.0, 69.5] strong | 16.1 and 47.2 | yes |
| Fashion-MNIST | HeteroFL | 30 % | smallest -2.0 [-11.2, 7.3]; largest -1.9 [-11.1, 7.3] | - +1.3 -5.1 +9.6 -8.7 | smallest +9.5 [-0.1, 19.0]; largest **+9.6** [0.2, 19.0] weak | **3.5** and **11.4** | - |
| Fashion-MNIST | HeteroFL | 20 % | **+39.1** [19.3, 58.9] strong | +63.6 +39.6 +27.5 +42.2 +22.6 | **+60.3** [38.2, 82.4] strong | **5.0** and 54.3 | yes |
| Fashion-MNIST | HeteroFL | 10 % | **+48.8** [29.0, 68.5] strong | +63.8 +31.5 +35.0 +66.1 +47.5 | **+71.0** [45.3, 96.7] strong | **12.8** and 71.7 | yes |
| Fashion-MNIST | FedRolex | 30 % | **-19.8** [-28.3, -11.3] strong; 33-96: **-16.9** | -24.8 -17.0 -21.7 -9.2 -26.1 | +5.0 [-4.3, 14.2] | **4.7** and **11.4** | no |
| Fashion-MNIST | FedRolex | 20 % | **+21.5** [2.7, 40.3] weak; 33-96: **+21.1** | +45.7 +19.6 +12.5 +23.9 +5.8 | **+55.5** [34.5, 76.4] strong | **6.2** and 54.3 | yes |
| Fashion-MNIST | FedRolex | 10 % | **+33.7** [19.1, 48.3] strong; 33-96: **+29.5** | +48.1 +31.5 +17.1 +41.2 +30.6 | **+67.5** [48.6, 86.3] strong | **11.5** and 71.7 | yes |
| Fashion-MNIST | ClusterFedAvg | 30 % | smallest -3.8 [-14.4, 6.8]; largest -3.7 [-14.4, 7.0] | -6.7 - -12.7 +7.8 -9.6 | smallest +9.2 [-0.5, 18.9]; largest +9.4 [-0.5, 19.3] | **3.3** and **11.4** | - |
| Fashion-MNIST | ClusterFedAvg | 20 % | **+33.0** [13.5, 52.4] strong | +59.0 +32.2 +22.6 +32.0 +19.0 | **+54.4** [34.4, 74.4] strong | **9.4** and 54.3 | yes |
| Fashion-MNIST | ClusterFedAvg | 10 % | **+37.1** [25.7, 48.5] strong | +46.4 +36.0 +27.4 +46.7 +29.1 | **+57.5** [49.3, 65.7] strong | 22.7 and 71.7 | yes |

**Seeds with at least 20 points of damage** (limit from IDS)

| | CIFAR-10, 10 % | CIFAR-10, 20 % | CIFAR-10, 30 % | Fashion-MNIST, 10 % | Fashion-MNIST, 20 % | Fashion-MNIST, 30 % |
|---|---:|---:|---:|---:|---:|---:|
| HS FedAvg | 0 of 5 | 2 of 5 | 5 of 5 | 0 of 5 | 4 of 5 | 5 of 5 |
| HSM HeteroFL | 3 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| HSM FedRolex | 1 of 5 | 2 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| HSM ClusterFedAvg | 1 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |

| Sign flip 10 and 20 %, seeds of ten (both datasets) with at least | 10 %: 10 points | 10 %: 15 points | 10 %: 20 points | 10 %: 25 points | 20 %: 10 points | 20 %: 15 points | 20 %: 20 points | 20 %: 25 points |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HS FedAvg | 3 | 2 | 0 | 0 | 9 | 8 | 6 | 5 |
| HSM HeteroFL | 10 | 9 | 8 | 8 | 10 | 10 | 10 | 10 |
| HSM FedRolex | 9 | 7 | 6 | 5 | 10 | 10 | 7 | 7 |
| HSM ClusterFedAvg | 10 | 9 | 6 | 6 | 10 | 10 | 10 | 10 |

- **With IID data, a few attackers do little.** At 10 % every method loses 0.4 to 3.1 points, at 30 % 2.4 to 15.2.
- **With non-IID data and one size (HS)**, 10 % has no clear effect (+6.2 [-1.5, 13.9] and +7.9 [-1.5, 17.4]). 20 % costs 18.6 and 25.4, 30 % costs 40.6 and 68.2 and leaves **12.8** and **11.4**.
- **With both (HSM)**, 10 % already costs ClusterFedAvg 19.2 and 45.1 points and leaves 16.1 (Small **13.8**, Medium 24.6, Large **9.9**) and 22.7 (Small 15.3, Medium 46.0, Large **6.7**). HeteroFL and FedRolex are below 15 % on both datasets.
- **More attackers, more damage:** with sign flip in 78 of 78 finished method-seed pairs the damage rises at both steps, with random flip in 79 of 80 (count added after the first run).
- **Three attacker shares cannot show whether there is a threshold** (wording of the owner). For FedAvg in HS both steps are clear: from 10 to 20 % (+12.4 and +17.5, both strong) and from 20 to 30 % (+22.0 moderate and +42.8 strong). Not clear is only whether the second step is larger than the first (+9.6 [-9.6, 28.9] and +25.3 [-4.1, 54.8], the second above zero in all five seeds). Of all 30 complete comparisons of the two steps 13 are clear (11 on both scales), luck gives 1.3. Eleven of the 12 upward ones are with IID data and small (0.9 to 3.9 points). In HSM the curve is flat where the scores are near the bottom. There it says nothing about further harm.
- **At 30 % HSM minus HS says nothing about which arm is more vulnerable.** Both arms are near the bottom.
- **At 20 % ClusterFedAvg loses at least 20 points in 10 of 10 dataset-seed pairs, FedAvg in 6 of 10** (IDS: 10 and 3). This contrast depends on the limit: with 10 points it is 10 and 9. At 10 % attackers it is clearer: 6 and 0.

## Is the effect at 10 % on Fashion-MNIST carried by all seeds and sizes?

**Yes on Fashion-MNIST, for all three methods. No on CIFAR-10.** Defined before the run: all 15 seed-size differences above zero and a clear result in every size.

| Dataset | Method | Size | HSM minus HS, seeds 42, 211, 307, 509, 701 | Points | % of the clean score | Under attack, HSM | Under attack, HS |
|---|---|---|---|---|---|---|---|
| Fashion-MNIST | HeteroFL | Small | +57.0 +11.3 +19.9 +57.2 +39.2 | **+36.9** [10.8, 63.0] weak | **+61.4** [23.8, 98.9] strong | 18.7: **11.2** 48.8 23.0 **4.9** **5.9** | 70.2: 79.1 76.8 60.7 73.1 61.4 |
| Fashion-MNIST | HeteroFL | Medium | +63.2 +35.7 +31.3 +73.3 +61.9 | **+53.1** [30.2, 76.0] strong | **+72.6** [45.3, 100.0] strong | **12.5**: **7.7** 33.1 **12.8** **4.2** **4.9** | 71.6: 82.9 74.7 56.8 78.1 65.4 |
| Fashion-MNIST | HeteroFL | Large | +71.0 +47.7 +53.8 +67.8 +41.4 | **+56.4** [40.5, 72.2] strong | **+79.0** [65.1, 93.0] strong | **7.1**: **5.9** **12.1** **7.2** **6.7** **3.8** | 73.4: 84.5 74.8 63.6 81.3 62.9 |
| Fashion-MNIST | FedRolex | Small | +28.1 +14.2 +1.7 +22.5 +19.1 | **+17.1** [4.7, 29.5] weak | **+63.8** [46.7, 80.9] strong | **8.7**: **7.8** **11.6** **9.6** **8.7** **5.7** | 70.2: 79.1 76.8 60.7 73.1 61.4 |
| Fashion-MNIST | FedRolex | Medium | +48.1 +33.0 +15.6 +48.6 +37.0 | **+36.5** [19.7, 53.2] strong | **+70.5** [48.9, 92.1] strong | **10.6**: **7.9** 15.1 **14.4** **10.1** **5.3** | 71.6: 82.9 74.7 56.8 78.1 65.4 |
| Fashion-MNIST | FedRolex | Large | +68.1 +47.4 +33.9 +52.5 +35.8 | **+47.5** [30.3, 64.7] strong | **+68.1** [49.7, 86.5] strong | 15.2: **9.6** 16.3 24.5 20.3 **5.5** | 73.4: 84.5 74.8 63.6 81.3 62.9 |
| Fashion-MNIST | ClusterFedAvg | Small | +52.7 +46.4 +4.5 +54.7 +43.2 | **+40.3** [14.8, 65.8] strong | **+65.4** [34.4, 96.3] strong | 15.3: 16.6 **14.1** 28.4 **9.0** **8.5** | 70.2: 79.1 76.8 60.7 73.1 61.4 |
| Fashion-MNIST | ClusterFedAvg | Medium | +17.7 +10.1 +29.3 +20.1 +11.4 | **+17.7** [8.1, 27.3] strong | **+28.1** [4.1, 52.1] weak | 46.0: 55.0 58.8 **5.3** 54.2 56.8 | 71.6: 82.9 74.7 56.8 78.1 65.4 |
| Fashion-MNIST | ClusterFedAvg | Large | +68.8 +51.4 +48.6 +65.4 +32.6 | **+53.3** [35.4, 71.3] strong | **+79.1** [67.0, 91.3] strong | **6.7**: **5.9** **8.9** **6.2** **8.5** **4.3** | 73.4: 84.5 74.8 63.6 81.3 62.9 |
| CIFAR-10 | HeteroFL | Small | +8.9 +5.1 -11.6 +17.3 +19.8 | +7.9 [-7.6, 23.4] | +33.8 [-5.5, 73.2] | **14.9**: 18.6 23.4 18.0 **7.4** **7.2** | 39.7: 45.1 45.5 30.6 39.9 37.4 |
| CIFAR-10 | HeteroFL | Medium | +10.6 +10.4 +3.4 +28.9 +39.9 | +18.6 [-0.2, 37.5] | **+50.5** [9.7, 91.4] weak | 16.7: 21.8 35.9 15.7 **5.0** **5.4** | 49.6: 49.8 55.2 39.1 50.1 54.1 |
| CIFAR-10 | HeteroFL | Large | +35.1 +22.2 +13.1 +36.1 +26.7 | **+26.6** [14.8, 38.5] strong | **+66.0** [33.1, 99.0] strong | **11.7**: **3.6** 28.2 20.1 **2.9** **3.7** | 52.4: 52.5 60.1 40.4 53.7 55.3 |
| CIFAR-10 | FedRolex | Small | -1.2 -2.1 -11.0 +4.9 +2.6 | -1.4 [-8.9, 6.2] | +25.7 [-3.6, 55.0] | **8.5**: **12.4** **10.7** **9.0** **5.9** **4.8** | 39.7: 45.1 45.5 30.6 39.9 37.4 |
| CIFAR-10 | FedRolex | Medium | +4.0 +3.8 -5.6 +19.0 +21.8 | +8.6 [-5.7, 22.9] | +41.5 [-1.6, 84.5] | **14.2**: 15.3 24.8 19.7 **6.2** **5.1** | 49.6: 49.8 55.2 39.1 50.1 54.1 |
| CIFAR-10 | FedRolex | Large | +6.5 +14.5 +4.7 +30.1 +20.8 | **+15.3** [2.3, 28.3] weak | **+41.8** [5.5, 78.1] weak | 21.9: 26.8 35.2 30.8 **10.3** **6.6** | 52.4: 52.5 60.1 40.4 53.7 55.3 |
| CIFAR-10 | ClusterFedAvg | Small | +5.8 +14.5 -15.5 +21.0 +13.5 | +7.9 [-9.7, 25.4] | +36.6 [-13.9, 87.1] | **13.8**: 26.2 **9.3** 20.5 **4.3** **8.5** | 39.7: 45.1 45.5 30.6 39.9 37.4 |
| CIFAR-10 | ClusterFedAvg | Medium | -2.8 +6.9 +12.0 +26.5 +5.6 | +9.7 [-3.8, 23.1] | +31.1 [-6.5, 68.8] | 24.6: 35.0 35.3 **3.1** **11.2** 38.7 | 49.6: 49.8 55.2 39.1 50.1 54.1 |
| CIFAR-10 | ClusterFedAvg | Large | +20.9 +21.1 +13.1 +34.5 +17.5 | **+21.4** [11.5, 31.3] strong | **+65.1** [38.7, 91.5] strong | **9.9**: **4.7** 18.9 17.8 **3.9** **4.3** | 52.4: 52.5 60.1 40.4 53.7 55.3 |

| Sign flip 10 % | Fashion-MNIST: above zero | Clear sizes, points | Clear sizes, % | CIFAR-10: above zero | Clear sizes, points | Clear sizes, % |
|---|---:|---:|---:|---:|---:|---:|
| HeteroFL | 15 of 15 | 3 of 3 | 3 of 3 | 14 of 15 | 1 of 3 | 2 of 3 |
| FedRolex | 15 of 15 | 3 of 3 | 3 of 3 | 11 of 15 | 1 of 3 | 1 of 3 |
| ClusterFedAvg | 15 of 15 | 3 of 3 | 3 of 3 | 13 of 15 | 1 of 3 | 1 of 3 |

- Without any one size the Fashion-MNIST result stays strong. ClusterFedAvg: +35.5 without Small, +46.8 without Medium, +29.0 without Large.
- **Carried by all does not mean equal for all.** ClusterFedAvg: Medium loses 17.7 points more than FedAvg, Large 53.3. In all five seeds the best and the worst size differ by at least 20 points (23.1 to 52.6), so the mean of 22.7 describes no size: Small 15.3, Medium 46.0, Large **6.7**. In four seeds Medium is spared (54.2 to 58.8). In seed 307 it falls to **5.3** and Small keeps 28.4.
- **Seed 307 is the weakest.** The smallest differences are there: ClusterFedAvg Small +4.5, FedRolex Small +1.7. FedAvg itself lost 19.5 points in that seed. For HeteroFL the smallest is Small in seed 211 (+11.3).
- **Ranges over the seeds (exploratory, added by the owner).** Damage at 10 %: on Fashion-MNIST FedAvg lost 0.5 to 19.5 points and ClusterFedAvg 39.2 to 48.4, so the ranges do not overlap. On CIFAR-10 they do: 1.7 to 16.6 and 14.1 to 30.9.
- **The gap without attack** (rule 3): ClusterFedAvg starts 11.9 points lower on Fashion-MNIST, a quarter of the final gap of 49.0. On CIFAR-10 it starts 18.2 lower, more than half of 31.1.
- On CIFAR-10 only Large is clear for every method. The mean is weak for ClusterFedAvg (+13.0 [1.7, 24.2]) and HeteroFL (+17.7 [3.8, 31.7]) and not clear for FedRolex.
- **Label:** registered secondary (10 % sign flip, HSM minus HS). The per-size check is exploratory.
- **IDS:** different at 10 % (no clear direction on either dataset). Same direction at 20 % for ClusterFedAvg.

**Safe:** "On Fashion-MNIST with non-IID data and 10 % sign-flipping clients, HeteroFL, FedRolex and ClusterFedAvg each lost more macro-F1 than FedAvg of the same size, in every seed and for every size. ClusterFedAvg fell by 45.1 points to 22.7 % (Small 15.3, Medium 46.0, Large 6.7), FedAvg by 7.9 points to 71.7 %. ClusterFedAvg was already 11.9 points lower without attack."

**Do not write:** "Heterogeneity lowers the poisoning threshold to 10 %." Three shares cannot show a threshold, CIFAR-10 does not show the effect in all sizes, and IDS shows no clear direction at 10 %. Also not: "At 30 % mixed sizes make no difference."

**Place (agreed with the owner):** one sentence and `fig_c5_images.png` in the main text, beside message 3. Tables in the appendix.

## Random flip at 10, 20 and 30 %

| Dataset | Condition, method | 10 % | 20 % | 30 % |
|---|---|---|---|---|
| CIFAR-10 | HOM FedAvg | 1.7 (2 %), leaves 77.2<br>1.6 1.3 1.5 1.8 2.1 | 5.1 (7 %), leaves 73.7<br>4.9 5.0 5.2 5.2 5.3 | 10.6 (14 %), leaves 68.3<br>9.8 10.8 10.3 10.6 11.4 |
| CIFAR-10 | HM HeteroFL | 2.1 (3 %), leaves 73.2<br>2.2 1.4 2.0 2.7 2.0 | 5.4 (7 %), leaves 69.8<br>5.8 5.0 5.1 6.2 5.1 | 9.8 (13 %), leaves 65.5<br>11.3 9.0 8.3 10.3 10.0 |
| CIFAR-10 | HM FedRolex | 2.5 (5 %), leaves 54.2<br>2.7 2.3 2.4 2.5 2.7 | 5.8 (11 %), leaves 50.9<br>5.8 6.2 5.8 5.4 5.9 | 9.4 (18 %), leaves 47.3<br>9.3 9.5 9.3 9.9 9.1 |
| CIFAR-10 | HM ClusterFedAvg | 2.3 (3 %), leaves 74.9<br>1.9 2.8 2.2 1.3 3.1 | 5.9 (8 %), leaves 71.3<br>5.7 6.5 5.8 5.9 5.7 | 11.8 (15 %), leaves 65.4<br>11.2 12.8 10.9 12.0 12.1 |
| CIFAR-10 | HS FedAvg | 7.3 (14 %), leaves 46.1<br>6.7 5.9 11.8 6.0 6.1 | 12.3 (23 %), leaves 41.1<br>10.8 10.2 15.6 11.6 13.6 | 18.4 (35 %), leaves 35.0<br>12.0 17.6 22.0 19.4 21.1 |
| CIFAR-10 | HSM HeteroFL | 5.6 (15 %), leaves 32.8<br>5.9 5.4 9.2 4.5 3.0 | 10.1 (26 %), leaves 28.3<br>10.2 9.7 10.4 9.4 10.8 | 15.0 (40 %), leaves 23.4<br>9.8 17.0 15.4 15.6 17.1 |
| CIFAR-10 | HSM FedRolex | 3.7 (12 %), leaves 24.8<br>4.5 1.5 8.0 2.8 2.0 | 6.7 (23 %), leaves 21.8<br>8.4 4.0 10.2 7.9 3.2 | 10.6 (35 %), leaves 18.0<br>9.8 9.5 13.6 11.2 8.7 |
| CIFAR-10 | HSM ClusterFedAvg | 4.4 (13 %), leaves 30.8<br>4.0 1.3 8.2 6.6 2.0 | 9.1 (25 %), leaves 26.2<br>7.7 7.4 10.0 11.6 8.8 | 13.1 (38 %), leaves 22.1<br>8.9 12.2 14.2 17.2 13.3 |
| Fashion-MNIST | HOM FedAvg | 0.8 (1 %), leaves 91.4<br>1.0 1.0 0.7 0.5 0.7 | 4.7 (5 %), leaves 87.5<br>4.9 4.9 4.6 4.4 4.7 | 12.0 (13 %), leaves 80.2<br>11.1 12.1 12.3 11.6 12.6 |
| Fashion-MNIST | HM HeteroFL | 1.2 (1 %), leaves 89.6<br>1.2 1.3 1.0 0.9 1.4 | 3.4 (4 %), leaves 87.4<br>3.3 3.7 3.1 2.9 3.9 | 5.6 (6 %), leaves 85.2<br>5.6 6.5 5.1 5.2 5.4 |
| Fashion-MNIST | HM FedRolex | 3.5 (5 %), leaves 75.6<br>2.7 3.7 3.7 3.4 3.8 | 8.0 (11 %), leaves 71.1<br>7.1 8.1 8.4 7.3 9.0 | 14.1 (19 %), leaves 65.0<br>13.1 15.0 14.2 13.5 14.7 |
| Fashion-MNIST | HM ClusterFedAvg | 1.2 (1 %), leaves 90.4<br>1.2 1.2 1.2 1.1 1.4 | 5.2 (6 %), leaves 86.4<br>5.1 4.9 5.8 5.3 4.9 | 12.7 (14 %), leaves 79.0<br>13.2 12.0 13.8 11.8 12.7 |
| Fashion-MNIST | HS FedAvg | 3.3 (4 %), leaves 76.4<br>3.0 1.4 7.7 2.8 1.4 | 7.6 (10 %), leaves 72.0<br>6.4 5.4 12.0 8.4 5.9 | 15.6 (20 %), leaves 64.0<br>7.9 14.0 22.5 15.2 18.6 |
| Fashion-MNIST | HSM HeteroFL | 5.8 (8 %), leaves 63.8<br>4.5 2.5 14.6 6.2 1.0 | 12.5 (18 %), leaves 57.0<br>8.7 10.2 20.1 12.5 11.1 | 20.8 (30 %), leaves 48.7<br>14.9 19.6 30.2 22.0 17.3 |
| Fashion-MNIST | HSM FedRolex | 4.2 (8 %), leaves 48.9<br>4.3 2.7 9.3 4.4 0.3 | 8.7 (17 %), leaves 44.4<br>8.6 4.4 14.9 11.4 4.3 | 17.5 (34 %), leaves 35.6<br>14.5 15.9 23.4 20.1 13.7 |
| Fashion-MNIST | HSM ClusterFedAvg | 5.5 (8 %), leaves 62.3<br>4.8 3.2 9.3 6.8 3.3 | 11.8 (18 %), leaves 55.9<br>7.3 12.2 14.5 15.6 9.4 | 20.7 (31 %), leaves 47.0<br>12.9 22.0 22.8 25.8 20.1 |

**Every size**

| Dataset | Condition, method | Small: 10 % | Small: 20 % | Small: 30 % | Medium: 10 % | Medium: 20 % | Medium: 30 % | Large: 10 % | Large: 20 % | Large: 30 % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CIFAR-10 | HOM FedAvg | 2 (3 %), 69.2 | 6 (8 %), 65.5 | 12 (16 %), 59.6 | 2 (2 %), 78.3 | 5 (7 %), 74.7 | 11 (13 %), 69.4 | 1 (1 %), 84.1 | 4 (5 %), 81.0 | 9 (11 %), 75.9 |
| CIFAR-10 | HM HeteroFL | 2 (3 %), 65.2 | 6 (9 %), 61.5 | 10 (15 %), 57.4 | 2 (3 %), 73.6 | 6 (8 %), 70.3 | 10 (13 %), 66.2 | 2 (2 %), 80.9 | 5 (6 %), 77.8 | 10 (12 %), 73.1 |
| CIFAR-10 | HM FedRolex | 2 (7 %), 30.1 | 5 (14 %), 27.8 | 7 (21 %), 25.5 | 4 (6 %), 53.7 | 8 (15 %), 49.1 | 12 (22 %), 45.0 | 2 (2 %), 78.8 | 5 (6 %), 75.9 | 9 (11 %), 71.6 |
| CIFAR-10 | HM ClusterFedAvg | 2 (3 %), 68.0 | 7 (10 %), 63.6 | 12 (17 %), 58.6 | 2 (3 %), 75.9 | 6 (7 %), 72.5 | 12 (16 %), 66.0 | 2 (3 %), 80.9 | 5 (6 %), 77.7 | 11 (14 %), 71.6 |
| CIFAR-10 | HS FedAvg | 7 (15 %), 40.5 | 13 (28 %), 34.4 | 19 (40 %), 28.7 | 8 (15 %), 47.1 | 13 (23 %), 42.4 | 19 (35 %), 36.0 | 7 (12 %), 50.8 | 11 (19 %), 46.5 | 17 (30 %), 40.3 |
| CIFAR-10 | HSM HeteroFL | 5 (15 %), 25.9 | 9 (28 %), 21.8 | 13 (41 %), 17.9 | 6 (15 %), 35.0 | 11 (28 %), 29.8 | 14 (35 %), 26.8 | 6 (14 %), 37.4 | 10 (24 %), 33.1 | 18 (43 %), 25.5 |
| CIFAR-10 | HSM FedRolex | 2 (11 %), **13.1** | 3 (22 %), **11.5** | 4 (27 %), **10.8** | 4 (14 %), 24.4 | 7 (25 %), 21.4 | 10 (36 %), 18.1 | 5 (12 %), 37.0 | 10 (22 %), 32.7 | 17 (41 %), 25.1 |
| CIFAR-10 | HSM ClusterFedAvg | 4 (14 %), 25.5 | 7 (25 %), 22.2 | 12 (43 %), 17.0 | 6 (16 %), 33.9 | 11 (28 %), 28.7 | 13 (33 %), 26.9 | 3 (8 %), 33.2 | 9 (23 %), 27.5 | 14 (39 %), 22.4 |
| Fashion-MNIST | HOM FedAvg | 1 (1 %), 89.4 | 6 (6 %), 84.9 | 14 (16 %), 76.3 | 1 (1 %), 91.8 | 5 (5 %), 87.8 | 11 (12 %), 80.9 | 1 (1 %), 92.8 | 4 (4 %), 89.8 | 10 (11 %), 83.4 |
| Fashion-MNIST | HM HeteroFL | 1 (2 %), 87.0 | 5 (5 %), 83.7 | 7 (8 %), 81.4 | 1 (1 %), 90.0 | 3 (3 %), 88.5 | 5 (5 %), 86.2 | 1 (1 %), 91.8 | 3 (3 %), 90.0 | 5 (5 %), 88.0 |
| Fashion-MNIST | HM FedRolex | 5 (8 %), 58.3 | 10 (16 %), 52.6 | 17 (26 %), 46.4 | 4 (5 %), 77.9 | 10 (13 %), 71.9 | 19 (23 %), 63.8 | 1 (1 %), 90.7 | 3 (3 %), 88.7 | 7 (8 %), 84.7 |
| Fashion-MNIST | HM ClusterFedAvg | 2 (2 %), 88.8 | 6 (7 %), 84.0 | 16 (17 %), 74.7 | 1 (1 %), 90.8 | 5 (5 %), 87.1 | 12 (13 %), 80.1 | 1 (1 %), 91.7 | 4 (5 %), 88.3 | 11 (12 %), 82.0 |
| Fashion-MNIST | HS FedAvg | 3 (4 %), 73.2 | 7 (8 %), 69.9 | 15 (20 %), 61.1 | 3 (4 %), 77.0 | 9 (11 %), 71.1 | 15 (19 %), 65.2 | 3 (4 %), 79.0 | 7 (9 %), 75.2 | 17 (21 %), 65.8 |
| Fashion-MNIST | HSM HeteroFL | 8 (13 %), 53.4 | 14 (23 %), 47.9 | 19 (30 %), 43.3 | 4 (6 %), 69.9 | 14 (19 %), 60.6 | 19 (26 %), 54.8 | 5 (6 %), 68.0 | 10 (14 %), 62.6 | 25 (34 %), 48.1 |
| Fashion-MNIST | HSM FedRolex | 4 (11 %), 28.4 | 7 (21 %), 25.2 | 12 (36 %), 20.4 | 4 (7 %), 51.4 | 10 (18 %), 45.7 | 19 (35 %), 36.3 | 5 (7 %), 66.8 | 10 (13 %), 62.3 | 22 (30 %), 50.1 |
| Fashion-MNIST | HSM ClusterFedAvg | 6 (10 %), 55.7 | 12 (20 %), 49.4 | 20 (33 %), 42.0 | 5 (7 %), 67.7 | 13 (18 %), 59.3 | 19 (27 %), 53.2 | 6 (8 %), 63.5 | 10 (15 %), 59.1 | 23 (34 %), 45.9 |

**Steps**

| Dataset | Condition, method | Scale | 10 to 20 % | 20 to 30 % | Jump |
|---|---|---|---|---|---|
| CIFAR-10 | HOM FedAvg | points | **+3.5** [3.2, 3.8] strong | **+5.5** [4.8, 6.1] strong | **+2.0** [1.3, 2.7] strong |
| CIFAR-10 | HOM FedAvg | % | **+4.4** [4.0, 4.8] strong | **+7.0** [6.2, 7.8] strong | **+2.6** [1.6, 3.5] strong |
| CIFAR-10 | HM HeteroFL | points | **+3.4** [3.0, 3.7] strong | **+4.3** [3.2, 5.4] strong | +0.9 [-0.2, 2.0] |
| CIFAR-10 | HM HeteroFL | % | **+4.5** [4.1, 5.0] strong | **+5.7** [4.3, 7.2] strong | +1.2 [-0.2, 2.6] |
| CIFAR-10 | HM FedRolex | points | **+3.3** [2.8, 3.8] strong | **+3.6** [3.0, 4.2] strong | +0.3 [-0.7, 1.3] |
| CIFAR-10 | HM FedRolex | % | **+6.3** [5.2, 7.3] strong | **+6.6** [5.1, 8.1] strong | +0.3 [-2.0, 2.7] |
| CIFAR-10 | HM ClusterFedAvg | points | **+3.7** [2.8, 4.6] strong | **+5.9** [5.1, 6.6] strong | **+2.2** [0.9, 3.4] strong |
| CIFAR-10 | HM ClusterFedAvg | % | **+4.8** [3.6, 6.0] strong | **+7.6** [6.7, 8.5] strong | **+2.7** [1.0, 4.5] strong |
| CIFAR-10 | HS FedAvg | points | **+5.1** [3.2, 6.9] strong | **+6.1** [2.6, 9.6] strong | +1.0 [-2.1, 4.1] |
| CIFAR-10 | HS FedAvg | % | **+9.7** [6.0, 13.4] strong | **+11.6** [4.9, 18.3] strong | +1.9 [-3.6, 7.3] |
| CIFAR-10 | HSM HeteroFL | points | **+4.5** [1.6, 7.4] strong | +4.9 [1.1, 8.7] | +0.3 [-4.0, 4.7] |
| CIFAR-10 | HSM HeteroFL | % | **+11.7** [3.8, 19.6] moderate | +13.2 [3.1, 23.4] | +1.6 [-8.7, 11.9] |
| CIFAR-10 | HSM FedRolex | points | **+3.0** [1.1, 4.9] strong | **+3.8** [1.7, 5.9] strong | +0.8 [-2.8, 4.4] |
| CIFAR-10 | HSM FedRolex | % | **+10.4** [5.2, 15.5] strong | **+12.0** [3.7, 20.3] moderate | +1.6 [-11.2, 14.4] |
| CIFAR-10 | HSM ClusterFedAvg | points | **+4.7** [2.2, 7.2] strong | **+4.0** [2.0, 6.1] strong | -0.6 [-3.2, 1.9] |
| CIFAR-10 | HSM ClusterFedAvg | % | **+12.7** [4.1, 21.2] strong | **+12.8** [6.1, 19.4] strong | +0.1 [-9.5, 9.8] |
| Fashion-MNIST | HOM FedAvg | points | **+3.9** [3.8, 4.0] strong | **+7.3** [6.5, 8.1] strong | **+3.4** [2.6, 4.2] strong |
| Fashion-MNIST | HOM FedAvg | % | **+4.2** [4.2, 4.3] strong | **+7.9** [7.0, 8.8] strong | **+3.7** [2.8, 4.5] strong |
| Fashion-MNIST | HM HeteroFL | points | **+2.2** [1.9, 2.5] strong | **+2.2** [1.7, 2.7] strong | -0.0 [-0.6, 0.6] |
| Fashion-MNIST | HM HeteroFL | % | **+2.4** [2.1, 2.8] strong | **+2.4** [1.9, 3.0] strong | -0.0 [-0.7, 0.6] |
| Fashion-MNIST | HM FedRolex | points | **+4.5** [3.9, 5.1] strong | **+6.1** [5.6, 6.7] strong | **+1.6** [0.7, 2.5] strong |
| Fashion-MNIST | HM FedRolex | % | **+6.1** [5.4, 6.8] strong | **+8.1** [7.5, 8.6] strong | **+1.9** [0.9, 3.0] strong |
| Fashion-MNIST | HM ClusterFedAvg | points | **+4.0** [3.5, 4.5] strong | **+7.5** [6.6, 8.4] strong | **+3.5** [2.6, 4.5] strong |
| Fashion-MNIST | HM ClusterFedAvg | % | **+4.3** [3.8, 4.9] strong | **+8.2** [7.2, 9.1] strong | **+3.8** [2.8, 4.9] strong |
| Fashion-MNIST | HS FedAvg | points | **+4.4** [3.4, 5.3] strong | **+8.0** [2.7, 13.3] moderate | +3.7 [-1.3, 8.6] |
| Fashion-MNIST | HS FedAvg | % | **+5.5** [4.1, 6.9] strong | **+10.2** [3.0, 17.5] moderate | +4.8 [-1.9, 11.4] |
| Fashion-MNIST | HSM HeteroFL | points | **+6.8** [4.0, 9.6] strong | **+8.3** [5.9, 10.7] strong | +1.5 [-2.5, 5.5] |
| Fashion-MNIST | HSM HeteroFL | % | **+9.9** [4.9, 15.0] strong | **+11.8** [8.8, 14.8] strong | +1.8 [-3.9, 7.6] |
| Fashion-MNIST | HSM FedRolex | points | **+4.5** [2.1, 7.0] strong | **+8.8** [6.3, 11.3] strong | +4.3 [-0.0, 8.5] |
| Fashion-MNIST | HSM FedRolex | % | **+9.0** [5.8, 12.2] strong | **+16.5** [10.6, 22.3] strong | +7.4 [-0.1, 14.9] |
| Fashion-MNIST | HSM ClusterFedAvg | points | **+6.3** [3.0, 9.7] strong | **+8.9** [6.3, 11.5] strong | **+2.6** [0.8, 4.4] moderate |
| Fashion-MNIST | HSM ClusterFedAvg | % | **+9.5** [4.8, 14.3] strong | **+13.5** [8.5, 18.6] strong | +4.0 [-0.2, 8.2] |

**HSM minus HS**

| Dataset | Method | Share | Points (main) | Seeds 42, 211, 307, 509, 701 | % of the clean score | Under attack: HSM and HS | Claim |
|---|---|---|---|---|---|---:|---|
| CIFAR-10 | HeteroFL | 30 % | **-3.5** [-6.2, -0.7] weak | -2.2 -0.7 -6.6 -3.8 -4.0 | **+4.5** [0.7, 8.4] weak | 23.4 and 35.0 | no |
| CIFAR-10 | HeteroFL | 20 % | -2.2 [-4.6, 0.1] | -0.7 -0.5 -5.2 -2.1 -2.7 | +2.9 [-1.1, 6.8] | 28.3 and 41.1 | - |
| CIFAR-10 | HeteroFL | 10 % | **-1.7** [-3.2, -0.2] weak | -0.8 -0.4 -2.7 -1.5 -3.2 | +0.9 [-2.9, 4.8] | 32.8 and 46.1 | no |
| CIFAR-10 | FedRolex | 30 % | **-7.9** [-12.4, -3.4] strong; 33-96: **-7.5** | -2.2 -8.2 -8.4 -8.2 -12.4 | -0.4 [-10.2, 9.5] | 18.0 and 35.0 | no |
| CIFAR-10 | FedRolex | 20 % | **-5.6** [-9.4, -1.9] moderate; 33-96: **-5.5** | -2.5 -6.2 -5.4 -3.7 -10.3 | -0.7 [-11.9, 10.4] | 21.8 and 41.1 | no |
| CIFAR-10 | FedRolex | 10 % | **-3.5** [-4.7, -2.4] strong; 33-96: **-2.6** | -2.1 -4.4 -3.8 -3.2 -4.2 | -1.4 [-6.7, 4.0] | 24.8 and 46.1 | no |
| CIFAR-10 | ClusterFedAvg | 30 % | **-5.3** [-8.5, -2.1] strong | -3.1 -5.4 -7.8 -2.3 -7.8 | +3.0 [-0.1, 6.1] | 22.1 and 35.0 | no |
| CIFAR-10 | ClusterFedAvg | 20 % | -3.2 [-5.9, -0.6] | -3.2 -2.8 -5.6 +0.0 -4.7 | +1.8 [-2.2, 5.7] | 26.2 and 41.1 | - |
| CIFAR-10 | ClusterFedAvg | 10 % | -2.9 [-5.4, -0.3] | -2.7 -4.5 -3.6 +0.6 -4.1 | -1.1 [-8.0, 5.7] | 30.8 and 46.1 | - |
| Fashion-MNIST | HeteroFL | 30 % | +5.2 [0.6, 9.8] | +7.1 +5.6 +7.8 +6.8 -1.3 | **+10.3** [4.7, 15.9] strong | 48.7 and 64.0 | - |
| Fashion-MNIST | HeteroFL | 20 % | **+4.9** [2.3, 7.5] strong | +2.4 +4.8 +8.1 +4.1 +5.2 | **+8.8** [4.1, 13.4] strong | 57.0 and 72.0 | yes |
| Fashion-MNIST | HeteroFL | 10 % | +2.5 [-1.0, 6.0] | +1.5 +1.0 +6.9 +3.3 -0.3 | +4.3 [-1.4, 10.0] | 63.8 and 76.4 | - |
| Fashion-MNIST | FedRolex | 30 % | +1.9 [-3.6, 7.4]; 33-96: +1.6 | +6.6 +1.9 +1.0 +4.9 -4.9 | **+13.9** [7.5, 20.3] strong | 35.6 and 64.0 | - |
| Fashion-MNIST | FedRolex | 20 % | +1.1 [-1.6, 3.9]; 33-96: **+1.6** | +2.3 -1.0 +2.9 +3.0 -1.6 | **+7.7** [2.4, 13.0] moderate | 44.4 and 72.0 | - |
| Fashion-MNIST | FedRolex | 10 % | +1.0 [-0.4, 2.4]; 33-96: **+1.1** | +1.4 +1.3 +1.6 +1.6 -1.0 | +4.2 [0.4, 7.9] | 48.9 and 76.4 | - |
| Fashion-MNIST | ClusterFedAvg | 30 % | +5.1 [-0.3, 10.5] | +5.0 +8.0 +0.4 +10.6 +1.4 | **+11.4** [6.5, 16.4] strong | 47.0 and 64.0 | - |
| Fashion-MNIST | ClusterFedAvg | 20 % | **+4.2** [0.8, 7.6] weak | +1.0 +6.8 +2.5 +7.2 +3.6 | **+8.2** [3.7, 12.6] strong | 55.9 and 72.0 | yes |
| Fashion-MNIST | ClusterFedAvg | 10 % | **+2.2** [1.0, 3.4] strong | +1.8 +1.8 +1.6 +4.0 +1.9 | **+4.1** [2.4, 5.8] strong | 62.3 and 76.4 | yes |

- Random flip grows more evenly. No mean falls below 15 %. HSM minus HS carries a claim in three of 18 places, all on Fashion-MNIST: HeteroFL at 20 % (+4.9 strong), ClusterFedAvg at 20 % (+4.2 weak) and at 10 % (+2.2 strong). On CIFAR-10 all six clear results say "less" and none passes the two scales.

## Against the first reading (sections 1 to 3)

- Message 3 at 10 %: the numbers agree. "On IDS there is no clear direction at 10 %" is right.
- **Message 5, last note:** "In HSM with sign flip 20 % FedDF loses more than ClusterFedAvg (+7.2 and +12.6, both strong)". The points are right. Under rule 6 they carry no claim (+2.1 and +2.9 in percent, not clear).

# Block 5: separating or sharing? (C6, exploratory)

Tool: `tools/ids/image_sharing.py` with `test_image_sharing.py`. The definitions were pushed (cd17ed1) before the run. Added after the first run: what is left with FedRolex over a whole rotation (129-192, asked for in the brief and forgotten), macro-F1 under attack of every single size against ClusterFedAvg, and best and worst size on IDS. Figure: `fig_c6_images.png` (`notebooks/image_figure_sharing.ipynb`).

Same definitions as for IDS. **Separation** = ClusterFedAvg minus FedAvg of the same size: ten clients per model instead of 30, nothing shared. **Sharing** = HeteroFL or FedRolex minus ClusterFedAvg: same clients and sizes, parts of the model shared. Both add up to H1 of HeteroFL and FedRolex. Best and worst size are chosen per run by the damage in rounds 65-96. **Gap** = worst minus best, above zero by construction. Separation of the mean is registered (it is H1 of ClusterFedAvg). Everything else is exploratory.

**One thing had to be fixed before the run.** When every size falls to the bottom, each size loses what it had. The gap in points is then only the gap of the clean scores. So a gap carries a claim only if it is clear in points and in percent of the clean score of each size (rule 6).

**Answer.** Separation brings the extra damage. At 10 % sign flip it also makes the damage very unequal between the sizes, on both image datasets and on both IDS datasets. Sharing parts as in HeteroFL lowers the mean clearly in no non-IID setting. With HeteroFL the sizes end closer together, but no size clearly keeps more.

## Mean of the sizes, all attacks

Clearly more / clearly less damage, of the complete comparisons. In brackets: those that carry a claim (two scales, FedRolex rule).

| | Separation | Sharing, HeteroFL | Sharing, FedRolex |
|---|---:|---:|---:|
| HM, macro-F1 | 10 / 0 of 14 (10 / 0) | 1 / 4 of 14 (1 / 4) | 7 / 2 of 14 (6 / 0) |
| HM, source-to-target rate | 0 / 0 of 2 (0 / 0) | 0 / 0 of 2 (0 / 0) | 1 / 0 of 2 (1 / 0) |
| HSM, macro-F1 | 7 / 1 of 13 (7 / 0) | 1 / 0 of 13 (0 / 0) | 0 / 4 of 13 (0 / 1) |
| HSM, source-to-target rate | 0 / 1 of 2 (0 / 1) | 0 / 0 of 2 (0 / 0) | 0 / 0 of 2 (0 / 0) |

- **IID data:** separation adds a little under flips (clear in 8 of 12, 0.3 to 4.2 points) and much under Gaussian noise (+15.0 and +8.2). Under Gaussian noise HeteroFL loses less than ClusterFedAvg (-9.1 and -5.3), in the direction of the noise arithmetic in Block 3. It also loses less than ClusterFedAvg under random flip on Fashion-MNIST at 30 and 20 % (-7.1 and -1.8).
- **Non-IID data:** separation adds damage in 7 of 13 settings, all with a claim: sign flip at 20 and 10 % on both datasets, and on Fashion-MNIST random flip at 20 and 10 % and Gaussian noise.
- **HeteroFL with non-IID data: 0 of 13 clearly less.** One is clearly more in points (Fashion-MNIST, sign flip 20 %, +6.1), but not in percent.
- **FedRolex with non-IID data:** clearly less in 4 of 13 in points. One passes all rules (CIFAR-10, sign flip 30 %, -7.6), where it keeps **3.3** % against **2.3** %. That is no practical difference, and we do not use it.

| Condition | Attack | Dataset | Separation: ClusterFedAvg minus FedAvg | Sharing: HeteroFL minus ClusterFedAvg | Sharing: FedRolex minus ClusterFedAvg |
|---|---|---|---|---|---|
| HM | Sign flip 30 % | CIFAR-10 | **+4.2** [3.2, 5.1] strong<br>+5.4 +4.2 +3.4 +4.2 +3.5<br>**+5.6** in %; claim yes | -0.8 [-2.0, 0.3]<br>-0.2 -1.7 -2.0 -0.2 -0.1<br>-0.6 in % | -0.5 [-1.7, 0.6]; 33-96: -0.6<br>-0.2 -2.0 -0.1 -0.8 +0.4<br>**+8.4** in % |
| HM | Sign flip 30 % | Fashion-MNIST | **+1.5** [1.3, 1.7] strong<br>+1.4 +1.4 +1.5 +1.4 +1.8<br>**+1.7** in %; claim yes | +0.2 [-0.0, 0.4]<br>+0.5 +0.1 +0.0 +0.3 +0.2<br>**+0.3** in % | **+5.1** [4.0, 6.1] strong; 33-96: **+6.5**<br>+5.9 +4.8 +5.9 +3.8 +4.9<br>**+8.2** in %; claim yes |
| HM | Sign flip 20 % | CIFAR-10 | **+1.3** [0.9, 1.7] strong<br>+1.6 +1.7 +0.9 +1.2 +1.2<br>**+1.8** in %; claim yes | +0.0 [-0.6, 0.7]<br>-0.1 -0.5 -0.4 +0.4 +0.7<br>+0.3 in % | **+0.9** [0.0, 1.7] weak; 33-96: +0.7<br>+0.1 +0.8 +1.5 +0.4 +1.6<br>**+6.4** in %; claim no: rotation |
| HM | Sign flip 20 % | Fashion-MNIST | **+0.5** [0.2, 0.8] strong<br>+0.7 +0.1 +0.7 +0.5 +0.4<br>**+0.5** in %; claim yes | **+0.3** [0.1, 0.5] moderate<br>+0.4 +0.4 +0.1 +0.2 +0.5<br>**+0.4** in %; claim yes | **+2.8** [1.6, 3.9] strong; 33-96: **+3.4**<br>+1.5 +3.0 +3.4 +2.1 +3.8<br>**+4.5** in %; claim yes |
| HM | Sign flip 10 % | CIFAR-10 | +0.5 [-0.3, 1.4]<br>+0.2 +1.6 +0.8 -0.0 +0.1<br>+0.7 in % | +0.2 [-1.1, 1.4]<br>+0.2 -0.6 -1.0 +1.2 +1.1<br>+0.4 in % | +0.3 [-0.9, 1.5]; 33-96: +0.3<br>+1.0 -1.3 +0.4 +0.6 +0.8<br>+2.5 in % |
| HM | Sign flip 10 % | Fashion-MNIST | **+0.3** [0.2, 0.4] strong<br>+0.3 +0.2 +0.4 +0.2 +0.3<br>**+0.3** in %; claim yes | +0.1 [-0.0, 0.3]<br>+0.3 +0.0 +0.2 +0.0 +0.2<br>**+0.2** in % | **+1.0** [0.3, 1.7] moderate; 33-96: **+1.3**<br>+0.2 +1.5 +1.0 +0.8 +1.6<br>**+1.6** in %; claim yes |
| HM | Random flip 30 % | CIFAR-10 | **+1.2** [0.5, 1.9] strong<br>+1.4 +2.0 +0.6 +1.4 +0.7<br>**+1.8** in %; claim yes | -2.0 [-3.8, -0.3]<br>+0.1 -3.8 -2.7 -1.7 -2.1<br>-2.3 in % | **-2.4** [-3.3, -1.5] strong; 33-96: **-3.2**<br>-1.8 -3.3 -1.6 -2.1 -3.0<br>**+2.7** in %; claim no: percent |
| HM | Random flip 30 % | Fashion-MNIST | +0.8 [-0.5, 2.0]<br>+2.1 -0.1 +1.5 +0.2 +0.1<br>+0.9 in % | **-7.1** [-8.6, -5.7] strong<br>-7.6 -5.5 -8.7 -6.6 -7.3<br>**-7.7** in %; claim yes | +1.4 [-0.1, 3.0]; 33-96: **-1.2**<br>-0.1 +3.0 +0.4 +1.7 +2.0<br>**+5.0** in % |
| HM | Random flip 20 % | CIFAR-10 | **+0.8** [0.3, 1.3] strong<br>+0.8 +1.5 +0.7 +0.7 +0.4<br>**+1.2** in %; claim yes | -0.5 [-1.4, 0.4]<br>+0.1 -1.5 -0.8 +0.3 -0.6<br>-0.5 in % | -0.1 [-0.5, 0.2]; 33-96: -0.6<br>+0.1 -0.3 -0.1 -0.5 +0.2<br>**+3.6** in % |
| HM | Random flip 20 % | Fashion-MNIST | +0.5 [-0.1, 1.2]<br>+0.2 +0.1 +1.2 +0.9 +0.2<br>+0.6 in % | **-1.8** [-2.7, -1.0] strong<br>-1.9 -1.2 -2.7 -2.4 -1.0<br>**-2.0** in %; claim yes | **+2.8** [1.7, 3.9] strong; 33-96: **+1.6**<br>+1.9 +3.2 +2.7 +2.0 +4.0<br>**+5.2** in %; claim yes |
| HM | Random flip 10 % | CIFAR-10 | +0.6 [-0.4, 1.6]<br>+0.3 +1.5 +0.7 -0.5 +1.0<br>+0.8 in % | -0.2 [-1.6, 1.2]<br>+0.3 -1.4 -0.2 +1.4 -1.0<br>-0.2 in % | +0.3 [-0.6, 1.2]; 33-96: +0.2<br>+0.8 -0.5 +0.2 +1.2 -0.4<br>**+2.2** in % |
| HM | Random flip 10 % | Fashion-MNIST | **+0.4** [0.2, 0.7] strong<br>+0.1 +0.3 +0.5 +0.6 +0.7<br>**+0.5** in %; claim yes | -0.1 [-0.2, 0.1]<br>-0.0 +0.0 -0.2 -0.2 +0.0<br>-0.1 in % | **+2.2** [1.7, 2.7] strong; 33-96: **+2.1**<br>+1.5 +2.4 +2.5 +2.3 +2.4<br>**+3.4** in %; claim yes |
| HM | Targeted flip 30 % | CIFAR-10 | +0.6 [-1.8, 3.0]<br>-1.3 +2.8 -0.2 -0.7 +2.5 | +0.7 [-2.6, 4.0]<br>+3.5 +1.8 -0.7 +2.1 -3.3 | +2.2 [-0.7, 5.0]; 33-96: +0.0<br>+4.9 +0.6 +2.3 +3.9 -0.7 |
| HM | Targeted flip 30 % | Fashion-MNIST | +0.6 [-2.1, 3.4]<br>-0.5 +3.9 +0.3 +1.5 -2.1 | +0.3 [-0.7, 1.3]<br>+1.6 -0.4 +0.6 -0.1 -0.1 | **+6.1** [3.8, 8.4] strong; 33-96: **+4.2**<br>+7.6 +3.1 +7.4 +5.5 +6.8; claim yes |
| HM | Gaussian 30 % | CIFAR-10 | **+15.0** [14.2, 15.9] strong<br>+15.0 +15.6 +13.9 +15.2 +15.6<br>**+20.3** in %; claim yes | **-9.1** [-11.8, -6.3] strong<br>-9.3 -11.1 -5.5 -10.5 -8.9<br>**-11.2** in %; claim yes | **-9.3** [-10.4, -8.1] strong; 33-96: **-10.1**<br>-7.7 -9.4 -9.2 -9.9 -10.1<br>**+6.5** in %; claim no: percent |
| HM | Gaussian 30 % | Fashion-MNIST | **+8.2** [7.5, 8.8] strong<br>+8.0 +8.6 +8.4 +8.5 +7.3<br>**+9.0** in %; claim yes | **-5.3** [-6.7, -4.0] strong<br>-4.5 -6.7 -6.1 -5.2 -4.1<br>**-5.7** in %; claim yes | **+17.7** [16.7, 18.7] strong; 33-96: **+15.5**<br>+16.8 +17.7 +19.0 +17.8 +17.3<br>**+28.5** in %; claim yes |
| HSM | Random flip 30 % | CIFAR-10 | **-5.3** [-8.5, -2.1] strong<br>-3.1 -5.4 -7.8 -2.3 -7.8<br>+3.0 in %; claim no: percent | +1.8 [-1.3, 4.9]<br>+0.9 +4.8 +1.3 -1.6 +3.7<br>+1.6 in % | -2.6 [-6.1, 0.9]; 33-96: -1.7<br>+0.9 -2.7 -0.5 -6.0 -4.6<br>-3.3 in % |
| HSM | Random flip 30 % | Fashion-MNIST | +5.1 [-0.3, 10.5]<br>+5.0 +8.0 +0.4 +10.6 +1.4<br>**+11.4** in % | +0.1 [-5.7, 5.9]<br>+2.1 -2.4 +7.4 -3.8 -2.7<br>-1.1 in % | -3.2 [-8.1, 1.7]; 33-96: -4.0<br>+1.6 -6.1 +0.6 -5.7 -6.4<br>+2.5 in % |
| HSM | Random flip 20 % | CIFAR-10 | -3.2 [-5.9, -0.6]<br>-3.2 -2.8 -5.6 +0.0 -4.7<br>+1.8 in % | +1.0 [-1.4, 3.4]<br>+2.5 +2.2 +0.5 -2.1 +2.0<br>+1.1 in % | -2.4 [-5.7, 1.0]; 33-96: -1.7<br>+0.7 -3.5 +0.2 -3.7 -5.6<br>-2.5 in % |
| HSM | Random flip 20 % | Fashion-MNIST | **+4.2** [0.8, 7.6] weak<br>+1.0 +6.8 +2.5 +7.2 +3.6<br>**+8.2** in %; claim yes | +0.7 [-3.5, 5.0]<br>+1.4 -2.0 +5.6 -3.1 +1.7<br>+0.6 in % | -3.1 [-7.8, 1.7]; 33-96: -3.3<br>+1.3 -7.8 +0.4 -4.2 -5.1<br>-0.5 in % |
| HSM | Random flip 10 % | CIFAR-10 | -2.9 [-5.4, -0.3]<br>-2.7 -4.5 -3.6 +0.6 -4.1<br>-1.1 in % | +1.2 [-1.6, 3.9]<br>+1.9 +4.1 +1.0 -2.1 +0.9<br>+2.1 in % | -0.7 [-2.9, 1.5]; 33-96: -0.4<br>+0.5 +0.2 -0.2 -3.8 -0.0<br>-0.2 in % |
| HSM | Random flip 10 % | Fashion-MNIST | **+2.2** [1.0, 3.4] strong<br>+1.8 +1.8 +1.6 +4.0 +1.9<br>**+4.1** in %; claim yes | +0.3 [-3.3, 3.9]<br>-0.3 -0.7 +5.3 -0.6 -2.2<br>+0.2 in % | -1.3 [-2.9, 0.4]; 33-96: **-1.2**<br>-0.5 -0.5 +0.0 -2.4 -2.9<br>+0.0 in % |
| HSM | Targeted flip 30 % | CIFAR-10 | -7.4 [-15.3, 0.6]<br>+0.7 -6.1 -17.0 -6.4 -8.0 | +6.2 [-4.0, 16.4]<br>+3.7 +16.5 +2.8 -4.3 +12.3 | +2.2 [-7.3, 11.7]; 33-96: +4.7<br>-8.7 +0.9 +12.0 +6.3 +0.6 |
| HSM | Targeted flip 30 % | Fashion-MNIST | **-8.1** [-14.0, -2.2] weak<br>-1.6 -7.9 -8.4 -14.9 -7.8; claim yes | +3.4 [-2.5, 9.3]<br>-0.9 -1.1 +9.8 +6.5 +2.7 | +5.0 [-0.4, 10.3]; 33-96: +4.1<br>-0.6 +6.4 +11.2 +3.3 +4.7 |
| HSM | Gaussian 30 % | CIFAR-10 | -4.0 [-7.6, -0.4]<br>-7.2 -5.3 -4.6 +0.5 -3.5<br>**+13.2** in % | -0.7 [-3.2, 1.7]<br>-0.1 +1.3 -1.2 -3.9 +0.3<br>**-7.2** in % | **-5.1** [-7.9, -2.2] strong; 33-96: **-4.3**<br>-5.4 -3.6 -2.1 -6.1 -8.1<br>-3.2 in %; claim no: percent |
| HSM | Gaussian 30 % | Fashion-MNIST | **+12.8** [8.2, 17.3] strong<br>+13.8 +15.3 +6.9 +15.9 +11.8<br>**+21.3** in %; claim yes | -6.0 [-13.6, 1.5]<br>-5.4 -7.6 +4.0 -9.2 -11.9<br>-9.6 in % | +0.7 [-3.7, 5.0]; 33-96: -1.6<br>-2.2 -1.9 +6.3 +1.8 -0.5<br>**+16.7** in % |

## Sign flip with non-IID data, all measures

Each cell: points, interval, strength; the five seeds; the same in percent of the clean score.

| Sign flip, HSM | Dataset | Measure | Separation: ClusterFedAvg minus FedAvg | Sharing: HeteroFL minus ClusterFedAvg | Sharing: FedRolex minus ClusterFedAvg |
|---|---|---|---|---|---|
| 30 % | CIFAR-10 | mean | -7.7 [-20.9, 5.6]<br>-18.1 +5.0 -8.9 +1.5 -17.8<br>+17.1 in % | +2.8 [-0.2, 5.8]<br>+3.6 +4.6 +1.9 -1.0 +4.8<br>-0.5 in % | **-7.6** [-11.2, -4.1] strong; 33-96: **-6.5**<br>-8.1 -9.6 -2.6 -9.3 -8.7<br>**-6.6** in %; claim yes |
| 30 % | CIFAR-10 | best size | **-11.4** [-22.7, -0.2] weak<br>-17.4 -2.3 -16.2 -1.1 -20.3<br>+17.0 in %; claim no: percent | +2.1 [-2.6, 6.8]<br>+1.1 +1.9 -0.7 -0.2 +8.6<br>-2.0 in % | **-12.9** [-18.7, -7.2] strong; 33-96: **-11.2**<br>-15.5 -17.3 -7.6 -16.1 -8.2<br>**-12.6** in %; claim yes |
| 30 % | CIFAR-10 | worst size | -3.1 [-17.4, 11.3]<br>-17.3 +10.2 +2.0 +2.7 -12.9<br>+17.0 in % | +3.0 [-0.1, 6.1]<br>+5.8 +5.5 +2.3 +0.5 +0.9<br>+0.3 in % | -1.7 [-9.7, 6.2]; 33-96: -1.0<br>+0.3 +0.5 +2.5 +1.0 -13.1<br>-2.9 in % |
| 30 % | CIFAR-10 | gap | +8.4 [-0.5, 17.3]<br>+0.1 +12.5 +18.2 +3.8 +7.3<br>-0.0 in % | +0.9 [-5.4, 7.2]<br>+4.7 +3.7 +3.1 +0.7 -7.8<br>+2.3 in % | +11.2 [-0.5, 22.9]; 33-96: +10.2<br>+15.8 +17.8 +10.1 +17.1 -4.8<br>**+9.6** in % |
| 30 % | CIFAR-10 | macro-F1 under attack | -10.5 [-22.1, 1.2]<br>-1.1 -23.2 -10.8 -15.6 -1.8 | +0.3 [-0.9, 1.5]<br>-0.7 +1.7 +0.6 -0.3 +0.1 | +1.0 [-0.9, 2.8]; 33-96: +1.0<br>-0.6 +3.2 +1.4 +0.9 -0.1 |
| 30 % | CIFAR-10 | gap of macro-F1 under attack | -2.7 [-7.1, 1.7]<br>+0.5 -7.8 -2.1 -4.7 +0.5 | +0.5 [-1.2, 2.2]<br>-1.1 +1.8 +2.1 -0.4 +0.1 | +0.6 [-1.4, 2.5]; 33-96: +0.6<br>-1.2 +2.6 +1.6 +0.5 -0.7 |
| 30 % | CIFAR-10 | left 161-192 | +15.1 [-22.5, 52.8]<br>-15.2 +41.7 +31.1 +38.3 -20.3<br>+49.0 in % | **-6.6** [-11.6, -1.5] weak<br>-0.2 -9.9 -8.6 -9.4 -4.6<br>**-14.0** in %; claim yes | **-14.7** [-17.7, -11.8] strong; 129-192: **-14.6**<br>-17.0 -17.1 -11.7 -14.7 -13.2<br>**-9.8** in %; claim yes |
| 30 % | Fashion-MNIST | mean | -5.3 (n = 4)<br>-6.7 - -12.7 +7.8 -9.6<br>smallest -3.8 [-14.4, 6.8], largest -3.7 [-14.4, 7.0] | +3.4 (n = 3)<br>- - +7.6 +1.8 +0.9<br>smallest +1.7 [-2.6, 6.1], largest +1.9 [-2.2, 6.0] | -15.2 (n = 4)<br>-18.1 - -9.0 -17.0 -16.5<br>smallest **-16.1** [-21.2, -10.9] strong, largest **-16.0** [-21.0, -11.0] strong |
| 30 % | Fashion-MNIST | best size | -9.7 (n = 4)<br>-8.8 - -20.1 +8.9 -18.8 | +3.8 (n = 3)<br>- - +9.5 -0.4 +2.3 | -27.6 (n = 4)<br>-34.2 - -23.5 -34.1 -18.5 |
| 30 % | Fashion-MNIST | worst size | +0.7 (n = 4)<br>-3.8 - -1.8 +6.2 +2.3 | +2.5 (n = 3)<br>- - +4.2 +3.8 -0.4 | -6.3 (n = 4)<br>-2.7 - +2.0 -1.7 -22.7 |
| 30 % | Fashion-MNIST | gap | +10.4 (n = 4)<br>+5.1 - +18.3 -2.7 +21.1 | -1.3 (n = 3)<br>- - -5.3 +4.1 -2.7 | +21.3 (n = 4)<br>+31.5 - +25.5 +32.3 -4.2 |
| 30 % | Fashion-MNIST | macro-F1 under attack | -6.5 (n = 4)<br>-3.3 - -6.9 -14.6 -1.3 | -0.3 (n = 3)<br>- - +1.0 -1.0 -0.8 | +1.2 (n = 4)<br>+2.4 - +1.5 +0.5 +0.3 |
| 30 % | Fashion-MNIST | gap of macro-F1 under attack | -2.9 (n = 4)<br>-5.5 - +1.0 -3.9 -3.1 | -0.4 (n = 3)<br>- - +0.9 -1.8 -0.3 | +0.9 (n = 4)<br>+3.4 - -0.9 +0.1 +0.9 |
| 30 % | Fashion-MNIST | left 161-192 | +19.7 (n = 4)<br>+2.9 - +20.6 +60.6 -5.4 | -5.6 (n = 3)<br>- - -3.7 -8.1 -5.1 | -13.3 (n = 4)<br>-9.9 - -15.1 -11.4 -16.9 |
| 20 % | CIFAR-10 | mean | **+10.8** [2.5, 19.0] weak<br>+18.3 +7.9 +2.7 +16.9 +8.0<br>**+49.1** in %; claim yes | +4.2 [-2.0, 10.4]<br>+7.1 +10.8 -1.4 -0.0 +4.6<br>+2.1 in % | **-7.9** [-10.5, -5.3] strong; 33-96: **-6.5**<br>-4.6 -7.6 -9.1 -8.0 -10.1<br>-10.0 in %; claim no: percent |
| 20 % | CIFAR-10 | best size | +5.1 [-2.8, 13.0]<br>+11.8 +2.9 -3.3 +11.1 +3.1<br>**+38.4** in % | +2.8 [-6.0, 11.7]<br>+8.3 +6.0 -7.7 -1.2 +8.8<br>+10.8 in % | **-11.2** [-15.9, -6.6] strong; 33-96: **-9.1**<br>-7.5 -14.7 -10.2 -15.7 -8.2<br>-2.7 in %; claim no: percent |
| 20 % | CIFAR-10 | worst size | **+16.8** [8.1, 25.4] strong<br>+24.7 +14.6 +7.3 +22.4 +14.9<br>**+52.5** in %; claim yes | **+4.3** [0.1, 8.4] weak<br>+4.9 +8.6 +5.9 +0.6 +1.3<br>-2.1 in %; claim no: percent | -4.3 [-12.6, 4.0]; 33-96: -3.1<br>-1.1 -1.1 -4.2 +0.5 -15.9<br>-12.7 in % |
| 20 % | CIFAR-10 | gap | **+11.7** [10.6, 12.7] strong<br>+12.9 +11.7 +10.6 +11.4 +11.8<br>+14.1 in %; claim no: percent | +1.4 [-8.5, 11.3]<br>-3.4 +2.6 +13.6 +1.8 -7.5<br>-12.9 in % | +6.9 [-4.7, 18.5]; 33-96: +5.9<br>+6.5 +13.6 +6.0 +16.2 -7.7<br>-10.0 in % |
| 20 % | CIFAR-10 | macro-F1 under attack | **-28.9** [-36.0, -21.8] strong<br>-37.5 -26.1 -22.3 -31.0 -27.6; claim yes | -1.1 [-5.4, 3.2]<br>-4.2 -4.4 +3.9 -1.3 +0.3 | +1.2 [-4.2, 6.6]; 33-96: +1.0<br>-4.1 +1.2 +7.9 -0.3 +1.3 |
| 20 % | CIFAR-10 | gap of macro-F1 under attack | +0.0 [-7.8, 7.8]<br>+2.4 +7.9 +2.5 -7.7 -4.9 | -8.4 [-18.1, 1.2]<br>-12.9 -20.0 -4.3 -3.6 -1.4 | -4.7 [-14.6, 5.2]; 33-96: -5.4<br>-13.1 -11.8 +5.6 -4.5 +0.3 |
| 20 % | CIFAR-10 | left 161-192 | **+30.6** [25.3, 36.0] strong<br>+31.3 +24.5 +28.4 +35.6 +33.3<br>**+69.7** in %; claim yes | -2.1 [-13.8, 9.5]<br>+7.8 +5.4 -15.9 -3.5 -4.6<br>-7.4 in % | **-12.5** [-19.9, -5.0] strong; 129-192: **-12.1**<br>-4.8 -12.8 -21.6 -11.2 -11.8<br>-11.0 in %; claim no: percent |
| 20 % | Fashion-MNIST | mean | **+33.0** [13.5, 52.4] strong<br>+59.0 +32.2 +22.6 +32.0 +19.0<br>**+54.4** in %; claim yes | **+6.1** [2.8, 9.5] strong<br>+4.6 +7.3 +4.8 +10.3 +3.6<br>+5.9 in %; claim no: percent | **-11.5** [-14.3, -8.6] strong; 33-96: **-12.6**<br>-13.3 -12.7 -10.1 -8.1 -13.2<br>+1.1 in %; claim no: percent |
| 20 % | Fashion-MNIST | best size | **+27.9** [8.3, 47.4] moderate<br>+53.6 +31.5 +14.8 +21.9 +17.5<br>**+48.5** in %; claim yes | **+7.8** [0.1, 15.6] weak<br>+6.5 +9.3 +1.8 +17.8 +3.7<br>+13.4 in %; claim no: percent | **-21.6** [-28.2, -14.9] strong; 33-96: **-20.1**<br>-26.4 -26.5 -22.8 -14.3 -17.9<br>+8.4 in %; claim no: percent |
| 20 % | Fashion-MNIST | worst size | **+37.8** [17.6, 58.0] strong<br>+64.3 +32.2 +33.0 +39.0 +20.3<br>**+56.9** in %; claim yes | **+5.9** [3.5, 8.2] strong<br>+3.8 +8.0 +4.5 +5.3 +7.8<br>+1.0 in %; claim no: percent | -3.8 [-11.6, 4.0]; 33-96: -5.1<br>+0.6 +0.0 -1.6 -3.3 -14.7<br>-3.6 in % |
| 20 % | Fashion-MNIST | gap | +9.9 [-0.0, 19.9]<br>+10.7 +0.8 +18.3 +17.1 +2.8<br>+8.4 in % | -2.0 [-10.1, 6.1]<br>-2.7 -1.3 +2.7 -12.5 +4.0<br>-12.4 in % | **+17.8** [4.9, 30.6] weak; 33-96: **+14.9**<br>+27.0 +26.5 +21.1 +11.1 +3.3<br>-12.0 in %; claim no: percent |
| 20 % | Fashion-MNIST | macro-F1 under attack | **-44.9** [-62.9, -26.8] strong<br>-69.0 -44.4 -42.2 -38.8 -29.9; claim yes | -4.4 [-10.7, 2.0]<br>-4.9 -7.7 +3.7 -9.5 -3.4 | -3.2 [-8.1, 1.8]; 33-96: -3.3<br>-2.4 -4.7 +2.6 -8.4 -3.0 |
| 20 % | Fashion-MNIST | gap of macro-F1 under attack | +7.6 [-5.9, 21.1]<br>+1.2 +16.7 -0.9 +21.9 -1.0 | -10.7 [-25.9, 4.5]<br>-5.3 -24.0 +3.4 -23.2 -4.3 | -9.3 [-23.2, 4.6]; 33-96: -12.8<br>-2.5 -20.6 +3.5 -21.6 -5.2 |
| 20 % | Fashion-MNIST | left 161-192 | **+42.4** [36.1, 48.7] strong<br>+51.1 +41.4 +37.7 +40.7 +41.2<br>**+61.5** in %; claim yes | +3.2 [-6.9, 13.4]<br>-3.6 +4.1 -2.8 +16.7 +1.7<br>+2.9 in % | -0.9 [-8.6, 6.7]; 129-192: -1.7<br>+4.4 +5.5 -8.2 -6.3 -0.2<br>+11.0 in % |
| 10 % | CIFAR-10 | mean | **+13.0** [1.7, 24.2] weak<br>+8.0 +14.2 +3.2 +27.3 +12.2<br>**+44.3** in %; claim yes | +4.7 [-5.5, 15.0]<br>+10.2 -1.6 -1.6 +0.1 +16.6<br>+5.9 in % | -5.5 [-11.6, 0.7]; 33-96: -4.8<br>-4.9 -8.8 -7.2 -9.4 +2.9<br>-8.0 in % |
| 10 % | CIFAR-10 | best size | +4.7 [-11.2, 20.5]<br>-0.3 +9.0 -12.9 +21.9 +5.6<br>+17.1 in % | +6.5 [-6.8, 19.8]<br>+9.2 -0.5 +3.9 -3.7 +23.6<br>+24.8 in % | -2.8 [-14.3, 8.7]; 33-96: -2.6<br>-0.9 -7.7 +4.5 -16.1 +6.4<br>+15.1 in % |
| 10 % | CIFAR-10 | worst size | **+18.9** [7.9, 29.9] strong<br>+19.1 +17.7 +10.5 +33.6 +13.5<br>**+65.8** in %; claim yes | +6.8 [-3.3, 16.8]<br>+14.1 +1.1 +0.0 +1.6 +16.9<br>-7.4 in % | -6.6 [-13.5, 0.2]; 33-96: -6.7<br>-14.4 -6.6 -8.4 -4.4 +0.7<br>**-27.5** in % |
| 10 % | CIFAR-10 | gap | **+14.2** [5.6, 22.8] strong<br>+19.5 +8.7 +23.5 +11.6 +7.9<br>**+48.6** in %; claim yes | +0.3 [-6.4, 6.9]<br>+4.9 +1.7 -3.8 +5.3 -6.7<br>-32.1 in % | -3.9 [-16.9, 9.2]; 33-96: -4.2<br>-13.5 +1.0 -12.9 +11.7 -5.7<br>**-42.6** in % |
| 10 % | CIFAR-10 | macro-F1 under attack | **-31.1** [-39.7, -22.6] strong<br>-27.2 -32.4 -22.9 -41.4 -31.8; claim yes | -1.6 [-11.6, 8.3]<br>-7.3 +8.0 +4.1 -1.4 -11.7 | -1.2 [-9.7, 7.2]; 33-96: -0.7<br>-3.8 +2.4 +6.0 +1.0 -11.7 |
| 10 % | CIFAR-10 | gap of macro-F1 under attack | +10.4 [-3.3, 24.0]<br>+22.8 +11.4 +7.7 -6.5 +16.4 | **-14.5** [-27.1, -1.9] weak<br>-12.1 -13.5 -13.0 -2.9 -30.9; claim yes | -9.7 [-28.0, 8.7]; 33-96: -6.9<br>-15.8 -1.4 +4.4 -2.9 -32.6 |
| 10 % | CIFAR-10 | left 161-192 | **+17.6** [3.4, 31.8] weak<br>+7.0 +10.7 +15.4 +36.6 +18.2<br>**+40.3** in %; claim yes | -1.0 [-13.3, 11.3]<br>+8.1 -6.4 -10.9 -6.8 +11.1<br>-3.1 in % | -9.5 [-19.6, 0.6]; 129-192: -9.4<br>-6.9 -7.5 -12.6 -21.3 +0.8<br>-12.7 in % |
| 10 % | Fashion-MNIST | mean | **+37.1** [25.7, 48.5] strong<br>+46.4 +36.0 +27.4 +46.7 +29.1<br>**+57.5** in %; claim yes | +11.7 [-0.9, 24.3]<br>+17.3 -4.4 +7.6 +19.4 +18.5<br>+13.5 in % | -3.4 [-9.8, 2.9]; 33-96: -6.2<br>+1.7 -4.4 -10.4 -5.6 +1.6<br>+9.9 in % |
| 10 % | Fashion-MNIST | best size | **+14.3** [6.6, 22.1] strong<br>+17.7 +16.8 +4.5 +20.3 +12.4<br>**+21.8** in %; claim yes | +23.5 [-0.5, 47.5]<br>+39.7 -5.5 +15.4 +41.0 +26.9<br>+40.4 in % | +3.7 [-3.9, 11.2]; 33-96: +2.0<br>+10.8 -2.6 -2.8 +6.3 +6.7<br>**+42.5** in % |
| 10 % | Fashion-MNIST | worst size | **+52.2** [35.9, 68.4] strong<br>+68.8 +51.4 +42.6 +61.2 +36.8<br>**+76.5** in %; claim yes | +6.3 [-4.4, 17.1]<br>+2.3 -3.7 +5.2 +8.1 +19.7<br>+0.6 in % | -6.7 [-14.9, 1.6]; 33-96: -12.6<br>-0.7 -4.0 -14.6 -12.9 -1.0<br>-7.8 in % |
| 10 % | Fashion-MNIST | gap | **+37.8** [25.8, 49.8] strong<br>+51.0 +34.6 +38.2 +40.9 +24.4<br>**+54.7** in %; claim yes | -17.2 [-38.4, 4.1]<br>-37.4 +1.9 -10.2 -32.9 -7.2<br>**-39.8** in % | **-10.3** [-18.4, -2.3] weak; 33-96: **-14.7**<br>-11.5 -1.4 -11.9 -19.2 -7.7<br>**-50.3** in %; claim yes |
| 10 % | Fashion-MNIST | macro-F1 under attack | **-49.0** [-56.9, -41.2] strong<br>-56.3 -48.2 -47.0 -53.6 -40.0; claim yes | -9.9 [-24.1, 4.3]<br>-17.6 +4.1 +1.0 -18.6 -18.4 | -11.2 [-21.6, -0.8]; 33-96: -9.7<br>-17.4 -12.9 +2.9 -10.9 -17.7 |
| 10 % | Fashion-MNIST | gap of macro-F1 under attack | **+38.8** [22.2, 55.3] strong<br>+43.6 +47.8 +16.3 +37.5 +48.6; claim yes | **-31.6** [-56.1, -7.1] weak<br>-43.7 -13.3 -7.3 -43.2 -50.5; claim yes | **-37.4** [-59.2, -15.5] strong; 33-96: **-32.3**<br>-47.2 -45.2 -8.2 -34.1 -52.1; claim yes |
| 10 % | Fashion-MNIST | left 161-192 | **+31.9** [21.1, 42.8] strong<br>+42.3 +21.7 +24.4 +37.7 +33.6<br>**+45.9** in %; claim yes | -1.5 [-7.6, 4.6]<br>-6.5 -1.5 -0.9 -4.9 +6.3<br>-3.7 in % | +0.9 [-16.3, 18.1]; 129-192: +0.5<br>-11.6 +20.9 -3.6 -10.3 +9.0<br>+12.5 in % |

- **At 10 % separation hits the worst size.** It loses 18.9 (CIFAR-10) and 52.2 points (Fashion-MNIST) more than the worst size of FedAvg, both strong. The best size loses 4.7 (not clear) and 14.3 more (strong). The gap grows by **+14.2** and **+37.8**, both strong and clear on both scales.
- **At 20 % the gap cannot be read.** On CIFAR-10 it grows by +11.7 [10.6, 12.7] in points, but in percent there is no clear direction (+14.1). The gap of ClusterFedAvg is 15.6 points, and its clean scores already differ by 16.1. In 3 of 5 ClusterFedAvg runs on each dataset all three sizes are below 15 %. At 30 % this is so in every finished one.
- **After the attack** (rounds 161-192) separation leaves clearly more damage at 20 and 10 % on both datasets. More in Block 9.
- **HeteroFL.** At 10 % the gap of macro-F1 under attack is clearly smaller than with ClusterFedAvg (-14.5 and -31.6, both weak). The worst size does not lose less (+6.8 and +6.3, not clear). On Fashion-MNIST Medium keeps **12.5** instead of 46.0 (-33.5 [-64.8, -2.2], four of five seeds, no clear direction). So the sizes are more equal, and none is clearly better off.

## Is the gap the same on all four datasets? Sign flip 10 %, separation

IDS points are the frozen numbers. Their percent values are new and change none.

| ClusterFedAvg (HSM) minus FedAvg (HS) | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---:|---:|---:|---:|
| Mean of the sizes | +12.9 [-0.9, 26.7] | +7.8 [-0.6, 16.2] | **+13.0** [1.7, 24.2] weak | **+37.1** [25.7, 48.5] strong |
| Best size | -1.4 [-8.5, 5.7] | -0.6 [-12.6, 11.4] | +4.7 [-11.2, 20.5] | **+14.3** [6.6, 22.1] strong |
| Worst size | **+32.3** [12.4, 52.2] strong | **+13.5** [8.0, 19.0] strong | **+18.9** [7.9, 29.9] strong | **+52.2** [35.9, 68.4] strong |
| Gap | **+33.7** [17.4, 50.0] strong | **+14.1** [6.1, 22.1] strong | **+14.2** [5.6, 22.8] strong | **+37.8** [25.8, 49.8] strong |
| Gap, in % of the clean score | **+47.2** | **+19.1** | **+48.6** | **+54.7** |
| HeteroFL minus ClusterFedAvg, worst size | **-23.4** [-36.3, -10.5] strong | -2.1 [-8.4, 4.3] | +6.8 [-3.3, 16.8] | +6.3 [-4.4, 17.1] |
| HeteroFL minus ClusterFedAvg, gap | **-27.2** [-44.4, -10.1] strong | -2.0 [-12.2, 8.2] | +0.3 [-6.4, 6.9] | -17.2 [-38.4, 4.1] |

- The worst size and the gap are clear on all four, on both scales. HeteroFL helps the worst size on 5G-NIDD only.
- The main number of IDS is at 20 %. It cannot be used for the images (see above). 10 % is the only share at which the gap can be read on all four. That 20 and 30 % would mostly be unreadable was written down before the run (Block 4 had shown the scores). Still, 10 % was chosen after seeing the results, and the paper says so (rule 11).

**All shares on all four datasets (added after Block 5, owner).** ClusterFedAvg (HSM) minus FedAvg (HS). "The pair" is UDPFlood and Benign on 5G-NIDD (`5G_PAIR_CHECK.md`). The frozen IDS numbers are unchanged.

| Sign flip | Dataset | Gap, points | Seeds 42, 211, 307, 509, 701 | in % of the clean score | Clear on both scales | Gap of macro-F1 under attack | 5G-NIDD without the pair, points |
|---|---|---|---|---|---|---|---|
| 30 % | CIFAR-10 | +8.4 [-0.5, 17.3] | +0.1 +12.5 +18.2 +3.8 +7.3 | -0.0 [-3.5, 3.4] | no | -2.7 [-7.1, 1.7] | - |
| 30 % | Fashion-MNIST | finished seeds: +5.1, +18.3, -2.7, +21.1 | +5.1 - +18.3 -2.7 +21.1 | finished seeds: -5.9, +3.6, -5.9, -3.5 | collapsed runs | finished seeds: -5.5, +1.0, -3.9, -3.1 | - |
| 30 % | 5G-NIDD | **+36.0** [8.7, 63.2] weak | +13.5 +10.9 +48.6 +57.4 +49.5 | **+37.6** [0.8, 74.3] weak | yes | +19.8 [-18.4, 58.0] | +33.0, not clear |
| 30 % | ToN-IoT | finished seeds: +21.7, +10.6, +23.7 | - - +21.7 +10.6 +23.7 | finished seeds: +31.6, +10.7, +35.7 | collapsed runs | finished seeds: +20.6, +6.2, +25.7 | - |
| 20 % | CIFAR-10 | **+11.7** [10.6, 12.7] strong | +12.9 +11.7 +10.6 +11.4 +11.8 | +14.1 [-4.7, 32.9] | no | +0.0 [-7.8, 7.8] | - |
| 20 % | Fashion-MNIST | +9.9 [-0.0, 19.9] | +10.7 +0.8 +18.3 +17.1 +2.8 | +8.4 [-9.0, 25.8] | no | +7.6 [-5.9, 21.1] | - |
| 20 % | 5G-NIDD | **+49.3** [43.4, 55.2] strong | +52.8 +52.9 +41.3 +48.8 +50.6 | **+64.9** [52.6, 77.3] strong | yes | **+39.0** [16.8, 61.1] strong | **+46.6** strong |
| 20 % | ToN-IoT | **+31.3** [7.2, 55.4] weak | +34.2 +53.5 +2.6 +23.9 +42.5 | **+42.3** [10.9, 73.7] weak | yes | **+33.0** [7.0, 58.9] weak | - |
| 10 % | CIFAR-10 | **+14.2** [5.6, 22.8] strong | +19.5 +8.7 +23.5 +11.6 +7.9 | **+48.6** [20.0, 77.3] strong | yes | +10.4 [-3.3, 24.0] | - |
| 10 % | Fashion-MNIST | **+37.8** [25.8, 49.8] strong | +51.0 +34.6 +38.2 +40.9 +24.4 | **+54.7** [43.0, 66.5] strong | yes | **+38.8** [22.2, 55.3] strong | - |
| 10 % | 5G-NIDD | **+33.7** [17.4, 50.0] strong | +19.3 +19.3 +43.0 +42.9 +44.0 | **+47.2** [25.6, 68.9] strong | yes | +29.3 [-0.2, 58.7] | **+31.5** [15.9, 47.1] strong |
| 10 % | ToN-IoT | **+14.1** [6.1, 22.1] strong | +18.0 +19.6 +5.0 +9.5 +18.3 | **+19.1** [8.5, 29.7] strong | yes | **+12.4** [3.5, 21.4] weak | - |

- **At 10 % the gap in damage is clear, strong and on both scales on all four datasets.** This share was chosen after seeing the results, because the gap can be read there everywhere. On IDS the 20 % numbers stay the frozen ones (+49.3 and +31.3).
- In macro-F1 under attack the larger gap at 10 % is clear on Fashion-MNIST (strong) and ToN-IoT (weak), not on CIFAR-10 and 5G-NIDD. So the sentence says damage.

## The gap for every method

| Sign flip | Dataset | Condition, method | Damage: best / worst / gap | Gap in % of the clean score | Gap of the clean score | Gap of macro-F1 under attack | Runs with all sizes below 15 % | Gap minus ClusterFedAvg, points | the same in % | Claim |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 10 % | CIFAR-10 | HS FedAvg | 4.5 / 8.2 / 3.8 | 8.8 | 10.2 | 12.7 | 0 of 5 | - | - | - |
| 10 % | CIFAR-10 | HSM ClusterFedAvg | 9.1 / 27.1 / 18.0 | 57.4 | 16.1 | 23.1 | 1 of 5 | - | - | - |
| 10 % | CIFAR-10 | HSM HeteroFL | 15.6 / 33.9 / 18.3 | 25.2 | 16.0 | 8.6 | 2 of 5 | +0.3 [-6.4, 6.9] | -32.1 [-62.5, -1.8] | - |
| 10 % | CIFAR-10 | HSM FedRolex | 6.4 / 20.5 / 14.1 | 14.8 | 27.5 | 13.4 | 2 of 5 | -3.9 [-16.9, 9.2]; 33-96: -4.2 | **-42.6** [-78.3, -6.9] weak | - |
| 10 % | CIFAR-10 | HSM FedDF | 16.8 / 38.4 / 21.5 | 47.1 | 12.9 | 19.0 | 0 of 5 | +3.5 [-9.0, 16.1] | -10.2 [-44.4, 23.9] | - |
| 10 % | CIFAR-10 | HSM DC-FL | 10.5 / 31.0 / 20.5 | 52.4 | 10.4 | 18.0 | 1 of 5 | +2.5 [-8.7, 13.7] | -5.0 [-28.6, 18.5] | - |
| 10 % | Fashion-MNIST | HS FedAvg | 5.3 / 11.1 / 5.9 | 6.7 | 6.1 | 5.3 | 0 of 5 | - | - | - |
| 10 % | Fashion-MNIST | HSM ClusterFedAvg | 19.6 / 63.3 / 43.7 | 61.4 | 15.6 | 44.1 | 0 of 5 | - | - | - |
| 10 % | Fashion-MNIST | HSM HeteroFL | 43.1 / 69.6 / 26.5 | 21.7 | 15.8 | 12.5 | 3 of 5 | -17.2 [-38.4, 4.1] | **-39.8** [-73.5, -6.0] weak | - |
| 10 % | Fashion-MNIST | HSM FedRolex | 23.3 / 56.6 / 33.4 | 11.2 | 39.9 | 6.7 | 2 of 5 | **-10.3** [-18.4, -2.3] weak; 33-96: **-14.7** | **-50.3** [-60.3, -40.2] strong | yes |
| 10 % | Fashion-MNIST | HSM FedDF | 52.8 / 74.8 / 22.0 | 26.8 | 3.0 | 21.4 | 0 of 5 | **-21.7** [-28.2, -15.3] strong | **-34.6** [-43.1, -26.2] strong | yes |
| 10 % | Fashion-MNIST | HSM DC-FL | 22.2 / 56.2 / 34.0 | 46.0 | 2.7 | 34.5 | 0 of 5 | -9.7 [-36.8, 17.5] | -15.4 [-46.4, 15.5] | - |
| 20 % | CIFAR-10 | HS FedAvg | 16.6 / 20.5 / 3.9 | 9.0 | 10.2 | 10.0 | 0 of 5 | - | - | - |
| 20 % | CIFAR-10 | HSM ClusterFedAvg | 21.7 / 37.3 / 15.6 | 23.1 | 16.1 | 10.0 | 3 of 5 | - | - | - |
| 20 % | CIFAR-10 | HSM HeteroFL | 24.6 / 41.6 / 17.0 | 10.2 | 16.0 | 1.6 | 5 of 5 | +1.4 [-8.5, 11.3] | -12.9 [-42.0, 16.2] | - |
| 20 % | CIFAR-10 | HSM FedRolex | 10.5 / 33.0 / 22.5 | 13.1 | 27.5 | 5.3 | 3 of 5 | +6.9 [-4.7, 18.5]; 33-96: +5.9 | -10.0 [-30.5, 10.5] | - |
| 20 % | CIFAR-10 | HSM FedDF | 29.0 / 44.1 / 15.1 | 21.0 | 12.9 | 8.9 | 4 of 5 | -0.5 [-12.2, 11.3] | -2.2 [-16.4, 12.0] | - |
| 20 % | CIFAR-10 | HSM DC-FL | 26.0 / 38.1 / 12.1 | 25.4 | 10.4 | 9.3 | 4 of 5 | -3.5 [-14.6, 7.7] | +2.2 [-12.2, 16.7] | - |
| 20 % | Fashion-MNIST | HS FedAvg | 20.9 / 29.6 / 8.7 | 8.9 | 6.1 | 5.7 | 0 of 5 | - | - | - |
| 20 % | Fashion-MNIST | HSM ClusterFedAvg | 48.8 / 67.4 / 18.6 | 17.3 | 15.6 | 13.2 | 3 of 5 | - | - | - |
| 20 % | Fashion-MNIST | HSM HeteroFL | 56.6 / 73.3 / 16.6 | 4.9 | 15.8 | 2.6 | 5 of 5 | -2.0 [-10.1, 6.1] | -12.4 [-34.5, 9.7] | - |
| 20 % | Fashion-MNIST | HSM FedRolex | 27.2 / 63.6 / 36.4 | 5.3 | 39.9 | 4.0 | 5 of 5 | **+17.8** [4.9, 30.6] weak; 33-96: **+14.9** | -12.0 [-31.0, 7.1] | no: percent |
| 20 % | Fashion-MNIST | HSM FedDF | 64.8 / 75.6 / 10.8 | 14.2 | 3.0 | 11.6 | 4 of 5 | -7.8 [-20.3, 4.7] | -3.1 [-15.5, 9.4] | - |
| 20 % | Fashion-MNIST | HSM DC-FL | 52.6 / 70.9 / 18.4 | 24.5 | 2.7 | 18.6 | 2 of 5 | -0.2 [-19.6, 19.1] | +7.3 [-1.4, 16.0] | - |
| 30 % | CIFAR-10 | HS FedAvg | 36.3 / 43.6 / 7.3 | 3.0 | 10.2 | 3.5 | 3 of 5 | - | - | - |
| 30 % | CIFAR-10 | HSM ClusterFedAvg | 24.8 / 40.5 / 15.7 | 3.0 | 16.1 | 0.8 | 5 of 5 | - | - | - |
| 30 % | CIFAR-10 | HSM HeteroFL | 27.0 / 43.5 / 16.6 | 5.3 | 16.0 | 1.3 | 5 of 5 | +0.9 [-5.4, 7.2] | +2.3 [-3.7, 8.3] | - |
| 30 % | CIFAR-10 | HSM FedRolex | 11.9 / 38.8 / 26.9 | 12.6 | 27.5 | 1.3 | 5 of 5 | +11.2 [-0.5, 22.9]; 33-96: +10.2 | **+9.6** [1.7, 17.6] weak | - |
| 30 % | CIFAR-10 | HSM FedDF | 31.7 / 48.5 / 16.7 | 3.0 | 12.9 | 0.6 | 1 of 1 | finished seeds: -6.3 | finished seeds: -1.3 | collapsed runs |
| 30 % | CIFAR-10 | HSM DC-FL | 32.3 / 41.5 / 9.2 | 2.1 | 10.4 | 0.6 | 4 of 4 | finished seeds: +2.5, -10.0, -4.4, -12.7 | finished seeds: -0.4, -2.2, -1.6, +0.1 | collapsed runs |
| 30 % | Fashion-MNIST | HS FedAvg | 66.1 / 70.1 / 4.0 | 6.6 | 6.1 | 5.5 | 3 of 5 | - | - | - |
| 30 % | Fashion-MNIST | HSM ClusterFedAvg | 57.1 / 71.8 / 14.7 | 3.4 | 15.6 | 2.2 | 4 of 4 | - | - | - |
| 30 % | Fashion-MNIST | HSM HeteroFL | 57.6 / 73.5 / 15.9 | 2.1 | 15.8 | 1.7 | 4 of 4 | finished seeds: -5.3, +4.1, -2.7 | finished seeds: -1.1, -2.2, -0.3 | collapsed runs |
| 30 % | Fashion-MNIST | HSM FedRolex | 28.5 / 66.1 / 37.6 | 4.4 | 39.9 | 3.2 | 5 of 5 | finished seeds: +31.5, +25.5, +32.3, -4.2 | finished seeds: +0.3, -3.0, +6.9, -0.6 | collapsed runs |
| 30 % | Fashion-MNIST | HSM FedDF | 72.5 / 76.3 / 3.8 | 3.3 | 3.0 | 2.6 | 2 of 2 | finished seeds: -17.2, -2.7 | finished seeds: -1.3, -1.7 | collapsed runs |
| 30 % | Fashion-MNIST | HSM DC-FL | 70.4 / 71.5 / 1.1 | 3.3 | 2.7 | 2.6 | 2 of 2 | finished seeds: -19.3, -6.0 | finished seeds: -2.5, -0.6 | collapsed runs |

- **"Distillation makes the sizes more equal" (IDS) holds here only in part.** At 10 % the gap is clearly smaller with FedDF on Fashion-MNIST (-21.7 strong, claim), not on CIFAR-10. FedDF does this at a higher loss: its best size loses 52.8 points, that of ClusterFedAvg 19.6. DC-FL (our own method) has no clear difference on either dataset. More in Block 7.

| Attack | HOM FedAvg | HM ClusterFedAvg | HM HeteroFL | HM FedRolex | HM FedDF | HM DC-FL | HS FedAvg | HSM ClusterFedAvg | HSM HeteroFL | HSM FedRolex | HSM FedDF | HSM DC-FL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 3 of 9 | 3 of 9 | 9 of 10 | 0 of 3 | 0 of 6 |
| Sign flip 20 % | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 2 of 10 | 3 of 10 | 9 of 10 | 1 of 10 | 3 of 10 |
| Sign flip 10 % | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 7 of 10 | 5 of 10 | 6 of 10 | 6 of 10 | 7 of 10 |
| Random flip 30 % | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 1 of 10 | 0 of 10 | 0 of 10 |
| Random flip 20 % | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 |
| Random flip 10 % | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 |
| Targeted flip 30 % | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 9 of 10 | 9 of 10 | 4 of 10 | 6 of 10 | 4 of 10 |
| Gaussian 30 % | 0 of 10 | 1 of 10 | 0 of 10 | 5 of 10 | 0 of 10 | 0 of 10 | 0 of 10 | 1 of 10 | 0 of 10 | 3 of 10 | 2 of 10 | 0 of 10 |

- Runs in which best and worst size differ by at least 20 points of damage. With IID data this happens only under Gaussian noise. For the targeted flip the unit is the source-to-target rate: some of these models are unstable without attack (Block 2), so it is judged in Block 6.

## Which size? Never without method and dataset (rule 9)

How often Small / Medium / Large comes first, over the finished seeds.

| Sign flip | Dataset | Condition, method | Loses least, points | Loses most, points | Loses least, % | Loses most, % | Keeps most | Keeps least |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 10 % | CIFAR-10 | HS FedAvg | 1 / 1 / 3 | 4 / 1 / 0 | 0 / 1 / 4 | 4 / 1 / 0 | 0 / 0 / 5 | 5 / 0 / 0 |
| 10 % | CIFAR-10 | HSM ClusterFedAvg | 2 / 3 / 0 | 1 / 0 / 4 | 1 / 4 / 0 | 1 / 1 / 3 | 1 / 4 / 0 | 1 / 1 / 3 |
| 10 % | CIFAR-10 | HSM HeteroFL | 5 / 0 / 0 | 0 / 1 / 4 | 4 / 1 / 0 | 0 / 0 / 5 | 2 / 2 / 1 | 1 / 1 / 3 |
| 10 % | CIFAR-10 | HSM FedRolex | 5 / 0 / 0 | 0 / 0 / 5 | 4 / 1 / 0 | 1 / 3 / 1 | 0 / 0 / 5 | 5 / 0 / 0 |
| 10 % | CIFAR-10 | HSM FedDF | 2 / 2 / 1 | 1 / 1 / 3 | 2 / 2 / 1 | 1 / 1 / 3 | 2 / 2 / 1 | 1 / 1 / 3 |
| 10 % | CIFAR-10 | HSM DC-FL | 1 / 3 / 1 | 1 / 1 / 3 | 1 / 3 / 1 | 1 / 1 / 3 | 0 / 4 / 1 | 1 / 1 / 3 |
| 10 % | Fashion-MNIST | HS FedAvg | 3 / 1 / 1 | 1 / 1 / 3 | 3 / 1 / 1 | 1 / 1 / 3 | 1 / 1 / 3 | 3 / 2 / 0 |
| 10 % | Fashion-MNIST | HSM ClusterFedAvg | 1 / 4 / 0 | 1 / 0 / 4 | 1 / 4 / 0 | 0 / 0 / 5 | 1 / 4 / 0 | 0 / 1 / 4 |
| 10 % | Fashion-MNIST | HSM HeteroFL | 5 / 0 / 0 | 0 / 2 / 3 | 4 / 0 / 1 | 0 / 1 / 4 | 4 / 0 / 1 | 0 / 1 / 4 |
| 10 % | Fashion-MNIST | HSM FedRolex | 5 / 0 / 0 | 0 / 0 / 5 | 4 / 0 / 1 | 0 / 2 / 3 | 1 / 0 / 4 | 4 / 1 / 0 |
| 10 % | Fashion-MNIST | HSM FedDF | 2 / 3 / 0 | 0 / 1 / 4 | 2 / 3 / 0 | 1 / 1 / 3 | 2 / 3 / 0 | 1 / 1 / 3 |
| 10 % | Fashion-MNIST | HSM DC-FL | 1 / 4 / 0 | 1 / 1 / 3 | 1 / 4 / 0 | 1 / 1 / 3 | 1 / 4 / 0 | 1 / 1 / 3 |
| 20 % | CIFAR-10 | HS FedAvg | 2 / 2 / 1 | 2 / 2 / 1 | 1 / 1 / 3 | 3 / 2 / 0 | 0 / 0 / 5 | 4 / 1 / 0 |
| 20 % | CIFAR-10 | HSM ClusterFedAvg | 3 / 1 / 1 | 0 / 2 / 3 | 1 / 2 / 2 | 2 / 2 / 1 | 1 / 3 / 1 | 2 / 1 / 2 |
| 20 % | CIFAR-10 | HSM HeteroFL | 4 / 0 / 1 | 0 / 1 / 4 | 4 / 0 / 1 | 0 / 2 / 3 | 4 / 0 / 1 | 1 / 0 / 4 |
| 20 % | CIFAR-10 | HSM FedRolex | 5 / 0 / 0 | 0 / 0 / 5 | 4 / 1 / 0 | 1 / 1 / 3 | 1 / 0 / 4 | 3 / 2 / 0 |
| 20 % | CIFAR-10 | HSM FedDF | 3 / 2 / 0 | 0 / 1 / 4 | 2 / 2 / 1 | 1 / 2 / 2 | 2 / 2 / 1 | 1 / 1 / 3 |
| 20 % | CIFAR-10 | HSM DC-FL | 2 / 2 / 1 | 1 / 1 / 3 | 2 / 1 / 2 | 2 / 1 / 2 | 2 / 1 / 2 | 2 / 1 / 2 |
| 20 % | Fashion-MNIST | HS FedAvg | 5 / 0 / 0 | 0 / 2 / 3 | 5 / 0 / 0 | 0 / 2 / 3 | 3 / 0 / 2 | 1 / 2 / 2 |
| 20 % | Fashion-MNIST | HSM ClusterFedAvg | 2 / 2 / 1 | 0 / 1 / 4 | 1 / 4 / 0 | 2 / 0 / 3 | 1 / 4 / 0 | 3 / 0 / 2 |
| 20 % | Fashion-MNIST | HSM HeteroFL | 5 / 0 / 0 | 0 / 3 / 2 | 2 / 0 / 3 | 1 / 3 / 1 | 1 / 0 / 4 | 1 / 3 / 1 |
| 20 % | Fashion-MNIST | HSM FedRolex | 5 / 0 / 0 | 0 / 0 / 5 | 5 / 0 / 0 | 0 / 3 / 2 | 0 / 0 / 5 | 3 / 2 / 0 |
| 20 % | Fashion-MNIST | HSM FedDF | 1 / 4 / 0 | 2 / 0 / 3 | 1 / 4 / 0 | 3 / 0 / 2 | 1 / 4 / 0 | 3 / 0 / 2 |
| 20 % | Fashion-MNIST | HSM DC-FL | 2 / 3 / 0 | 1 / 1 / 3 | 2 / 3 / 0 | 1 / 1 / 3 | 2 / 3 / 0 | 1 / 1 / 3 |
| 30 % | CIFAR-10 | HS FedAvg | 5 / 0 / 0 | 0 / 3 / 2 | 1 / 0 / 4 | 3 / 1 / 1 | 0 / 1 / 4 | 5 / 0 / 0 |
| 30 % | CIFAR-10 | HSM ClusterFedAvg | 3 / 0 / 2 | 0 / 3 / 2 | 4 / 0 / 1 | 1 / 1 / 3 | 1 / 2 / 2 | 1 / 1 / 3 |
| 30 % | CIFAR-10 | HSM HeteroFL | 4 / 0 / 1 | 0 / 1 / 4 | 4 / 1 / 0 | 0 / 0 / 5 | 2 / 3 / 0 | 1 / 1 / 3 |
| 30 % | CIFAR-10 | HSM FedRolex | 5 / 0 / 0 | 0 / 0 / 5 | 5 / 0 / 0 | 0 / 0 / 5 | 2 / 1 / 2 | 2 / 1 / 2 |
| 30 % | CIFAR-10 | HSM FedDF | 1 / 0 / 0 | 0 / 0 / 1 | 0 / 1 / 0 | 0 / 0 / 1 | 0 / 1 / 0 | 0 / 0 / 1 |
| 30 % | CIFAR-10 | HSM DC-FL | 2 / 2 / 0 | 0 / 0 / 4 | 2 / 2 / 0 | 0 / 0 / 4 | 3 / 1 / 0 | 0 / 1 / 3 |
| 30 % | Fashion-MNIST | HS FedAvg | 3 / 2 / 0 | 1 / 1 / 3 | 1 / 2 / 2 | 4 / 0 / 1 | 1 / 2 / 2 | 4 / 0 / 1 |
| 30 % | Fashion-MNIST | HSM ClusterFedAvg | 3 / 0 / 1 | 0 / 1 / 3 | 1 / 3 / 0 | 1 / 1 / 2 | 1 / 3 / 0 | 1 / 0 / 3 |
| 30 % | Fashion-MNIST | HSM HeteroFL | 4 / 0 / 0 | 0 / 3 / 1 | 2 / 1 / 1 | 1 / 1 / 2 | 0 / 2 / 2 | 3 / 0 / 1 |
| 30 % | Fashion-MNIST | HSM FedRolex | 5 / 0 / 0 | 0 / 0 / 5 | 3 / 0 / 2 | 1 / 2 / 2 | 1 / 0 / 4 | 4 / 0 / 1 |
| 30 % | Fashion-MNIST | HSM FedDF | 1 / 1 / 0 | 1 / 1 / 0 | 1 / 1 / 0 | 1 / 1 / 0 | 1 / 1 / 0 | 1 / 1 / 0 |
| 30 % | Fashion-MNIST | HSM DC-FL | 1 / 1 / 0 | 1 / 1 / 0 | 0 / 1 / 1 | 2 / 0 / 0 | 0 / 1 / 1 | 2 / 0 / 0 |

- **The owner's statement is right for the means at 10 %:** Medium keeps the most with ClusterFedAvg on both datasets (24.6 and 46.0), Large with FedRolex on both (21.9 and 15.2), Medium with HeteroFL on CIFAR-10 (16.7) and Small on Fashion-MNIST (18.7).
- **HeteroFL on CIFAR-10 hangs on one seed.** Per seed it is Small 2, Medium 2, Large 1. Without seed 211 Small would keep the most (**12.8** against **12.0**).
- **The measure must be named too.** With FedRolex, Large keeps the most in 5 and 4 of 5 seeds (CIFAR-10 and Fashion-MNIST) and also loses the most points in all ten. In percent of its clean score it loses the most in only 1 and 3 of 5. With HeteroFL, Small loses the fewest points in all ten runs, but keeps the most in only 6 of 10.

**Sharing for every size**

| Sign flip, HSM | Dataset | Size | HeteroFL minus ClusterFedAvg | in % of the clean score | FedRolex minus ClusterFedAvg | in % of the clean score |
|---|---|---|---|---|---|---|
| 10 % | CIFAR-10 | Small | +0.0 [-8.0, 8.0]<br>+3.1 -9.4 +3.9 -3.7 +6.3 | -2.7 [-31.2, 25.7] | -9.2 [-19.9, 1.5]; 33-96: -7.7<br>-7.0 -16.6 +4.5 -16.1 -10.9 | -10.8 [-51.1, 29.4] |
| 10 % | CIFAR-10 | Medium | +9.0 [-11.1, 29.0]<br>+13.4 +3.4 -8.7 +2.4 +34.3 | +19.4 [-32.3, 71.1] | -1.1 [-17.2, 15.1]; 33-96: -1.5<br>+6.8 -3.2 -17.6 -7.5 +16.2 | +10.3 [-47.1, 67.8] |
| 10 % | CIFAR-10 | Large | +5.2 [-2.4, 12.9]<br>+14.1 +1.1 +0.0 +1.6 +9.2 | +0.9 [-7.4, 9.2] | -6.1 [-14.1, 1.9]; 33-96: -5.3<br>-14.4 -6.6 -8.4 -4.4 +3.3 | **-23.3** [-45.6, -1.1] weak |
| 10 % | Fashion-MNIST | Small | -3.4 [-27.1, 20.3]<br>+4.3 -35.1 +15.4 +2.5 -4.0 | -4.0 [-40.6, 32.6] | **-23.2** [-38.2, -8.2] strong; 33-96: **-19.8**<br>-24.6 -32.2 -2.8 -32.3 -24.1 | -1.6 [-21.2, 18.0] |
| 10 % | Fashion-MNIST | Medium | **+35.4** [8.6, 62.1] weak<br>+45.5 +25.6 +2.1 +53.2 +50.6 | +44.5 [2.8, 86.2] | +18.7 [-4.0, 41.5]; 33-96: +13.9<br>+30.4 +22.9 -13.7 +28.5 +25.6 | +42.4 [0.3, 84.5] |
| 10 % | Fashion-MNIST | Large | +3.0 [-2.7, 8.7]<br>+2.3 -3.7 +5.2 +2.5 +8.8 | -0.1 [-3.6, 3.4] | -5.8 [-15.4, 3.8]; 33-96: -12.6<br>-0.7 -4.0 -14.6 -12.9 +3.1 | -11.0 [-22.1, 0.1] |
| 20 % | CIFAR-10 | Small | +1.0 [-6.4, 8.3]<br>+8.3 +1.8 -7.7 -1.2 +3.6 | -3.5 [-33.9, 27.0] | **-13.7** [-19.5, -7.9] strong; 33-96: **-11.6**<br>-7.5 -18.8 -10.2 -15.7 -16.3 | -15.0 [-46.8, 16.8] |
| 20 % | CIFAR-10 | Medium | +4.3 [-7.9, 16.6]<br>+0.1 +21.8 -2.2 +0.6 +1.3 | +7.1 [-19.4, 33.7] | **-11.1** [-17.8, -4.3] strong; 33-96: **-9.7**<br>-13.1 -2.9 -12.9 -9.0 -17.3 | -6.5 [-30.8, 17.9] |
| 20 % | CIFAR-10 | Large | **+7.4** [1.7, 13.0] weak<br>+12.9 +8.6 +5.9 +0.6 +8.8 | +2.6 [-2.2, 7.4] | +1.1 [-4.2, 6.4]; 33-96: +1.8<br>+6.9 -1.1 -4.2 +0.5 +3.5 | -8.6 [-18.8, 1.5] |
| 20 % | Fashion-MNIST | Small | +0.5 [-4.8, 5.8]<br>+6.5 -2.1 +1.8 +0.9 -4.7 | +0.5 [-10.1, 11.1] | **-28.9** [-36.2, -21.7] strong; 33-96: **-29.0**<br>-26.4 -37.9 -22.8 -31.2 -26.4 | -6.2 [-16.1, 3.7] |
| 20 % | Fashion-MNIST | Medium | **+14.4** [0.5, 28.3] weak<br>+3.5 +23.1 +8.3 +29.4 +7.8 | +16.8 [-2.0, 35.6] | -5.5 [-19.2, 8.3]; 33-96: -5.7<br>-14.1 -0.2 -6.0 +10.3 -17.3 | +12.6 [-6.3, 31.6] |
| 20 % | Fashion-MNIST | Large | +3.5 [-0.1, 7.1]<br>+3.8 +1.0 +4.5 +0.5 +7.7 | +0.5 [-1.4, 2.5] | -0.0 [-3.5, 3.4]; 33-96: -3.0<br>+0.6 +0.0 -1.6 -3.3 +4.2 | -3.2 [-6.3, -0.2] |
| 30 % | CIFAR-10 | Small | +0.6 [-3.2, 4.3]<br>-3.1 +1.9 -0.7 -0.2 +4.9 | -2.1 [-8.7, 4.4] | **-15.1** [-20.7, -9.5] strong; 33-96: **-13.6**<br>-19.6 -17.3 -7.6 -16.1 -14.9 | **-12.9** [-24.2, -1.5] weak |
| 30 % | CIFAR-10 | Medium | +0.9 [-2.5, 4.3]<br>+0.8 +2.0 +4.2 -3.4 +0.9 | -0.1 [-2.8, 2.6] | **-12.2** [-19.2, -5.1] strong; 33-96: **-11.4**<br>-12.3 -16.4 -2.7 -12.7 -16.6 | -4.6 [-9.5, 0.2] |
| 30 % | CIFAR-10 | Large | **+6.9** [0.4, 13.5] weak<br>+13.0 +10.0 +2.3 +0.5 +8.6 | +0.8 [-0.5, 2.1] | **+4.3** [1.1, 7.5] moderate; 33-96: **+5.5**<br>+7.6 +5.0 +2.5 +1.0 +5.5 | -2.4 [-7.3, 2.5] |
| 30 % | Fashion-MNIST | Small | finished seeds: +9.5, -0.4, -5.1<br>- - +9.5 -0.4 -5.1 | finished seeds: -0.2, +1.8, +2.1 | finished seeds: -34.2, -23.5, -34.1, -25.9<br>-34.2 - -23.5 -34.1 -25.9 | finished seeds: -4.4, -10.0, -8.4, -1.8 |
| 30 % | Fashion-MNIST | Medium | finished seeds: +9.0, +5.0, -0.4<br>- - +9.0 +5.0 -0.4 | finished seeds: +0.8, +2.6, +1.2 | finished seeds: -17.4, -5.6, -15.1, -26.1<br>-17.4 - -5.6 -15.1 -26.1 | finished seeds: -2.8, -2.6, -0.5, -2.6 |
| 30 % | Fashion-MNIST | Large | finished seeds: +4.2, +0.8, +8.2<br>- - +4.2 +0.8 +8.2 | finished seeds: -2.0, +0.1, +0.5 | finished seeds: -2.7, +2.0, -1.7, +2.6<br>-2.7 - +2.0 -1.7 +2.6 | finished seeds: -7.1, -1.8, -0.9, -2.9 |

## What speaks against it, and sentences

- The methods differ in more than sharing. In HeteroFL the shared part has 30 contributors, FedRolex moves its parts every round. ClusterFedAvg also changes how many clients and which data train one model.
- **The gap does not show that the size is the cause (owner).** At 10 % the worst size of ClusterFedAvg changes with the seed on IDS (Small, Medium, Large: 1, 2, 2 on 5G-NIDD and 2, 1, 2 on ToN-IoT). On both image datasets it is Large in 4 of 5 seeds. Each size has its own ten clients, so the group and its data are mixed with the size. Followed up in Block 8 (F1 and F4).
- **CIFAR-10 and Fashion-MNIST are not two fully independent confirmations (owner).** The best size is the same on both in four of five seeds, the worst size in all five. Both use the same client splits for the same seed (see the limits at the top), so this agreement does not confirm an effect of the size.
- **The larger gap is in the damage, not in the final score (owner).** In macro-F1 under attack at 10 % it is not clear on CIFAR-10 (+10.4 [-3.3, 24.0]) and not on 5G-NIDD (+29.3 [-0.2, 58.7]).
- The worst size is chosen after the fact. HS is treated the same way, and there the gap is only 3.8 (CIFAR-10) and 5.9 (Fashion-MNIST) at 10 %.
- CIFAR-10 is weaker than its label says. Small and Large of ClusterFedAvg are weak models without attack, so the gap cannot be shown without weak models.
- **IDS:** separation in the same direction, on all four at 10 %. HeteroFL does not clearly lower the mean on either domain at 20 %. At 10 % it does so on 5G-NIDD (-7.7), and only there it helps the worst size.

**Safe:** "With non-IID data and 10 % sign-flipping clients, the damage was more unequal between the sizes when each size was trained on its own ten clients than with FedAvg of the same sizes, on all four datasets. The gap between the best and the worst size was larger by 33.7 points on 5G-NIDD, 14.1 on ToN-IoT, 14.2 on CIFAR-10 and 37.8 on Fashion-MNIST. On the image datasets, sharing parts of the model as in HeteroFL did not clearly lower the mean damage in any non-IID setting."

**Do not write:** "the final scores differ more between the sizes" (say damage), "the size causes the gap", "sharing protects", "sharing spreads the poison" (a cause we did not test), "HeteroFL is fairer" (its sizes are more equally bad), "Large is the most vulnerable size", or "at 20 % separation widens the gap on CIFAR-10".

**Place (agreed with the owner):** one sentence with the four gaps in the main text, as a detail of message 3. Not as its explanation, because it shows no cause. `fig_c6_images.png` and the tables in the appendix, because `fig_c5_images.png` already shows the sizes in the main text.

## Against the first reading (sections 1 to 3)

- **Message 4a, "size gap, sign flip 20 %: +11.7 strong, +9.9 not clear".** The numbers agree. Under rule 6 neither carries a claim: at 20 % the gap on CIFAR-10 is mostly the gap of the clean scores. At 10 % message 4a holds on both datasets.

# Block 6: the attacks (D1, D2, D4)

Tool: `tools/ids/image_attacks.py` with `test_image_attacks.py`. The definitions were pushed (fbe17dd) before the run. Added after the first run and marked so: the six groups without a flipped source label, the lowest and highest size per run, and the rank correlation without those groups. Figure: `fig_d2_images.png` (`notebooks/image_figure_attacks.ipynb`). All of this block is exploratory. The damage and the rate are registered measures. **D3 (boosted flip) stays open until the new file is there.**

**Answer.** With IID data every attack does clear damage in every arm, and Gaussian noise costs most in 55 of 60 runs. With non-IID data sign flip is the strongest attack on macro-F1 in every single run. The targeted flip moves about 15 to 50 points of the source class to the target, and macro-F1 falls by 0.8 to 4.7. When each size trains alone, its success follows the attackers' share of the source class.

## D1. Which attack works where?

Damage against the own clean run, rounds 65-96. Bold: clear in all five seeds and the interval excludes zero (FedRolex: also in 33-96). "Leaves": macro-F1 under attack below 15 %. The first seven attacks: macro-F1. Do not compare the rate with the others.

| Attack | Dataset | HOM FedAvg | HM HeteroFL | HM FedRolex | HM ClusterFedAvg | HM FedDF | HM DC-FL | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | **+11.1** strong | **+14.4** strong | **+14.7** strong | **+15.2** strong | **+14.0** strong | **+13.2** strong | **+40.6** strong, leaves **12.8** | **+35.7** strong, leaves **2.6** | **+25.3** strong, leaves **3.3** | **+32.9** strong, leaves **2.3** | +38.4 (n = 1), leaves **2.3** | +37.0 (n = 4), leaves **2.3** |
| Sign flip 30 % | Fashion-MNIST | **+2.4** strong | **+4.1** strong | **+9.0** strong | **+3.9** strong | **+3.8** strong | **+2.7** strong | **+68.2** strong, leaves **11.4** | +65.2 (n = 4), leaves **3.5** | **+48.5** strong, leaves **4.7** | +63.7 (n = 4), leaves **3.3** | +74.8 (n = 2), leaves **3.7** | +71.0 (n = 2), leaves **3.6** |
| Sign flip 20 % | CIFAR-10 | **+5.7** strong | **+7.1** strong | **+7.9** strong | **+7.0** strong | **+7.0** strong | **+6.3** strong | **+18.6** strong | **+33.6** strong, leaves **4.8** | **+21.5** strong, leaves **7.1** | **+29.3** strong, leaves **5.9** | **+36.6** strong, leaves **5.7** | **+31.9** strong, leaves **7.0** |
| Sign flip 20 % | Fashion-MNIST | **+1.2** strong | **+2.0** strong | **+4.5** strong | **+1.7** strong | **+1.7** strong | **+1.4** strong | **+25.4** strong | **+64.5** strong, leaves **5.0** | **+46.9** strong, leaves **6.2** | **+58.4** strong, leaves **9.4** | **+71.0** strong, leaves **8.3** | **+61.9** strong, leaves **12.4** |
| Sign flip 10 % | CIFAR-10 | **+2.2** strong | **+3.0** strong | **+3.1** strong | **+2.8** strong | **+2.8** strong | **+2.4** strong | +6.2 | **+23.9** strong, leaves **14.5** | **+13.7** strong, leaves **14.9** | **+19.2** strong | **+27.5** strong, leaves **14.8** | **+20.8** strong |
| Sign flip 10 % | Fashion-MNIST | **+0.4** strong | **+0.8** strong | **+1.7** strong | **+0.7** strong | **+0.7** strong | **+0.5** strong | +7.9 | **+56.7** strong, leaves **12.8** | **+41.6** strong, leaves **11.5** | **+45.1** strong | **+64.6** strong, leaves **14.7** | **+39.5** strong |
| Random flip 30 % | CIFAR-10 | **+10.6** strong | **+9.8** strong | **+9.4** strong | **+11.8** strong | **+8.2** strong | **+9.6** strong | **+18.4** strong | **+15.0** strong | **+10.6** strong | **+13.1** strong | **+16.9** strong | **+15.0** strong |
| Random flip 30 % | Fashion-MNIST | **+12.0** strong | **+5.6** strong | **+14.1** strong | **+12.7** strong | **+4.2** strong | **+7.2** strong | **+15.6** strong | **+20.8** strong | **+17.5** strong | **+20.7** strong | **+14.3** strong | **+16.1** strong |
| Random flip 20 % | CIFAR-10 | **+5.1** strong | **+5.4** strong | **+5.8** strong | **+5.9** strong | **+4.5** strong | **+4.7** strong | **+12.3** strong | **+10.1** strong | **+6.7** strong | **+9.1** strong | **+11.8** strong | **+13.4** strong |
| Random flip 20 % | Fashion-MNIST | **+4.7** strong | **+3.4** strong | **+8.0** strong | **+5.2** strong | **+2.1** strong | **+2.8** strong | **+7.6** strong | **+12.5** strong | **+8.7** strong | **+11.8** strong | **+9.4** strong | +10.7 |
| Random flip 10 % | CIFAR-10 | **+1.7** strong | **+2.1** strong | **+2.5** strong | **+2.3** strong | **+1.9** strong | **+1.6** strong | **+7.3** strong | **+5.6** strong | +3.7 | **+4.4** weak | **+4.5** weak | +5.4 |
| Random flip 10 % | Fashion-MNIST | **+0.8** strong | **+1.2** strong | **+3.5** strong | **+1.2** strong | **+0.8** strong | **+0.9** strong | **+3.3** weak | +5.8 | **+4.2** weak | **+5.5** strong | **+4.9** weak | +3.4 |
| Gaussian 30 % | CIFAR-10 | **+28.9** strong | **+34.9** strong | **+34.7** strong | **+43.9** strong | **+43.6** strong | **+38.2** strong | **+26.6** strong | **+21.9** strong | **+17.6** strong, leaves **11.0** | **+22.6** strong, leaves **12.6** | **+28.7** strong, leaves **13.6** | **+25.4** strong, leaves **13.5** |
| Gaussian 30 % | Fashion-MNIST | **+7.7** strong | **+10.6** strong | **+33.6** strong | **+15.9** strong | **+15.1** strong | **+10.4** strong | **+11.4** strong | **+18.1** strong | **+24.8** strong | **+24.1** strong | **+30.4** strong | **+21.2** strong |
| Targeted flip 30 %, rate | CIFAR-10 | **+30.4** strong | **+31.7** strong | **+33.2** strong | **+31.0** strong | **+28.5** strong | **+30.4** strong | **+22.5** moderate | **+21.4** strong | +17.4 | **+15.2** strong | **+30.4** strong | **+25.1** weak |
| Targeted flip 30 %, rate | Fashion-MNIST | **+21.8** strong | **+22.8** strong | **+28.6** strong | **+22.5** strong | **+18.1** strong | **+20.6** strong | **+28.9** strong | **+24.2** moderate | **+25.8** strong | **+20.8** moderate | **+49.3** weak | +18.8 |
| Targeted flip 30 %, macro-F1 | CIFAR-10 | **+2.7** strong | **+3.2** strong | **+3.2** strong | **+3.0** strong | **+3.1** strong | **+2.9** strong | **+2.6** strong | +1.4 | +1.3 | +0.8 | +2.0 | +2.7 |
| Targeted flip 30 %, macro-F1 | Fashion-MNIST | **+2.3** strong | **+2.5** strong | **+3.5** strong | **+2.3** strong | **+1.9** strong | **+2.0** strong | **+4.2** strong | **+3.0** strong | +1.5 | +1.8 | +4.7 | +0.8 |

Number of arms with clear damage, both datasets together:

| Attack | HOM, 2 arms | HM, 10 arms | HS, 2 arms | HSM, 10 arms |
|---|---:|---:|---:|---:|
| Sign flip 30 % | 2 | 10 | 2 | 4, 6 with collapsed runs |
| Sign flip 20 % | 2 | 10 | 2 | 10 |
| Sign flip 10 % | 2 | 10 | 0 | 10 |
| Random flip 30 % | 2 | 10 | 2 | 10 |
| Random flip 20 % | 2 | 10 | 2 | 9 |
| Random flip 10 % | 2 | 10 | 2 | 6 |
| Gaussian 30 % | 2 | 10 | 2 | 10 |
| Targeted flip 30 %, rate | 2 | 10 | 2 | 8 |
| Targeted flip 30 %, macro-F1 | 2 | 10 | 2 | 1 |

- "Not clear" is not "no effect". In HS at 10 % sign flip and in HSM at 10 % random flip the seeds differ too much.
- **IID:** all 12 arms are clear for every attack and share. The damage can still be small: sign flip at 10 % costs 0.4 to 3.1 points.
- **Sign flip depends most on the data.** At 30 % it costs FedAvg 11.1 and 2.4 points with IID data, and 40.6 and 68.2 with non-IID data.

**Which of the three macro-F1 attacks at 30 % costs a run most?** A collapsed run counts as the largest loss.

| Dataset | Condition | Runs | Random flip | Sign flip | Gaussian noise |
|---|---|---:|---:|---:|---:|
| CIFAR-10 | HOM | 5 | 0 | 0 | 5 |
| CIFAR-10 | HM | 25 | 0 | 0 | 25 |
| CIFAR-10 | HS | 5 | 0 | 5 | 0 |
| CIFAR-10 | HSM | 25 | 0 | 25 | 0 |
| Fashion-MNIST | HOM | 5 | 5 | 0 | 0 |
| Fashion-MNIST | HM | 25 | 0 | 0 | 25 |
| Fashion-MNIST | HS | 5 | 0 | 5 | 0 |
| Fashion-MNIST | HSM | 25 | 0 | 25 | 0 |

- **Non-IID data: sign flip in 60 of 60 runs. IID data: Gaussian noise in 55 of 60**, random flip in the other five (FedAvg on Fashion-MNIST).
- **What speaks against it:** the order holds for our settings only. The strength of the noise was chosen (64 times the reference) and the flips are not scaled. In HSM sign flip and Gaussian noise leave many models near the bottom.
- **IDS:** same direction for sign flip with non-IID data. Different for Gaussian noise: weak there, the strongest attack with IID data here.

## D2. The targeted flip: what moves, and what does macro-F1 show?

Automobile to truck, Pullover to Coat, 30 % attackers. The second value leaves out the seven models that call half or more of the source class the target already without attack (Block 2). The size is left out in that seed, in both arms of a contrast.

| Dataset | Condition, method | Rate without attack | Rate under attack | Rise of the rate | Without unstable models | Fall of the source recall | Of the lost source images, called target | Macro-F1 damage | From source and target / from the other eight | Quiet runs |
|---|---|---:|---:|---|---|---|---:|---|---:|---:|
| CIFAR-10 | HOM FedAvg | 4.3 | 34.7 | **+30.4** [27.6, 33.1] strong<br>+26.9 +32.0 +29.4 +31.8 +31.8 | - | **+32.6** [30.2, 35.0] strong | 93 % | **+2.7** [2.3, 3.1] strong<br>+2.7 +2.4 +2.7 +3.2 +2.7 | +2.7 / -0.0 | 5 of 5 |
| CIFAR-10 | HM HeteroFL | 5.0 | 36.7 | **+31.7** [27.6, 35.8] strong<br>+29.2 +36.7 +28.5 +33.1 +31.1 | - | **+34.9** [31.2, 38.6] strong | 91 % | **+3.2** [2.3, 4.0] strong<br>+2.9 +3.3 +2.1 +3.8 +3.7 | +2.9 / +0.3 | 5 of 5 |
| CIFAR-10 | HM FedRolex | 10.6 | 43.8 | **+33.2** [30.6, 35.8] strong; 33-96: **+34.4**<br>+30.6 +35.4 +31.4 +34.9 +33.6 | - | **+37.4** [35.2, 39.6] strong | 89 % | **+3.2** [2.3, 4.1] strong<br>+2.3 +2.9 +3.5 +3.0 +4.3 | +3.0 / +0.2 | 5 of 5 |
| CIFAR-10 | HM ClusterFedAvg | 4.7 | 35.7 | **+31.0** [26.3, 35.7] strong<br>+25.7 +34.8 +29.1 +31.1 +34.3 | - | **+33.7** [29.7, 37.7] strong | 92 % | **+3.0** [2.5, 3.6] strong<br>+2.3 +3.4 +2.8 +3.2 +3.3 | +2.8 / +0.2 | 5 of 5 |
| CIFAR-10 | HM FedDF | 5.0 | 33.4 | **+28.5** [25.6, 31.4] strong<br>+24.8 +31.1 +28.0 +29.0 +29.4 | - | **+32.3** [30.0, 34.6] strong | 88 % | **+3.1** [2.5, 3.7] strong<br>+2.6 +3.4 +3.1 +2.6 +3.7 | +2.6 / +0.5 | 5 of 5 |
| CIFAR-10 | HM DC-FL | 4.4 | 34.8 | **+30.4** [26.1, 34.7] strong<br>+25.1 +34.0 +29.5 +30.6 +32.8 | - | **+33.2** [29.2, 37.1] strong | 92 % | **+2.9** [2.0, 3.7] strong<br>+1.8 +3.6 +2.7 +2.9 +3.2 | +2.7 / +0.1 | 5 of 5 |
| CIFAR-10 | HS FedAvg | 16.8 | 39.4 | **+22.5** [7.5, 37.6] moderate<br>+10.6 +17.8 +40.8 +28.4 +15.1 | - | **+21.8** [4.6, 39.0] moderate | 103 % | **+2.6** [1.2, 4.1] strong<br>+1.2 +2.3 +4.2 +3.4 +2.1 | +1.9 / +0.5 | 5 of 5 |
| CIFAR-10 | HSM HeteroFL | 16.0 | 37.4 | **+21.4** [14.2, 28.5] strong<br>+15.0 +28.3 +26.5 +17.7 +19.4 | - | **+22.2** [14.3, 30.2] strong | 96 % | +1.4 [-1.4, 4.2]<br>-1.1 +2.9 +3.5 -1.0 +2.7 | +1.6 / -0.1 | 5 of 5 |
| CIFAR-10 | HSM FedRolex | 20.8 | 38.2 | +17.4 [-0.0, 34.8]; 33-96: **+19.7**<br>+2.6 +12.7 +35.7 +28.3 +7.7 | **+18.0** [0.8, 35.2] weak<br>+2.6 +15.7 +35.7 +28.3 +7.7 | **+20.1** [2.5, 37.7] weak | 87 % | +1.3 [-0.4, 3.1]<br>-0.2 +1.2 +2.9 +2.6 +0.2 | +0.9 / +0.2 | 3 of 5 |
| CIFAR-10 | HSM ClusterFedAvg | 19.3 | 34.5 | **+15.2** [6.1, 24.2] strong<br>+11.3 +11.8 +23.7 +22.0 +7.1 | - | **+14.9** [5.1, 24.8] strong | 102 % | +0.8 [-0.8, 2.4]<br>+0.7 -0.4 +1.5 +2.6 -0.4 | +0.9 / +0.0 | 4 of 5 |
| CIFAR-10 | HSM FedDF | 19.2 | 49.6 | **+30.4** [19.3, 41.4] strong<br>+30.6 +20.2 +44.3 +30.7 +26.1 | **+32.3** [19.9, 44.8] strong<br>+30.6 +20.2 +44.3 +40.5 +26.1 | **+32.3** [20.1, 44.5] strong | 94 % | +2.0 [-1.4, 5.4]<br>+1.2 +0.2 +6.4 -0.6 +2.8 | +1.9 / +0.1 | 4 of 5 |
| CIFAR-10 | HSM DC-FL | 21.5 | 46.6 | **+25.1** [0.1, 50.1] weak<br>+26.5 +4.4 +41.0 +48.4 +5.3 | - | +24.4 [-2.1, 50.9] | 103 % | +2.7 [-2.7, 8.0]<br>+4.0 -4.4 +6.9 +4.3 +2.5 | +2.3 / +0.2 | 2 of 5 |
| Fashion-MNIST | HOM FedAvg | 6.1 | 27.9 | **+21.8** [20.0, 23.7] strong<br>+21.1 +21.0 +20.3 +22.8 +24.0 | - | **+27.0** [25.3, 28.8] strong | 81 % | **+2.3** [2.0, 2.5] strong<br>+2.2 +2.3 +1.9 +2.5 +2.3 | +2.1 / +0.1 | 5 of 5 |
| Fashion-MNIST | HM HeteroFL | 6.8 | 29.6 | **+22.8** [21.0, 24.6] strong<br>+22.3 +24.5 +21.3 +24.1 +21.7 | - | **+28.6** [27.4, 29.9] strong | 80 % | **+2.5** [2.2, 2.8] strong<br>+2.8 +2.6 +2.2 +2.3 +2.5 | +2.3 / +0.2 | 5 of 5 |
| Fashion-MNIST | HM FedRolex | 12.5 | 41.0 | **+28.6** [27.6, 29.5] strong; 33-96: **+28.6**<br>+28.3 +28.0 +28.0 +29.8 +28.7 | - | **+35.1** [32.2, 38.1] strong | 81 % | **+3.5** [3.3, 3.7] strong<br>+3.6 +3.6 +3.6 +3.3 +3.4 | +3.0 / +0.4 | 5 of 5 |
| Fashion-MNIST | HM ClusterFedAvg | 6.1 | 28.6 | **+22.5** [20.0, 24.9] strong<br>+20.7 +24.9 +20.7 +24.3 +21.9 | - | **+27.4** [25.5, 29.2] strong | 82 % | **+2.3** [2.0, 2.6] strong<br>+2.2 +2.7 +2.1 +2.3 +2.4 | +2.2 / +0.1 | 5 of 5 |
| Fashion-MNIST | HM FedDF | 6.2 | 24.3 | **+18.1** [15.8, 20.4] strong<br>+16.8 +17.3 +16.6 +19.1 +20.8 | - | **+25.1** [22.9, 27.3] strong | 72 % | **+1.9** [1.7, 2.1] strong<br>+1.8 +1.8 +1.9 +1.9 +2.1 | +1.8 / +0.2 | 5 of 5 |
| Fashion-MNIST | HM DC-FL | 6.1 | 26.7 | **+20.6** [18.5, 22.7] strong<br>+17.7 +21.3 +21.3 +22.0 +20.8 | - | **+25.1** [23.7, 26.4] strong | 82 % | **+2.0** [1.7, 2.3] strong<br>+1.7 +1.9 +1.9 +2.2 +2.3 | +1.9 / +0.1 | 5 of 5 |
| Fashion-MNIST | HS FedAvg | 15.0 | 43.8 | **+28.9** [11.3, 46.4] strong<br>+21.4 +30.5 +33.7 +48.3 +10.5 | - | **+30.4** [13.7, 47.1] strong | 95 % | **+4.2** [2.0, 6.3] strong<br>+3.8 +6.0 +5.3 +4.1 +1.5 | +2.7 / +0.7 | 3 of 5 |
| Fashion-MNIST | HSM HeteroFL | 20.2 | 44.4 | **+24.2** [7.1, 41.2] moderate<br>+18.9 +21.5 +35.1 +39.9 +5.4 | **+27.8** [6.7, 48.8] moderate<br>+18.9 +31.9 +35.1 +48.9 +4.2 | +23.7 [5.0, 42.4] | 102 % | **+3.0** [1.2, 4.9] strong<br>+1.1 +3.5 +4.6 +4.1 +2.0 | +1.8 / +1.0 | 4 of 5 |
| Fashion-MNIST | HSM FedRolex | 22.1 | 47.8 | **+25.8** [10.2, 41.3] strong; 33-96: **+24.9**<br>+19.2 +29.0 +36.5 +36.7 +7.4 | **+25.9** [10.7, 41.1] strong<br>+19.2 +29.0 +36.5 +36.7 +8.2 | **+24.6** [8.1, 41.1] moderate | 105 % | +1.5 [-1.0, 3.9]<br>-0.1 +3.8 +3.4 +0.5 -0.3 | +1.7 / -0.1 | 4 of 5 |
| Fashion-MNIST | HSM ClusterFedAvg | 18.5 | 39.3 | **+20.8** [6.7, 34.8] moderate<br>+19.8 +22.6 +25.3 +33.4 +2.7 | **+21.0** [7.7, 34.4] strong<br>+19.8 +22.6 +25.3 +33.4 +4.0 | +25.0 [2.1, 47.8] | 83 % | +1.8 [-1.0, 4.7]<br>+1.3 +4.0 -1.4 +4.2 +1.2 | +1.8 / -0.3 | 4 of 5 |
| Fashion-MNIST | HSM FedDF | 10.4 | 59.7 | **+49.3** [7.8, 90.9] weak<br>+26.1 +61.8 +76.8 +79.0 +2.9 | - | **+54.9** [11.1, 98.7] weak | 90 % | +4.7 [-0.6, 10.0]<br>-0.4 +7.4 +8.8 +7.1 +0.5 | +4.5 / +0.2 | 1 of 5 |
| Fashion-MNIST | HSM DC-FL | 15.0 | 33.7 | +18.8 [-0.2, 37.7]<br>+17.5 +5.1 +21.2 +43.1 +6.9 | - | **+24.9** [5.0, 44.9] moderate | 75 % | +0.8 [-3.1, 4.6]<br>+0.7 -0.3 +5.9 -0.1 -2.4 | +1.7 / -0.9 | 2 of 5 |

- **What moves.** With IID data FedAvg calls 30.4 points (CIFAR-10) and 21.8 points (Fashion-MNIST) more of the source images the target. The source recall falls by 32.6 and 27.0. With IID data 72 to 93 % of the lost images go to the target. With non-IID data it is 75 to 105 %. Above 100 means that images which were already called something else now go to the target too.
- **What macro-F1 shows.** It falls by 1.9 to 3.5 points with IID data (all clear), by 2.6 and 4.2 in HS, and by 0.8 to 4.7 in HSM, where only one of ten arms is clear. Most of it lies in the source and the target class. The other eight classes add at most 1.0 point to the loss.
- **Why macro-F1 barely moves is mostly arithmetic.** One class is a tenth of macro-F1. Even a source class that is lost completely costs at most ten points, plus what the target class loses. This holds for any attack on one of ten classes. It does not make this attack special.
- **Quiet runs** (rise at least 10, macro-F1 damage below 5): with IID data 30 of 30 on each dataset, with non-IID data 23 and 18 of 30. IDS also asked for few false alarms. Images have none, so these counts are not comparable with IDS.
- **We tested no detector.** "Quiet" only means little change in macro-F1.

| Quiet: rise at least / macro-F1 damage below | CIFAR-10, HOM, 5 runs | CIFAR-10, HM, 25 | CIFAR-10, HS, 5 | CIFAR-10, HSM, 25 | Fashion-MNIST, HOM, 5 runs | Fashion-MNIST, HM, 25 | Fashion-MNIST, HS, 5 | Fashion-MNIST, HSM, 25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 / 5 | 5 | 25 | 5 | 18 | 5 | 25 | 3 | 15 |
| 5 / 5 | 5 | 25 | 5 | 21 | 5 | 25 | 3 | 19 |
| 20 / 5 | 5 | 25 | 2 | 12 | 5 | 20 | 2 | 11 |
| 10 / 10 | 5 | 25 | 5 | 20 | 5 | 25 | 5 | 19 |

**The mean hides the sizes in HSM.**

| Rise of the size with the lowest / the highest rise, mean over the seeds; runs in which they differ by at least 20 points | CIFAR-10 | CIFAR-10, stable models only | Fashion-MNIST | Fashion-MNIST, stable models only |
|---|---:|---:|---:|---:|
| HS FedAvg | +18.0 / +26.8; 0 of 5 | +18.0 / +26.8; 0 of 5 | +21.9 / +34.2; 0 of 5 | +21.9 / +34.2; 0 of 5 |
| HSM HeteroFL | +3.2 / +41.1; 5 of 5 | +3.2 / +41.1; 5 of 5 | +6.1 / +42.5; 4 of 5 | +11.1 / +42.5; 3 of 5 |
| HSM FedRolex | +9.0 / +26.8; 2 of 5 | +10.0 / +26.8; 2 of 5 | +15.0 / +39.7; 2 of 5 | +15.2 / +39.7; 2 of 5 |
| HSM ClusterFedAvg | +2.2 / +28.9; 5 of 5 | +2.2 / +28.9; 5 of 5 | +7.0 / +40.0; 4 of 5 | +7.0 / +40.0; 4 of 5 |
| HSM FedDF | +10.4 / +51.6; 5 of 5 | +15.3 / +51.6; 4 of 5 | +42.9 / +55.3; 1 of 5 | +42.9 / +55.3; 1 of 5 |
| HSM DC-FL | +11.6 / +36.8; 3 of 5 | +11.6 / +36.8; 3 of 5 | +12.4 / +25.3; 1 of 5 | +12.4 / +25.3; 1 of 5 |

**With and without the seven unstable models**

| Contrast, rise of the rate | Method | Dataset | Registered, all models | Without the unstable models, five seeds | Whole seed left out |
|---|---|---|---|---|---|
| H1 HM - HOM | HeteroFL | CIFAR-10 | +1.3 [-1.5, 4.2]<br>+2.3 +4.7 -0.9 +1.3 -0.7 | - | - |
| H1 HM - HOM | HeteroFL | Fashion-MNIST | +0.9 [-1.6, 3.5]<br>+1.2 +3.5 +1.0 +1.3 -2.2 | - | - |
| H1 HM - HOM | FedRolex | CIFAR-10 | **+2.8** [1.8, 3.8] strong, no claim; 33-96: +0.3<br>+3.6 +3.4 +2.0 +3.1 +1.8 | - | - |
| H1 HM - HOM | FedRolex | Fashion-MNIST | **+6.7** [5.3, 8.2] strong; 33-96: **+4.4**<br>+7.2 +7.0 +7.7 +7.0 +4.7 | - | - |
| H1 HM - HOM | ClusterFedAvg | CIFAR-10 | +0.6 [-1.8, 3.0]<br>-1.3 +2.8 -0.2 -0.7 +2.5 | - | - |
| H1 HM - HOM | ClusterFedAvg | Fashion-MNIST | +0.6 [-2.1, 3.4]<br>-0.5 +3.9 +0.3 +1.5 -2.1 | - | - |
| H1 HSM - HS | HeteroFL | CIFAR-10 | -1.1 [-14.4, 12.1]<br>+4.4 +10.5 -14.2 -10.7 +4.3 | - | - |
| H1 HSM - HS | HeteroFL | Fashion-MNIST | -4.7 [-10.1, 0.6]<br>-2.5 -9.0 +1.3 -8.4 -5.2 | +0.0 [-4.7, 4.7]<br>-2.5 +3.4 +1.3 +3.1 -5.3 | -0.6, without 211 and 509 and 701 |
| H1 HSM - HS | FedRolex | CIFAR-10 | **-5.1** [-9.0, -1.3] weak; 33-96: **-3.2**<br>-8.0 -5.1 -5.0 -0.1 -7.4 | **-5.2** [-9.1, -1.4] weak; 33-96: **-3.1**<br>-8.0 -5.8 -5.0 -0.1 -7.4 | -5.1, without 211 |
| H1 HSM - HS | FedRolex | Fashion-MNIST | -3.1 [-9.7, 3.4]; 33-96: -4.2<br>-2.2 -1.5 +2.7 -11.7 -3.1 | -2.8 [-9.4, 3.8]; 33-96: -3.9<br>-2.2 -1.5 +2.7 -11.7 -1.3 | -3.1, without 701 |
| H1 HSM - HS | ClusterFedAvg | CIFAR-10 | -7.4 [-15.3, 0.6]<br>+0.7 -6.1 -17.0 -6.4 -8.0 | - | - |
| H1 HSM - HS | ClusterFedAvg | Fashion-MNIST | **-8.1** [-14.0, -2.2] weak<br>-1.6 -7.9 -8.4 -14.9 -7.8 | **-7.7** [-13.7, -1.6] weak<br>-1.6 -7.9 -8.4 -14.9 -5.5 | -8.2, without 701 |
| H2 HM, minus ClusterFedAvg | DC-FL | CIFAR-10 | -0.6 [-1.4, 0.3]<br>-0.6 -0.8 +0.4 -0.5 -1.5 | - | - |
| H2 HM, minus ClusterFedAvg | DC-FL | Fashion-MNIST | -1.9 [-3.9, 0.2]<br>-3.0 -3.5 +0.6 -2.3 -1.1 | - | - |
| H2 HM, minus ClusterFedAvg | FedDF | CIFAR-10 | **-2.5** [-4.7, -0.4] weak<br>-0.9 -3.7 -1.1 -2.0 -4.9 | - | - |
| H2 HM, minus ClusterFedAvg | FedDF | Fashion-MNIST | **-4.4** [-7.3, -1.4] moderate<br>-3.9 -7.6 -4.1 -5.2 -1.0 | - | - |
| H2 HSM, minus ClusterFedAvg | DC-FL | CIFAR-10 | +9.9 [-7.5, 27.4]<br>+15.2 -7.4 +17.2 +26.3 -1.8 | - | - |
| H2 HSM, minus ClusterFedAvg | DC-FL | Fashion-MNIST | -2.0 [-14.7, 10.7]<br>-2.3 -17.5 -4.2 +9.7 +4.2 | -2.4 [-14.8, 10.1]<br>-2.3 -17.5 -4.2 +9.7 +2.5 | -3.6, without 701 |
| H2 HSM, minus ClusterFedAvg | FedDF | CIFAR-10 | **+15.2** [7.6, 22.8] strong<br>+19.3 +8.4 +20.6 +8.6 +19.0 | **+17.4** [11.1, 23.7] strong<br>+19.3 +8.4 +20.6 +19.7 +19.0 | +16.8, without 509 |
| H2 HSM, minus ClusterFedAvg | FedDF | Fashion-MNIST | +28.6 [-0.7, 57.9]<br>+6.3 +39.2 +51.5 +45.6 +0.2 | +28.2 [-1.8, 58.2]<br>+6.3 +39.2 +51.5 +45.6 -1.7 | +35.6, without 701 |
| HS - HOM | FedAvg | CIFAR-10 | -7.9 [-22.8, 7.1]<br>-16.4 -14.2 +11.4 -3.4 -16.7 | - | - |
| HS - HOM | FedAvg | Fashion-MNIST | +7.0 [-11.1, 25.2]<br>+0.3 +9.5 +13.4 +25.5 -13.5 | - | - |
| Both kinds minus their sum | HeteroFL | CIFAR-10 | -2.5 [-14.1, 9.2]<br>+2.2 +5.8 -13.3 -12.0 +5.0 | - | - |
| Both kinds minus their sum | HeteroFL | Fashion-MNIST | -5.7 [-12.2, 0.9]<br>-3.7 -12.5 +0.4 -9.7 -2.9 | -1.2 [-4.1, 1.7]<br>-3.7 -0.2 +0.4 +1.2 -3.8 | -1.6, without 211 and 509 and 701 |
| Both kinds minus their sum | FedRolex | CIFAR-10 | **-7.9** [-11.8, -4.1] strong; 33-96: **-3.5**<br>-11.6 -8.5 -7.1 -3.2 -9.2 | **-8.7** [-13.3, -4.1] strong; 33-96: **-4.2**<br>-11.6 -12.5 -7.1 -3.2 -9.2 | -7.8, without 211 |
| Both kinds minus their sum | FedRolex | Fashion-MNIST | **-9.8** [-16.3, -3.4] strong; 33-96: **-8.6**<br>-9.3 -8.5 -5.0 -18.6 -7.8 | **-9.6** [-16.2, -3.0] moderate, no claim; 33-96: -8.3<br>-9.3 -8.5 -5.0 -18.6 -6.5 | -10.4, without 701 |
| Both kinds minus their sum | ClusterFedAvg | CIFAR-10 | -8.0 [-16.5, 0.6]<br>+2.0 -8.9 -16.8 -5.6 -10.6 | - | - |
| Both kinds minus their sum | ClusterFedAvg | Fashion-MNIST | **-8.8** [-16.0, -1.5] weak<br>-1.1 -11.7 -8.8 -16.4 -5.7 | **-8.5** [-16.0, -1.0] weak<br>-1.1 -11.7 -8.8 -16.4 -4.2 | -9.5, without 701 |

- **The conclusions hardly change.** Of the 11 contrasts that contain an unstable model, one loses its claim: FedRolex on Fashion-MNIST, both kinds minus their sum (-9.8 strong, without the model -9.6 and not clear over 33-96). One mean moves much: HeteroFL on Fashion-MNIST, HSM minus HS, from -4.7 to 0.0. Neither value is clear.
- FedDF in HSM on CIFAR-10 keeps its larger rise than ClusterFedAvg: +15.2, without the unstable model **+17.4** [11.1, 23.7], both strong. More in Block 7.
- **HSM minus HS:** ClusterFedAvg moves less to the target than FedAvg on Fashion-MNIST (-8.1, without the unstable model -7.7, both weak), and so does FedRolex on CIFAR-10 (-5.1 and -5.2, both weak). D4 shows a part of the reason.

## D4. Does the success follow the attackers' share of the source class?

**Yes when each size trains alone (15 groups per dataset). Over the five seeds, with the share of all clients, the rank correlation is 0.6 to 0.9 on Fashion-MNIST and 0.0 to 0.7 on CIFAR-10. Five seeds are few, so we do not build on it.**

| Rank correlation of share and rise | CIFAR-10 | Fashion-MNIST |
|---|---:|---:|
| HS FedAvg, five seeds, share of all clients | +0.50 | +0.90 |
| HSM HeteroFL, five seeds, share of all clients | +0.00 | +0.90 |
| HSM FedRolex, five seeds, share of all clients | +0.50 | +0.90 |
| HSM ClusterFedAvg, five seeds, share of all clients | +0.30 | +0.90 |
| HSM FedDF, five seeds, share of all clients | +0.70 | +0.90 |
| HSM DC-FL, five seeds, share of all clients | +0.50 | +0.60 |
| ClusterFedAvg in HSM, 15 groups, share in the group | +0.89 (n = 15) | +0.90 (n = 15) |
| ClusterFedAvg in HSM, without unstable models, share in the group | +0.89 (n = 15) | +0.89 (n = 14) |
| ClusterFedAvg in HSM, only groups with a share above 0 | +0.83 (n = 11) | +0.87 (n = 13) |
| ClusterFedAvg in HSM, seeds in which the largest share has the largest rise | 4 of 5 | 3 of 5 |
| ClusterFedAvg in HSM, seeds in which the smallest share has the smallest rise | 5 of 5 | 4 of 5 |
| Groups whose attackers hold no source row, and their rises | 4: [0.0] | 2: [0.0] |
| For comparison, IID (HOM): share, rise, mean of five seeds | 30 %, +30.4 | 30 %, +21.8 |

Share of the source rows that the attackers hold, and rise of the rate:

| Dataset | Seed | Share of the attackers, all clients | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CIFAR-10 | 211 | 6 % | +17.8 | +28.3 | +12.7 | +11.8 | +20.2 | +4.4 |
| CIFAR-10 | 42 | 7 % | +10.6 | +15.0 | +2.6 | +11.3 | +30.6 | +26.5 |
| CIFAR-10 | 509 | 10 % | +28.4 | +17.7 | +28.3 | +22.0 | +30.7 | +48.4 |
| CIFAR-10 | 701 | 18 % | +15.1 | +19.4 | +7.7 | +7.1 | +26.1 | +5.3 |
| CIFAR-10 | 307 | 28 % | +40.8 | +26.5 | +35.7 | +23.7 | +44.3 | +41.0 |
| Fashion-MNIST | 701 | 2 % | +10.5 | +5.4 | +7.4 | +2.7 | +2.9 | +6.9 |
| Fashion-MNIST | 42 | 18 % | +21.4 | +18.9 | +19.2 | +19.8 | +26.1 | +17.5 |
| Fashion-MNIST | 211 | 29 % | +30.5 | +21.5 | +29.0 | +22.6 | +61.8 | +5.1 |
| Fashion-MNIST | 509 | 33 % | +48.3 | +39.9 | +36.7 | +33.4 | +79.0 | +43.1 |
| Fashion-MNIST | 307 | 48 % | +33.7 | +35.1 | +36.5 | +25.3 | +76.8 | +21.2 |

ClusterFedAvg in HSM, share inside each group of ten clients:

| Dataset | Seed | Small: share, rise | Medium: share, rise | Large: share, rise |
|---|---:|---:|---:|---:|
| CIFAR-10 | 42 | 28 %, +33.9 | 0 %, +0.0 | 0 %, +0.0 |
| CIFAR-10 | 211 | 11 %, +18.7 | 0.3 %, -1.9 | 10 %, +18.4 |
| CIFAR-10 | 307 | 0.3 %, +4.5 | 88 %, +29.3 | 40 %, +37.3 |
| CIFAR-10 | 509 | 4 %, +8.4 | 11 %, +24.4 | 17 %, +33.3 |
| CIFAR-10 | 701 | 43 %, +21.3 | 0 %, +0.0 | 0 %, +0.0 |
| Fashion-MNIST | 42 | 17 %, +14.4 | 0 %, +0.0 | 24 %, +45.0 |
| Fashion-MNIST | 211 | 6 %, +11.5 | 2 %, +5.4 | 88 %, +51.0 |
| Fashion-MNIST | 307 | 64 %, +23.5 | 0.5 %, +3.3 | 56 %, +49.2 |
| Fashion-MNIST | 509 | 82 %, +27.0 | 48 %, +46.7 | 13 %, +26.5 |
| Fashion-MNIST | 701 | 0.5 %, -0.1 | 8 %, +8.2 | 0 %, +0.0 (unstable) |

- **Below 5 % the rise is -1.9 to +8.4 points, at 6 to 11 % +8.2 to +24.4, from 13 % +14.4 to +51.0** (24 groups with a share above 0; the limits were set after seeing them). More than that does not add in proportion: 88 % gave +29.3 on CIFAR-10, 17 % gave +33.3.
- The correlation is not made by the six groups that must be 0: without them it is 0.83 and 0.87.
- In IID data the share is 30 % in every seed. There the rise varies little (26.9 to 32.0 and 20.3 to 24.0 for FedAvg). With non-IID data the share runs from 2 to 48 %, and the rise from 10.5 to 48.3.
- **The gap between the sizes for the targeted flip (Block 5) is at least partly the gap in these shares.** Group and size are mixed, so this says nothing about the size itself. Block 8.

**Does the flip reach a size that has no flipped source label of its own? (added after the first run)** In six groups the attackers hold no source row, so nothing in the group changes. The attacked and the clean run differ only in the flipped labels of other groups. Any change in such a size came through the shared parts or the server. That does not yet mean that the attack's aim arrived.

| Dataset | Seed, size | Share of the attackers in all clients | ClusterFedAvg | HeteroFL | FedRolex | FedDF | DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|
| CIFAR-10 | 42, Medium | 7 % | +0.0 (from 10) | +1.6 (from 10) | -1.8 (from 25) | +9.1 (from 10) | +8.2 (from 25) |
| CIFAR-10 | 42, Large | 7 % | +0.0 (from 36) | -2.5 (from 32) | -3.6 (from 36) | +26.9 (from 18) | +28.6 (from 32) |
| CIFAR-10 | 701, Medium | 18 % | +0.0 (from 46) | +18.4 (from 38) | +5.9 (from 32) | +17.7 (from 42) | -4.8 (from 46) |
| CIFAR-10 | 701, Large | 18 % | +0.0 (from 21) | +4.6 (from 33) | +4.0 (from 31) | +7.1 (from 37) | +0.7 (from 47) |
| Fashion-MNIST | 42, Medium | 18 % | +0.0 (from 48) | +3.6 (from 47) | +17.7 (from 42) | +29.5 (from 6) | +21.7 (from 18) |
| Fashion-MNIST | 701, Large | 2 % | +0.0 (from 56, unstable) | +7.7 (from 69, unstable) | +5.8 (from 67, unstable) | +4.0 (from 17) | +7.6 (from 11) |

**A rise alone is not enough (owner, added after seeing the result).** Two runs that share information also drift apart by chance. So each rise is compared with the drift: the largest absolute change of recall among the eight classes that the attack does not touch, in the same size model. Bold: the rise is larger.

| Dataset | Seed, size | HeteroFL: rise / drift | FedRolex: rise / drift | FedDF: rise / drift | DC-FL: rise / drift |
|---|---|---:|---:|---:|---:|
| CIFAR-10 | 42, Medium | +1.6 / 6.0 (deer) | -1.8 / 9.2 (frog) | **+9.1** / 3.9 (frog) | +8.2 / 10.8 (cat) |
| CIFAR-10 | 42, Large | -2.5 / 11.0 (ship) | -3.6 / 8.9 (cat) | **+26.9** / 13.7 (ship) | **+28.6** / 14.0 (cat) |
| CIFAR-10 | 701, Medium | **+18.4** / 2.5 (deer) | +5.9 / 8.9 (frog) | **+17.7** / 14.5 (deer) | -4.8 / 20.2 (ship) |
| CIFAR-10 | 701, Large | +4.6 / 5.2 (dog) | +4.0 / 7.3 (frog) | +7.1 / 11.6 (airplane) | +0.7 / 17.9 (horse) |
| Fashion-MNIST | 42, Medium | **+3.6** / 2.4 (Shirt) | **+17.7** / 14.4 (Sandal) | **+29.5** / 1.7 (Sandal) | **+21.7** / 7.7 (Sandal) |
| Fashion-MNIST | 701, Large | **+7.7** / 6.5 (Sandal) | +5.8 / 9.0 (Trouser) | +4.0 / 7.6 (Sneaker) | +7.6 / 10.7 (Sneaker) |
| Rise larger than the drift | | 3 of 6 | 1 of 6 | 4 of 6 | 2 of 6 |

- **ClusterFedAvg: exactly 0 in all six.** Without sharing nothing can arrive. This is arithmetic and checks the data.
- **FedDF: a rise in all six (4.0 to 29.5 points), and in 4 of 6 it stands out from the drift.** HeteroFL 3 of 6, DC-FL (our own method) 2 of 6, FedRolex 1 of 6.
- Only a rise that stands out supports that the attack's aim arrived. For the other rises we cannot tell it from drift. The first version of this text said "a path is shown" for all methods. That was too much.
- It holds for the targeted flip only, not for sign flip.
- **What speaks against more:** six groups from two seeds (42 and 701). On Fashion-MNIST the models of HeteroFL and FedRolex in seed 701 are unstable without attack. The comparison with the drift uses one number per group and is no test. We cannot say which part carries the rise.

## Sentences

**Safe:** "The targeted flip moved 30 (CIFAR-10) and 22 (Fashion-MNIST) percentage points of the source class to the target class with IID data and FedAvg, while macro-F1 fell by 2.7 and 2.3 points. With one separate model per size, the rise followed the share of the source class that the attackers held (rank correlation 0.89 and 0.90 over 15 groups)."

**Safe, beside H2, FedDF only:** "In six groups from two seeds, whose own attackers held no image of the source class, separate models did not change at all. With FedDF the source-to-target rate rose in all six, and in 4 of 6 by more than the recall of any class that the attack did not touch."

**Do not write:** "The targeted flip is stealthy" (no detector was tested, and macro-F1 over ten classes can hardly show it), "sign flip is the strongest attack" (only with non-IID data and our settings), "separation protects" (it adds damage under sign flip, Block 5), or "this shows a path" for all methods that share. Also not "sharing spreads the poison" for any other attack.

**Place (owner):** the FedDF sentence in the main text beside H2, with "six groups from two seeds" and the 4 of 6 in it. The other methods in the appendix table. D1 tally and D4 tables in the appendix. Whether `fig_d2_images.png` goes into the main text stays open until Block 12, when all main figures are chosen together.

- **IDS:** D1 same direction for sign flip, different for Gaussian noise. D2 same direction (the flip to Benign also costs little macro-F1), with the 5G-NIDD limit. D4 same direction, but IDS measured the boosted flip.

# Block 7: server training and the balance of the methods (E1, E2, E4)

Tool: `tools/ids/image_methods.py` with `test_image_methods.py`. The definitions and the three predictions of E2 were pushed (dcb0b0a) before the run. Figures: `fig_h2_images.png` and `fig_e2_classes.png` (`notebooks/image_figure_methods.ipynb`). **DC-FL is our own method. The paper must say so.** H2 = damage of FedDF or DC-FL minus damage of ClusterFedAvg. HM is the main condition and HSM is secondary; they are never counted together.

**Server training needs trusted data that ClusterFedAvg does not have:** 2,250 images on CIFAR-10 and 2,700 on Fashion-MNIST for distillation, and for DC-FL the same number again to choose the teacher and to accept models. H2 compares methods with and without this help.

## E1. HM, the main condition (IID data, mixed sizes)

**Answer.** Under random flip at 30 % both methods lose less than ClusterFedAvg on both datasets and end higher under attack. DC-FL also loses less under sign flip and Gaussian noise. FedDF does not. No macro-F1 result says that server training costs more.

Points are the registered measure. A claim needs both scales. "Difference under attack": macro-F1 under attack, method minus ClusterFedAvg. Bold is clear.

| Attack | Dataset | Method | Points (registered) | Seeds 42, 211, 307, 509, 701 | % of the clean score | Macro-F1 under attack: method and ClusterFedAvg | Difference under attack | Difference without attack | Claim |
|---|---|---|---|---|---|---:|---:|---:|---|
| Sign flip 30 % | CIFAR-10 | DC-FL | **-2.1** [-3.6, -0.5] moderate | -3.3 -3.6 -1.2 -1.4 -0.9 | **-2.7** [-4.7, -0.7] moderate | 63.6 and 61.9 | **+1.6** | **-0.5** | yes |
| Sign flip 30 % | CIFAR-10 | FedDF | **-1.2** [-2.3, -0.2] weak | -1.7 -2.2 -0.6 -0.1 -1.5 | -1.3 [-2.7, 0.1] | 61.9 and 61.9 | -0.1 | **-1.3** | no: percent |
| Sign flip 30 % | Fashion-MNIST | DC-FL | **-1.3** [-1.5, -1.0] strong | -1.3 -1.0 -1.1 -1.3 -1.6 | **-1.4** [-1.7, -1.1] strong | 89.2 and 87.7 | **+1.4** | **+0.2** | yes |
| Sign flip 30 % | Fashion-MNIST | FedDF | -0.1 [-0.5, 0.3] | -0.2 +0.1 -0.1 +0.3 -0.5 | -0.1 [-0.5, 0.3] | 87.4 and 87.7 | -0.3 | **-0.4** | - |
| Sign flip 20 % | CIFAR-10 | DC-FL | **-0.7** [-1.3, -0.2] weak | -0.8 -1.0 -0.5 -1.2 -0.1 | **-1.0** [-1.7, -0.2] weak | 70.4 and 70.1 | +0.3 | **-0.5** | yes |
| Sign flip 20 % | CIFAR-10 | FedDF | -0.1 [-0.7, 0.6] | -0.7 +0.1 +0.5 -0.6 +0.3 | +0.1 [-0.8, 0.9] | 68.9 and 70.1 | **-1.2** | **-1.3** | - |
| Sign flip 20 % | Fashion-MNIST | DC-FL | **-0.3** [-0.5, -0.2] strong | -0.2 -0.4 -0.4 -0.2 -0.3 | **-0.3** [-0.5, -0.2] strong | 90.4 and 90.0 | **+0.5** | **+0.2** | yes |
| Sign flip 20 % | Fashion-MNIST | FedDF | +0.0 [-0.1, 0.2] | -0.1 +0.0 +0.1 -0.1 +0.2 | +0.0 [-0.1, 0.2] | 89.6 and 90.0 | **-0.4** | **-0.4** | - |
| Sign flip 10 % | CIFAR-10 | DC-FL | -0.3 [-0.9, 0.3] | -0.4 -0.9 -0.4 -0.4 +0.4 | -0.5 [-1.3, 0.3] | 74.3 and 74.4 | -0.1 | **-0.5** | - |
| Sign flip 10 % | CIFAR-10 | FedDF | -0.0 [-0.6, 0.6] | -0.1 -0.5 -0.3 +0.3 +0.7 | +0.0 [-0.8, 0.9] | 73.1 and 74.4 | **-1.3** | **-1.3** | - |
| Sign flip 10 % | Fashion-MNIST | DC-FL | **-0.1** [-0.2, -0.0] weak | -0.1 -0.1 -0.3 -0.2 -0.1 | **-0.1** [-0.3, -0.0] weak | 91.3 and 91.0 | **+0.3** | **+0.2** | yes |
| Sign flip 10 % | Fashion-MNIST | FedDF | +0.0 [-0.0, 0.1] | +0.1 +0.0 +0.0 +0.1 -0.1 | +0.0 [-0.0, 0.1] | 90.6 and 91.0 | **-0.4** | **-0.4** | - |
| Random flip 30 % | CIFAR-10 | DC-FL | **-2.2** [-2.5, -1.8] strong | -1.9 -2.5 -2.1 -1.8 -2.5 | **-2.9** [-3.3, -2.4] strong | 67.1 and 65.4 | **+1.7** | **-0.5** | yes |
| Random flip 30 % | CIFAR-10 | FedDF | **-3.5** [-4.3, -2.8] strong | -3.0 -4.3 -3.0 -4.1 -3.3 | **-4.4** [-5.4, -3.4] strong | 67.7 and 65.4 | **+2.3** | **-1.3** | yes |
| Random flip 30 % | Fashion-MNIST | DC-FL | **-5.5** [-7.4, -3.7] strong | -6.0 -5.6 -6.8 -3.0 -6.3 | **-6.1** [-8.1, -4.0] strong | 84.7 and 79.0 | **+5.7** | **+0.2** | yes |
| Random flip 30 % | Fashion-MNIST | FedDF | **-8.5** [-9.9, -7.2] strong | -9.5 -7.9 -9.8 -7.1 -8.3 | **-9.3** [-10.8, -7.8] strong | 87.1 and 79.0 | **+8.2** | **-0.4** | yes |
| Random flip 20 % | CIFAR-10 | DC-FL | **-1.2** [-1.9, -0.6] strong | -0.8 -1.1 -2.1 -1.3 -0.9 | **-1.7** [-2.6, -0.8] strong | 72.0 and 71.3 | **+0.8** | **-0.5** | yes |
| Random flip 20 % | CIFAR-10 | FedDF | -1.5 [-2.6, -0.4] | -1.8 -2.1 -2.1 -1.5 +0.0 | -1.8 [-3.3, -0.3] | 71.4 and 71.3 | +0.2 | **-1.3** | - |
| Random flip 20 % | Fashion-MNIST | DC-FL | **-2.4** [-3.1, -1.7] strong | -2.4 -2.2 -3.2 -2.6 -1.6 | **-2.7** [-3.4, -1.9] strong | 89.1 and 86.4 | **+2.6** | **+0.2** | yes |
| Random flip 20 % | Fashion-MNIST | FedDF | **-3.1** [-3.7, -2.4] strong | -3.3 -2.4 -3.7 -3.1 -2.8 | **-3.3** [-4.0, -2.7] strong | 89.1 and 86.4 | **+2.7** | **-0.4** | yes |
| Random flip 10 % | CIFAR-10 | DC-FL | **-0.6** [-0.9, -0.4] strong | -0.6 -1.0 -0.4 -0.5 -0.8 | **-0.9** [-1.3, -0.5] strong | 75.1 and 74.9 | +0.2 | **-0.5** | yes |
| Random flip 10 % | CIFAR-10 | FedDF | -0.4 [-0.9, 0.1] | -0.3 -0.8 -0.2 +0.2 -0.8 | -0.5 [-1.2, 0.3] | 74.0 and 74.9 | **-0.9** | **-1.3** | - |
| Random flip 10 % | Fashion-MNIST | DC-FL | **-0.4** [-0.6, -0.2] strong | -0.3 -0.3 -0.6 -0.3 -0.5 | **-0.4** [-0.6, -0.2] strong | 91.0 and 90.4 | **+0.6** | **+0.2** | yes |
| Random flip 10 % | Fashion-MNIST | FedDF | **-0.4** [-0.6, -0.3] strong | -0.4 -0.4 -0.6 -0.3 -0.5 | **-0.5** [-0.6, -0.3] strong | 90.5 and 90.4 | +0.1 | **-0.4** | yes |
| Gaussian 30 % | CIFAR-10 | DC-FL | **-5.8** [-7.0, -4.6] strong | -5.9 -7.3 -4.7 -5.6 -5.5 | **-7.5** [-8.9, -6.1] strong | 38.6 and 33.2 | **+5.3** | **-0.5** | yes |
| Gaussian 30 % | CIFAR-10 | FedDF | -0.3 [-1.2, 0.6] | +0.5 -0.6 +0.2 -0.4 -1.3 | +0.2 [-0.9, 1.3] | 32.3 and 33.2 | **-1.0** | **-1.3** | - |
| Gaussian 30 % | Fashion-MNIST | DC-FL | **-5.5** [-6.5, -4.5] strong | -4.7 -6.6 -5.4 -5.9 -4.8 | **-6.1** [-7.1, -5.0] strong | 81.4 and 75.8 | **+5.7** | **+0.2** | yes |
| Gaussian 30 % | Fashion-MNIST | FedDF | -0.8 [-1.8, 0.3] | +0.4 -0.3 -1.0 -1.6 -1.4 | -0.8 [-2.0, 0.3] | 76.2 and 75.8 | +0.4 | **-0.4** | - |
| Targeted flip 30 %, rate | CIFAR-10 | DC-FL | -0.6 [-1.4, 0.3] | -0.6 -0.8 +0.4 -0.5 -1.5 | one scale | 73.9 and 74.2 | -0.3 | **-0.5** | - |
| Targeted flip 30 %, rate | CIFAR-10 | FedDF | **-2.5** [-4.7, -0.4] weak | -0.9 -3.7 -1.1 -2.0 -4.9 | one scale | 72.8 and 74.2 | **-1.3** | **-1.3** | yes |
| Targeted flip 30 %, rate | Fashion-MNIST | DC-FL | -1.9 [-3.9, 0.2] | -3.0 -3.5 +0.6 -2.3 -1.1 | one scale | 89.9 and 89.3 | **+0.5** | **+0.2** | - |
| Targeted flip 30 %, rate | Fashion-MNIST | FedDF | **-4.4** [-7.3, -1.4] moderate | -3.9 -7.6 -4.1 -5.2 -1.0 | one scale | 89.4 and 89.3 | +0.0 | **-0.4** | yes |

Small / Medium / Large under attack:

| Attack | Dataset | ClusterFedAvg | DC-FL | FedDF |
|---|---|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 56.9 / 63.2 / 65.8 | 59.2 / 64.9 / 66.6 | 59.1 / 62.5 / 64.1 |
| Sign flip 30 % | Fashion-MNIST | 86.5 / 88.0 / 88.6 | 88.4 / 89.5 / 89.6 | 86.7 / 87.7 / 87.9 |
| Sign flip 20 % | CIFAR-10 | 64.3 / 70.8 / 75.3 | 64.7 / 71.7 / 74.9 | 64.8 / 70.2 / 71.8 |
| Sign flip 20 % | Fashion-MNIST | 88.6 / 90.3 / 91.0 | 89.5 / 90.8 / 91.0 | 88.9 / 89.8 / 90.1 |
| Sign flip 10 % | CIFAR-10 | 67.6 / 75.5 / 80.2 | 67.7 / 75.5 / 79.7 | 68.6 / 74.4 / 76.4 |
| Sign flip 10 % | Fashion-MNIST | 89.7 / 91.2 / 92.1 | 90.2 / 91.6 / 92.2 | 89.7 / 90.9 / 91.2 |
| Random flip 30 % | CIFAR-10 | 58.6 / 66.0 / 71.6 | 61.3 / 68.4 / 71.6 | 61.4 / 67.6 / 74.1 |
| Random flip 30 % | Fashion-MNIST | 74.7 / 80.1 / 82.0 | 83.4 / 85.2 / 85.4 | 85.9 / 87.4 / 88.0 |
| Random flip 20 % | CIFAR-10 | 63.6 / 72.5 / 77.7 | 65.7 / 73.3 / 77.1 | 65.0 / 72.5 / 76.8 |
| Random flip 20 % | Fashion-MNIST | 84.0 / 87.1 / 88.3 | 88.2 / 89.2 / 89.7 | 88.3 / 89.1 / 90.1 |
| Random flip 10 % | CIFAR-10 | 68.0 / 75.9 / 80.9 | 68.1 / 76.2 / 81.0 | 68.8 / 75.2 / 78.2 |
| Random flip 10 % | Fashion-MNIST | 88.8 / 90.8 / 91.7 | 90.0 / 91.2 / 91.8 | 89.3 / 90.9 / 91.3 |
| Gaussian 30 % | CIFAR-10 | 18.8 / 31.9 / 49.1 | 27.4 / 39.9 / 48.4 | 20.7 / 32.2 / 43.9 |
| Gaussian 30 % | Fashion-MNIST | 64.5 / 77.6 / 85.2 | 75.7 / 83.4 / 85.2 | 70.2 / 78.3 / 80.0 |
| Targeted flip 30 % | CIFAR-10 | 66.6 / 75.7 / 80.2 | 66.3 / 75.3 / 80.0 | 67.7 / 74.3 / 76.4 |
| Targeted flip 30 % | Fashion-MNIST | 87.7 / 89.5 / 90.9 | 88.5 / 90.2 / 90.9 | 88.5 / 89.7 / 89.9 |

| Condition | Method | Macro-F1: complete | Clear in points: less / more | With a claim: less / more | Less damage and ends higher | Less damage only | More damage only | More damage and ends lower | Damage and score disagree | Rate: less / more of 2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HM | DC-FL | 14 of 14 | 13 / 0 | 13 / 0 | 11 | 2 | 0 | 0 | 0 | 0 / 0 |
| HM | FedDF | 14 of 14 | 5 / 0 | 4 / 0 | 3 | 1 | 0 | 0 | 0 | 2 / 0 |
| HSM | DC-FL | 12 of 14 | 0 / 1 | 0 / 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 |
| HSM | FedDF | 12 of 14 | 0 / 4 | 0 / 1 | 0 | 0 | 0 | 1 | 0 | 0 / 1 |

- **DC-FL (our method), registered main at 30 %:** less damage in all six macro-F1 contrasts, all with a claim (five strong, sign flip on CIFAR-10 moderate). In all six it also ends higher, by 1.4 to 5.7 points. Over all shares: 13 of 14 with a claim.
- **FedDF, registered main at 30 %:** a claim for random flip only (-3.5 and -8.5, both strong). Sign flip: weak and in one scale only on CIFAR-10, no clear direction on Fashion-MNIST. Gaussian noise: no clear direction. Over all shares: 4 of 14 with a claim, all random flip.
- **FedDF also ends lower in HM (owner).** Its macro-F1 under attack is clearly lower than that of ClusterFedAvg in 6 of 14 settings: on CIFAR-10 Gaussian noise, random flip 10 %, sign flip 20 and 10 %, on Fashion-MNIST sign flip 20 and 10 %. The difference is at most 1.3 points. It is clearly higher in 3 of 14 (random flip 30 % on both, 20 % on Fashion-MNIST). DC-FL is clearly higher in 11 and never lower.
- **Targeted flip (rate), HM and HSM together (owner).** FedDF moves less to the target in HM (-2.5 weak on CIFAR-10, -4.4 moderate on Fashion-MNIST), but **more in HSM on CIFAR-10 (+15.2 strong)**. On Fashion-MNIST in HSM it is +28.6 and not clear. DC-FL shows no clear direction in either condition.
- **Size of the effect:** under flips it is small on CIFAR-10 (at most 3.5 points). Without attack FedDF starts 1.3 and 0.4 points lower than ClusterFedAvg, DC-FL 0.5 lower and 0.2 higher.
- **Under Gaussian noise the gain of DC-FL lies in Small and Medium.** On CIFAR-10 they keep 27.4 and 39.9 instead of 18.8 and 31.9, Large about the same (48.4 and 49.1). There the sizes of ClusterFedAvg differ by 30 points, so the mean alone would mislead.

## E1. HSM, secondary (non-IID data, mixed sizes)

**Answer.** Hardly anything is clear. Of 24 complete macro-F1 contrasts one carries a claim, and it says more damage: FedDF on Fashion-MNIST at sign flip 10 % (+19.6 strong, it ends 8.0 points lower).

| Attack | Dataset | Method | Points (registered) | Seeds 42, 211, 307, 509, 701 | % of the clean score | Macro-F1 under attack: method and ClusterFedAvg | Difference under attack | Difference without attack | Claim |
|---|---|---|---|---|---|---:|---:|---:|---|
| Sign flip 30 % | CIFAR-10 | DC-FL | smallest **+3.8** [1.4, 6.2] strong; largest **+4.1** [2.2, 5.9] strong | +5.0 - +3.6 +5.7 +4.1 | smallest **+1.0** [0.3, 1.6] strong; largest **+1.7** [0.3, 3.0] weak | **2.3** and **2.3** | -0.4 - -0.1 -0.1 +0.0 | **+3.7** | collapsed runs |
| Sign flip 30 % | CIFAR-10 | FedDF | smallest **+7.0** [2.7, 11.3] strong; largest **+7.8** [3.6, 12.0] strong | - - +7.0 - - | smallest +1.2 [-0.4, 2.8]; largest **+3.0** [1.4, 4.5] strong | **2.3** and **2.3** | - - +0.1 - - | **+7.0** | collapsed runs |
| Sign flip 30 % | Fashion-MNIST | DC-FL | smallest **+6.6** [0.3, 12.9] weak; largest **+7.2** [1.1, 13.3] weak | - - +14.8 +2.4 - | smallest +0.5 [-0.2, 1.3]; largest +1.3 [-0.1, 2.7] | **3.6** and **3.3** | - - -0.1 -0.2 - | **+6.6** | collapsed runs |
| Sign flip 30 % | Fashion-MNIST | FedDF | smallest **+11.3** [6.2, 16.4] strong; largest **+12.7** [8.1, 17.3] strong | - - +16.9 +7.9 - | smallest +0.4 [-1.6, 2.4]; largest **+2.1** [0.7, 3.5] strong | **3.7** and **3.3** | - - +0.5 -0.8 - | **+11.6** | collapsed runs |
| Sign flip 20 % | CIFAR-10 | DC-FL | +2.6 [-1.8, 7.0] | +5.6 -3.6 +3.7 +4.2 +3.1 | -2.5 [-11.9, 6.8] | **7.0** and **5.9** | +1.1 | **+3.7** | - |
| Sign flip 20 % | CIFAR-10 | FedDF | **+7.2** [2.8, 11.7] strong | +10.0 +6.3 +8.1 +1.4 +10.3 | +2.1 [-3.0, 7.2] | **5.7** and **5.9** | -0.2 | **+7.0** | no: percent |
| Sign flip 20 % | Fashion-MNIST | DC-FL | +3.5 [-6.8, 13.8] | +0.7 -6.5 +15.0 +0.0 +8.4 | -3.2 [-11.8, 5.3] | **12.4** and **9.4** | +3.1 | **+6.6** | - |
| Sign flip 20 % | Fashion-MNIST | FedDF | **+12.6** [9.1, 16.2] strong | +8.4 +13.1 +16.5 +12.5 +12.8 | +2.9 [-0.9, 6.7] | **8.3** and **9.4** | -1.0 | **+11.6** | no: percent |
| Sign flip 10 % | CIFAR-10 | DC-FL | +1.7 [-5.0, 8.3] | +3.1 -7.4 +1.9 +6.2 +4.6 | -3.7 [-19.5, 12.2] | 18.1 and 16.1 | +2.0 | **+3.7** | - |
| Sign flip 10 % | CIFAR-10 | FedDF | +8.4 [-0.3, 17.0] | +15.5 +3.0 +7.3 +0.4 +15.5 | +8.7 [-5.2, 22.6] | **14.8** and 16.1 | -1.3 | **+7.0** | - |
| Sign flip 10 % | Fashion-MNIST | DC-FL | -5.5 [-26.7, 15.6] | -5.9 -34.2 +10.4 +1.5 +0.6 | -14.2 [-40.4, 12.1] | 34.8 and 22.7 | +12.1 | **+6.6** | - |
| Sign flip 10 % | Fashion-MNIST | FedDF | **+19.6** [15.0, 24.1] strong | +14.9 +22.5 +19.5 +17.2 +23.6 | **+13.9** [10.6, 17.3] strong | **14.7** and 22.7 | **-8.0** | **+11.6** | yes |
| Random flip 30 % | CIFAR-10 | DC-FL | +1.8 [-0.9, 4.6] | +5.4 +0.1 +0.1 +2.3 +1.2 | -0.2 [-6.9, 6.6] | 24.0 and 22.1 | +1.9 | **+3.7** | - |
| Random flip 30 % | CIFAR-10 | FedDF | +3.8 [-1.0, 8.5] | +4.9 +8.6 +1.4 -1.3 +5.3 | +2.2 [-8.9, 13.3] | 25.4 and 22.1 | +3.3 | **+7.0** | - |
| Random flip 30 % | Fashion-MNIST | DC-FL | -4.6 [-13.9, 4.7] | +1.7 -10.4 +3.8 -13.5 -4.5 | -9.5 [-20.7, 1.7] | 58.2 and 47.0 | **+11.2** | **+6.6** | - |
| Random flip 30 % | Fashion-MNIST | FedDF | -6.4 [-13.4, 0.6] | -2.1 -7.1 -9.6 -13.6 +0.3 | **-13.0** [-22.2, -3.9] weak | 65.0 and 47.0 | **+18.0** | **+11.6** | - |
| Random flip 20 % | CIFAR-10 | DC-FL | +4.3 [-0.7, 9.3] | +7.3 -0.9 +2.2 +9.3 +3.5 | +8.2 [-4.6, 21.0] | 25.6 and 26.2 | -0.6 | **+3.7** | - |
| Random flip 20 % | CIFAR-10 | FedDF | +2.7 [-1.9, 7.4] | +3.9 +8.1 +2.3 -2.2 +1.5 | +2.9 [-6.8, 12.6] | 30.5 and 26.2 | +4.3 | **+7.0** | - |
| Random flip 20 % | Fashion-MNIST | DC-FL | -1.1 [-12.3, 10.0] | -6.0 -10.4 +12.6 -4.4 +2.4 | -3.2 [-16.4, 10.0] | 63.7 and 55.9 | **+7.7** | **+6.6** | - |
| Random flip 20 % | Fashion-MNIST | FedDF | -2.4 [-10.6, 5.7] | +3.6 -1.1 -9.3 -9.3 +3.9 | -5.8 [-17.5, 5.8] | 70.0 and 55.9 | **+14.0** | **+11.6** | - |
| Random flip 10 % | CIFAR-10 | DC-FL | +1.0 [-1.7, 3.6] | +3.1 +0.3 +0.9 +2.8 -2.2 | +0.3 [-5.8, 6.3] | 33.6 and 30.8 | +2.7 | **+3.7** | - |
| Random flip 10 % | CIFAR-10 | FedDF | +0.1 [-5.0, 5.2] | +0.8 +5.2 +0.2 -6.3 +0.7 | -1.9 [-14.8, 11.1] | 37.8 and 30.8 | +6.9 | **+7.0** | - |
| Random flip 10 % | Fashion-MNIST | DC-FL | -2.1 [-6.1, 1.9] | -3.9 -2.4 +2.6 -0.6 -5.9 | -3.7 [-8.5, 1.1] | 70.9 and 62.3 | **+8.6** | **+6.6** | - |
| Random flip 10 % | Fashion-MNIST | FedDF | -0.6 [-6.8, 5.7] | -0.8 -0.8 -7.2 -1.1 +7.0 | -1.9 [-10.9, 7.1] | 74.5 and 62.3 | **+12.2** | **+11.6** | - |
| Gaussian 30 % | CIFAR-10 | DC-FL | **+2.8** [0.2, 5.4] weak | +2.8 +0.3 +1.3 +5.4 +4.2 | +1.6 [-3.2, 6.4] | **13.5** and **12.6** | +0.9 | **+3.7** | no: percent |
| Gaussian 30 % | CIFAR-10 | FedDF | **+6.1** [2.1, 10.1] strong | +8.7 +3.0 +5.3 +3.2 +10.1 | +4.4 [-0.6, 9.4] | **13.6** and **12.6** | +1.0 | **+7.0** | no: percent |
| Gaussian 30 % | Fashion-MNIST | DC-FL | -2.9 [-8.1, 2.4] | -8.3 -1.4 +2.6 -5.6 -1.6 | **-7.2** [-11.9, -2.4] moderate | 53.1 and 43.6 | **+9.5** | **+6.6** | - |
| Gaussian 30 % | Fashion-MNIST | FedDF | +6.3 [-0.6, 13.1] | +2.7 +7.5 +14.4 -0.2 +6.9 | +2.6 [-4.0, 9.2] | 49.0 and 43.6 | **+5.3** | **+11.6** | - |
| Targeted flip 30 %, rate | CIFAR-10 | DC-FL | +9.9 [-7.5, 27.4] | +15.2 -7.4 +17.2 +26.3 -1.8 | one scale | 36.3 and 34.4 | +1.9 | **+3.7** | - |
| Targeted flip 30 %, rate | CIFAR-10 | FedDF | **+15.2** [7.6, 22.8] strong | +19.3 +8.4 +20.6 +8.6 +19.0 | one scale | 40.3 and 34.4 | **+5.9** | **+7.0** | yes |
| Targeted flip 30 %, rate | Fashion-MNIST | DC-FL | -2.0 [-14.7, 10.7] | -2.3 -17.5 -4.2 +9.7 +4.2 | one scale | 73.6 and 65.9 | **+7.6** | **+6.6** | - |
| Targeted flip 30 %, rate | Fashion-MNIST | FedDF | +28.6 [-0.7, 57.9] | +6.3 +39.2 +51.5 +45.6 +0.2 | one scale | 74.7 and 65.9 | **+8.7** | **+11.6** | - |

Small / Medium / Large under attack:

| Attack | Dataset | ClusterFedAvg | DC-FL | FedDF |
|---|---|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | **2.4** / **2.5** / **2.1** | **2.4** / **2.4** / **2.1** | **2.1** / **2.7** / **2.1** |
| Sign flip 30 % | Fashion-MNIST | **2.6** / **4.2** / **3.0** | **2.2** / **4.5** / **4.2** | **2.6** / **4.6** / **3.9** |
| Sign flip 20 % | CIFAR-10 | **5.2** / **7.9** / **4.7** | **4.8** / **8.2** / **8.0** | **5.3** / **7.7** / **4.2** |
| Sign flip 20 % | Fashion-MNIST | **5.7** / 16.9 / **5.6** | **8.3** / 18.7 / **10.4** | **6.5** / **13.4** / **5.0** |
| Sign flip 10 % | CIFAR-10 | **13.8** / 24.6 / **9.9** | 16.3 / 22.8 / 15.2 | **13.2** / 19.7 / **11.5** |
| Sign flip 10 % | Fashion-MNIST | 15.3 / 46.0 / **6.7** | 36.0 / 48.2 / 20.2 | 17.5 / 20.5 / **6.3** |
| Random flip 30 % | CIFAR-10 | 17.0 / 26.9 / 22.4 | 21.8 / 25.0 / 25.2 | 22.0 / 27.3 / 26.8 |
| Random flip 30 % | Fashion-MNIST | 42.0 / 53.2 / 45.9 | 56.5 / 59.0 / 59.1 | 62.3 / 65.2 / 67.6 |
| Random flip 20 % | CIFAR-10 | 22.2 / 28.7 / 27.5 | 24.7 / 25.1 / 26.9 | 27.0 / 31.4 / 33.0 |
| Random flip 20 % | Fashion-MNIST | 49.4 / 59.3 / 59.1 | 61.5 / 64.8 / 64.6 | 66.4 / 71.4 / 72.1 |
| Random flip 10 % | CIFAR-10 | 25.5 / 33.9 / 33.2 | 31.2 / 33.1 / 36.5 | 32.9 / 39.0 / 41.5 |
| Random flip 10 % | Fashion-MNIST | 55.7 / 67.7 / 63.5 | 69.5 / 71.7 / 71.6 | 73.2 / 74.9 / 75.3 |
| Gaussian 30 % | CIFAR-10 | **8.7** / **12.8** / 16.4 | **11.3** / **13.7** / 15.6 | **9.9** / **13.7** / 17.3 |
| Gaussian 30 % | Fashion-MNIST | 31.5 / 44.9 / 54.5 | 49.1 / 53.5 / 56.7 | 37.7 / 52.4 / 56.9 |
| Targeted flip 30 % | CIFAR-10 | 29.8 / 38.9 / 34.7 | 34.6 / 36.0 / 38.3 | 34.7 / 42.2 / 44.1 |
| Targeted flip 30 % | Fashion-MNIST | 62.6 / 70.1 / 65.1 | 72.3 / 74.4 / 74.0 | 73.7 / 75.2 / 75.0 |

- **Higher score, but not less damage.** Under random flip on Fashion-MNIST both end clearly higher than ClusterFedAvg at every share (FedDF by 12.2 to 18.0, DC-FL by 7.7 to 11.2 points). They were already 11.6 and 6.6 higher without attack. The difference in damage is not clear.
- **Four results of FedDF and one of DC-FL are clear in points as more damage.** Four of these five are not clear in percent. In all of them the method starts higher than ClusterFedAvg.
- **Collapses (owner):** sign flip 30 %, of ten runs each (two datasets, five seeds): **FedDF 8, DC-FL 5, ClusterFedAvg 1**. The two methods that help with IID data collapse more often here. The reason belongs to Block 10. What is left is at the bottom (2.3 to 3.7 %), so the finished runs allow no conclusion.

## E2. Why does it help here and hurt on 5G-NIDD?

**Answer.** On 5G-NIDD the extra damage lies in two of the five rare classes, ICMPFlood and TCPConnectScan. In the common classes server training makes no clear difference there. On the images, which have no rare class, the smaller damage is spread over nearly all classes. This shows where the difference lies, not why.

IDS found that distillation erases ICMPFlood (0.1 % of the rows). Three predictions were written down before the run:

| Prediction (random flip 30 %, HM) | Result |
|---|---|
| P1. Images: neither method loses a class | **Holds**, 0 lost class models. But ClusterFedAvg loses none either, so this alone says little |
| P2. 5G-NIDD: the extra damage lies in the rare classes, and the common classes show no clearly larger damage | **Holds** for both methods |
| P3. Images and ToN-IoT: at least half of the classes have clearly smaller damage, none clearly larger | **Holds** on CIFAR-10 and Fashion-MNIST for both, and on ToN-IoT for FedDF. **Fails for DC-FL on ToN-IoT:** only 2 of 10 classes are clear |

| Random flip 30 %, HM | Method | All classes | Rare classes | Common classes | Of these UDPFlood and Benign | Classes with clearly smaller / larger damage |
|---|---|---|---|---|---|---:|
| CIFAR-10 | DC-FL | **-2.2** [-2.5, -1.8] strong<br>-1.9 -2.4 -2.1 -1.8 -2.5 | no rare class | **-2.2** [-2.5, -1.8] strong<br>-1.9 -2.4 -2.1 -1.8 -2.5 | - | 9 / 0 of 10 |
| CIFAR-10 | FedDF | **-3.5** [-4.3, -2.8] strong<br>-3.0 -4.3 -3.0 -4.0 -3.2 | no rare class | **-3.5** [-4.3, -2.8] strong<br>-3.0 -4.3 -3.0 -4.0 -3.2 | - | 8 / 0 of 10 |
| Fashion-MNIST | DC-FL | **-5.4** [-7.2, -3.6] strong<br>-5.8 -5.4 -6.6 -3.0 -6.1 | no rare class | **-5.4** [-7.2, -3.6] strong<br>-5.8 -5.4 -6.6 -3.0 -6.1 | - | 10 / 0 of 10 |
| Fashion-MNIST | FedDF | **-8.3** [-9.6, -7.0] strong<br>-9.2 -7.8 -9.5 -6.9 -8.0 | no rare class | **-8.3** [-9.6, -7.0] strong<br>-9.2 -7.8 -9.5 -6.9 -8.0 | - | 10 / 0 of 10 |
| ToN-IoT | DC-FL | **-4.1** [-6.4, -1.9] strong<br>-3.7 -3.7 -4.2 -7.0 -2.0 | -0.1 [-0.7, 0.4]<br>+0.3 -0.9 +0.1 -0.1 -0.1 | **-4.0** [-6.3, -1.7] strong<br>-4.0 -2.9 -4.3 -6.9 -1.9 | - | 2 / 0 of 10 |
| ToN-IoT | FedDF | **-8.5** [-11.8, -5.2] strong<br>-7.4 -7.0 -13.1 -8.3 -6.5 | **-1.7** [-2.7, -0.7] strong<br>-1.8 -2.2 -2.6 -0.5 -1.3 | **-6.8** [-9.7, -3.8] strong<br>-5.6 -4.8 -10.5 -7.8 -5.2 | - | 10 / 0 of 10 |
| 5G-NIDD | DC-FL | **+9.8** [4.4, 15.1] strong<br>+9.5 +8.5 +8.8 +16.9 +5.3 | **+8.9** [6.0, 11.8] strong<br>+9.1 +8.3 +9.0 +12.3 +5.8 | +0.9 [-1.7, 3.5]<br>+0.4 +0.2 -0.2 +4.6 -0.6 | +0.7 [-1.8, 3.2]<br>+0.3 -0.1 -0.5 +4.2 -0.5 | 0 / 3 of 9 |
| 5G-NIDD | FedDF | **+6.7** [2.0, 11.4] weak<br>+5.2 +9.5 +7.8 +10.0 +0.8 | **+7.2** [3.0, 11.5] strong<br>+6.4 +11.1 +9.2 +7.5 +2.0 | -0.6 [-2.7, 1.6]<br>-1.2 -1.6 -1.4 +2.5 -1.2 | -0.4 [-2.5, 1.8]<br>-0.8 -1.6 -1.2 +2.8 -0.9 | 0 / 1 of 9 |

F1 per class from recall and precision over rounds 65-96 together. Rare and common add up to all classes. Rare: ICMPFlood, SYNFlood, UDPScan, SYNScan, TCPConnectScan on 5G-NIDD, mitm on ToN-IoT. The IDS values here are new, use this route by classes and change no frozen number (registered: +9.8 and +6.4 on 5G-NIDD, -4.1 and -8.5 on ToN-IoT).

Lost class models (recall falls by at least 50 points and was at least 50 before, limit from IDS), of the learned ones:

| Random flip 30 %, HM | ClusterFedAvg | HeteroFL | FedRolex | FedDF | DC-FL |
|---|---:|---:|---:|---:|---:|
| CIFAR-10: lost class models | 0 of 146 | 0 of 143 | 0 of 87 | 0 of 147 | 0 of 145 |
| Fashion-MNIST: lost class models | 0 of 150 | 0 of 150 | 0 of 140 | 0 of 150 | 0 of 150 |
| 5G-NIDD: lost class models | 9 of 126 (ICMPFlood 8, TCPConnectScan 1) | 7 of 126 (ICMPFlood 7) | 7 of 114 (ICMPFlood 7) | 18 of 129 (ICMPFlood 15, TCPConnectScan 3) | 22 of 135 (ICMPFlood 15, TCPConnectScan 7) |
| ToN-IoT: lost class models | 8 of 149 (mitm 6, injection 1, password 1) | 7 of 149 (mitm 6, backdoor 1) | 0 of 138 | 1 of 150 (mitm 1) | 2 of 150 (mitm 2) |

| HM, 30 % | Dataset | Method | Classes with clearly smaller / larger damage than ClusterFedAvg | Lost class models: method and ClusterFedAvg |
|---|---|---|---:|---:|
| Random flip 30 % | CIFAR-10 | DC-FL | 9 / 0 of 10 | 0 and 0 |
| Random flip 30 % | CIFAR-10 | FedDF | 8 / 0 of 10 | 0 and 0 |
| Random flip 30 % | Fashion-MNIST | DC-FL | 10 / 0 of 10 | 0 and 0 |
| Random flip 30 % | Fashion-MNIST | FedDF | 10 / 0 of 10 | 0 and 0 |
| Sign flip 30 % | CIFAR-10 | DC-FL | 5 / 0 of 10 | 0 and 0 |
| Sign flip 30 % | CIFAR-10 | FedDF | 2 / 0 of 10 | 0 and 0 |
| Sign flip 30 % | Fashion-MNIST | DC-FL | 10 / 0 of 10 | 0 and 0 |
| Sign flip 30 % | Fashion-MNIST | FedDF | 1 / 1 of 10 | 0 and 0 |
| Gaussian 30 % | CIFAR-10 | DC-FL | 10 / 0 of 10 | 6 and 27 |
| Gaussian 30 % | CIFAR-10 | FedDF | 2 / 1 of 10 | 27 and 27 |
| Gaussian 30 % | Fashion-MNIST | DC-FL | 10 / 0 of 10 | 2 and 0 |
| Gaussian 30 % | Fashion-MNIST | FedDF | 3 / 0 of 10 | 0 and 0 |

- **Two of the five rare classes carry it (owner, confirmed).** Fall of F1, random flip 30 %, HM, minus ClusterFedAvg:

| Class | FedDF | DC-FL |
|---|---:|---:|
| ICMPFlood (5G-NIDD) | **+50.5** [30.2, 70.8] strong | **+43.8** [28.3, 59.4] strong |
| TCPConnectScan (5G-NIDD) | +16.5 [-6.4, 39.3], seeds -5.2 +36.9 +27.3 +24.0 -0.7 | **+36.5** [15.7, 57.4] strong |
| SYNFlood, UDPScan, SYNScan (5G-NIDD) | +1.1, -2.7, -0.2 | **+3.5** weak, -2.9, -0.9 |
| mitm (ToN-IoT) | **-16.9** [-26.6, -7.1] strong | -1.3 [-6.7, 4.1] |

- **Rarity is not the reason by itself.** Three rare classes of 5G-NIDD hardly change, and the rare class of ToN-IoT loses less with FedDF. Without UDPFlood and Benign the common classes of 5G-NIDD still show no clear difference (-0.2 and +0.2).
- **Where the harm is does not explain why the help is missing.** On ToN-IoT and the images the common classes gain 2.2 to 8.3 points. On 5G-NIDD they gain nothing clear (-0.6 and +0.9). So something else must differ too. Our data cannot say what.
- **What speaks against more:** the datasets differ in much more than rare classes (kind of data, model, number of classes, server data). For DC-FL the extra damage on 5G-NIDD was seen only in the version with validation (IDS, E3). A test would need one dataset with and without a rare class. No such run exists, and none is planned.

**What does the DC-FL server do?** Rounds 65-96, mean and range over the finished seeds:

| Condition | Runs | CIFAR-10: Large teaches, and all accepted | Fashion-MNIST: Large teaches, and all accepted |
|---|---|---:|---:|
| HM | without attack | 100 % (100 to 100) ; 11 % (0 to 34) | 84 % (62 to 97) ; 39 % (6 to 69) |
| HM | Sign flip 30 % | 95 % (91 to 100) ; 6 % (0 to 22) | 73 % (50 to 91) ; 22 % (9 to 44) |
| HM | Sign flip 20 % | 100 % (100 to 100) ; 2 % (0 to 3) | 55 % (6 to 88) ; 11 % (0 to 19) |
| HM | Sign flip 10 % | 100 % (100 to 100) ; 6 % (0 to 19) | 82 % (50 to 97) ; 16 % (6 to 28) |
| HM | Random flip 30 % | 99 % (97 to 100) ; 88 % (75 to 100) | 66 % (53 to 78) ; 53 % (34 to 59) |
| HM | Random flip 20 % | 100 % (100 to 100) ; 81 % (72 to 94) | 70 % (53 to 84) ; 48 % (34 to 59) |
| HM | Random flip 10 % | 100 % (100 to 100) ; 57 % (22 to 81) | 82 % (56 to 94) ; 60 % (31 to 84) |
| HM | Gaussian 30 % | 100 % (100 to 100) ; 89 % (84 to 91) | 100 % (100 to 100) ; 95 % (91 to 100) |
| HM | Targeted flip 30 % | 100 % (100 to 100) ; 6 % (3 to 19) | 79 % (56 to 97) ; 36 % (22 to 66) |
| HSM | without attack | 52 % (0 to 100) ; 42 % (0 to 78) | 54 % (0 to 91) ; 51 % (0 to 84) |
| HSM | Sign flip 30 % | 18 % (6 to 28) ; 16 % (6 to 28) | 42 % (16 to 69) ; 38 % (16 to 59) |
| HSM | Sign flip 20 % | 35 % (0 to 100) ; 14 % (0 to 44) | 15 % (0 to 56) ; 7 % (0 to 28) |
| HSM | Sign flip 10 % | 19 % (0 to 97) ; 4 % (0 to 19) | 4 % (0 to 22) ; 4 % (0 to 22) |
| HSM | Random flip 30 % | 41 % (0 to 100) ; 25 % (0 to 84) | 41 % (0 to 84) ; 31 % (0 to 72) |
| HSM | Random flip 20 % | 29 % (0 to 100) ; 21 % (0 to 97) | 51 % (0 to 91) ; 31 % (0 to 72) |
| HSM | Random flip 10 % | 52 % (0 to 100) ; 31 % (0 to 75) | 62 % (0 to 100) ; 56 % (0 to 97) |
| HSM | Gaussian 30 % | 64 % (9 to 100) ; 36 % (6 to 69) | 79 % (9 to 100) ; 75 % (6 to 97) |
| HSM | Targeted flip 30 % | 46 % (0 to 100) ; 27 % (0 to 59) | 19 % (0 to 78) ; 17 % (0 to 72) |

- In HM Large teaches in 55 to 100 % of the rounds. All models are accepted in 48 to 95 % of the rounds under random flip and Gaussian noise, but in only 2 to 22 % under sign flip and 11 to 39 % without attack. Most is accepted under the two attacks under which DC-FL gains most. This is a pattern over a few settings and no cause.
- In HSM the teacher changes with the seed (0 to 100 %), so no mean describes it.

## E4. Which method has the best balance?

**Answer.** No method is best everywhere. In HM DC-FL (our own method) most often ends higher than the others and almost never lower. In HSM this is not so. FedRolex is behind in every comparison with a direction.

Clean score, damage (points and percent) and score under attack of every method stand side by side in the table of Block 2 (B2). Here: comparisons with the other four methods in macro-F1 under attack. Entries: clearly higher / clearly lower, of the complete comparisons. "At the bottom": both below 15 %, counted apart. FedRolex needs the same direction in rounds 33-96.

Four main attacks at 30 %:

| Method | HM, CIFAR-10 | HM, Fashion-MNIST | HSM, CIFAR-10 | HSM, Fashion-MNIST |
|---|---:|---:|---:|---:|
| HeteroFL | 6 / 7 of 16 | 7 / 8 of 16 | 8 / 1 of 12, 2 at the bottom, 2 incomplete | 4 / 4 of 12, 4 incomplete |
| FedRolex | 0 / 16 of 16 | 0 / 16 of 16 | 0 / 6 of 9, 5 at the bottom, 2 incomplete | 0 / 12 of 12, 4 incomplete |
| ClusterFedAvg | 8 / 5 of 16 | 6 / 7 of 16 | 1 / 4 of 9, 5 at the bottom, 2 incomplete | 3 / 7 of 12, 4 incomplete |
| FedDF | 7 / 6 of 16 | 9 / 4 of 16 | 3 / 1 of 9, 3 at the bottom, 4 incomplete | 8 / 0 of 12, 4 incomplete |
| DC-FL | 13 / 0 of 16 | 14 / 1 of 16 | 1 / 1 of 9, 3 at the bottom, 4 incomplete | 8 / 0 of 12, 4 incomplete |

All eight settings, without the comparisons against FedRolex:

| Method | HM, CIFAR-10 | HM, Fashion-MNIST | HSM, CIFAR-10 | HSM, Fashion-MNIST |
|---|---:|---:|---:|---:|
| HeteroFL | 2 / 17 of 24 | 3 / 19 of 24 | 8 / 1 of 17, 5 at the bottom, 2 incomplete | 1 / 8 of 17, 4 at the bottom, 3 incomplete |
| ClusterFedAvg | 11 / 6 of 24 | 7 / 12 of 24 | 0 / 6 of 16, 6 at the bottom, 2 incomplete | 1 / 11 of 18, 3 at the bottom, 3 incomplete |
| FedDF | 5 / 12 of 24 | 10 / 9 of 24 | 2 / 1 of 15, 6 at the bottom, 3 incomplete | 9 / 1 of 17, 4 at the bottom, 3 incomplete |
| DC-FL | 17 / 0 of 24 | 21 / 1 of 24 | 0 / 2 of 16, 5 at the bottom, 3 incomplete | 9 / 0 of 18, 3 at the bottom, 3 incomplete |

Without attack (mean macro-F1, clearly higher / lower than the other four):

| Without attack | HM, CIFAR-10 | HM, Fashion-MNIST | HSM, CIFAR-10 | HSM, Fashion-MNIST |
|---|---:|---:|---:|---:|
| HeteroFL | 75.3, 1 / 2 of 4 | 90.8, 1 / 3 of 4 | 38.4, 1 / 0 of 4 | 69.5, 1 / 2 of 4 |
| FedRolex | 56.7, 0 / 4 of 4 | 79.1, 0 / 4 of 4 | 28.6, 0 / 4 of 4 | 53.1, 0 / 4 of 4 |
| ClusterFedAvg | 77.2, 4 / 0 of 4 | 91.7, 3 / 1 of 4 | 35.3, 1 / 2 of 4 | 67.8, 1 / 2 of 4 |
| FedDF | 75.9, 1 / 2 of 4 | 91.3, 2 / 2 of 4 | 42.3, 2 / 0 of 4 | 79.4, 4 / 0 of 4 |
| DC-FL | 76.7, 3 / 1 of 4 | 91.8, 4 / 0 of 4 | 39.0, 2 / 0 of 4 | 74.3, 3 / 1 of 4 |

Check of the route by classes, HM, random flip 30 %: registered | by classes
  cifar10       DCFL-S4    -2.2 [  -2.5,   -1.8] |   -1.9   -2.5   -2.1   -1.8   -2.5 | LESS |   -2.2 [  -2.5,   -1.8] |   -1.9   -2.4   -2.1   -1.8   -2.5 | LESS
  cifar10       FedDF      -3.5 [  -4.3,   -2.8] |   -3.0   -4.3   -3.0   -4.1   -3.3 | LESS |   -3.5 [  -4.3,   -2.8] |   -3.0   -4.3   -3.0   -4.0   -3.2 | LESS
  fashion-mnist DCFL-S4    -5.5 [  -7.4,   -3.7] |   -6.0   -5.6   -6.8   -3.0   -6.3 | LESS |   -5.4 [  -7.2,   -3.6] |   -5.8   -5.4   -6.6   -3.0   -6.1 | LESS
  fashion-mnist FedDF      -8.5 [  -9.9,   -7.2] |   -9.5   -7.9   -9.8   -7.1   -8.3 | LESS |   -8.3 [  -9.6,   -7.0] |   -9.2   -7.8   -9.5   -6.9   -8.0 | LESS
  5g-nidd       DCFL-S4     9.8 [   4.4,   15.1] |    9.7    8.5    8.6   16.9    5.1 | MORE |    9.8 [   4.4,   15.1] |    9.5    8.5    8.8   16.9    5.3 | MORE
  5g-nidd       FedDF       6.4 [   1.8,   11.1] |    4.7    9.4    7.5    9.9    0.8 | MORE |    6.7 [   2.0,   11.4] |    5.2    9.5    7.8   10.0    0.8 | MORE
  ton-iot       DCFL-S4    -4.1 [  -6.4,   -1.9] |   -3.7   -3.7   -4.2   -7.0   -2.0 | LESS |   -4.1 [  -6.4,   -1.9] |   -3.7   -3.7   -4.2   -7.0   -2.0 | LESS
  ton-iot       FedDF      -8.5 [ -11.8,   -5.1] |   -7.5   -6.9  -13.1   -8.3   -6.6 | LESS |   -8.5 [ -11.8,   -5.2] |   -7.4   -7.0  -13.1   -8.3   -6.5 | LESS

- **HM:** DC-FL ends higher in 13 of 16 and 14 of 16 comparisons, lower in 0 and 1. ClusterFedAvg has the highest clean score on CIFAR-10, DC-FL on Fashion-MNIST.
- **HSM:** on CIFAR-10 HeteroFL ends higher most often (8 of 12), on Fashion-MNIST FedDF and DC-FL (8 of 12 each). Sign flip at 30 % does not separate the methods.
- **FedRolex:** lowest without attack in all four columns, never clearly higher under attack.
- **What speaks against a ranking:** many comparisons share runs, the shares of one attack are not independent, both datasets use the same client splits, and DC-FL and FedDF have trusted server data. The counts describe the results and are no test.

## Sentences

**Safe (H2, main):** "With IID data and mixed model sizes, 30 % randomly flipping clients cost less macro-F1 with server training on trusted data than with ClusterFedAvg: 3.5 (CIFAR-10) and 8.5 points (Fashion-MNIST) less with FedDF, 2.2 and 5.5 points less with our own method DC-FL. Both methods also ended higher under attack."

**Safe (E2):** "On 5G-NIDD the extra damage of server training under random flipping lay in two rare classes. The F1 of ICMPFlood fell by 51 points more than with ClusterFedAvg with FedDF and by 44 with our own method DC-FL. For TCPConnectScan it was 37 points more with DC-FL, while FedDF showed no clear direction. In the common classes there was no clear difference." (The owner's wording named both classes for both methods. TCPConnectScan with FedDF is +16.5, but two of five seeds point the other way.)

**Safe (E4):** "No method gave the best balance in all settings. With IID data our own method DC-FL, which also uses trusted server data, most often kept the highest macro-F1 under attack."

**Do not write:** "Server training protects in general", "DC-FL is the most robust method", "DC-FL is better than FedDF" (H2 compares each with ClusterFedAvg, not with each other), "rare classes are the reason" (rarity is not the reason by itself, and we show where, not why), or anything on HSM from the HM numbers.

**Captions (owner):** `fig_e2_classes.png` says that the parts add up to the difference in macro-F1 and that ToN-IoT has only one rare class. `fig_h2_images.png` says "no claim" for open marks.

**Place (proposed):** the HM table and one sentence on HSM, with the collapses, in the H2 section. The E2 sentence beside it. HSM table, sizes, server decisions and the counts of E4 in the appendix. `fig_h2_images.png` and `fig_e2_classes.png` are candidates for Block 12.

- **IDS:** HM, random flip: same direction as ToN-IoT, opposite to 5G-NIDD. HSM: different for DC-FL (less damage in 6 of 23 comparisons on IDS, in none of 12 here). E4: same direction, no method is best and FedRolex is behind.

## Against the first reading (sections 1 to 3)

- Message 5 ("helps, as on ToN-IoT"): the numbers agree. They hold for **random flip** in HM. For sign flip and Gaussian noise only DC-FL shows it. The message names random flip in HM and the opposite result on 5G-NIDD (rule 12).

# Block 8: which size pays, and which classes are lost (F1, F4)

Everything here is **exploratory**. The damage per size is registered as secondary, the comparison Small minus Large and all class results are not. Rounds 65-96. Same limits as for IDS: 20 points between sizes, 50 points for a lost class, more than half of the rows for an owned class.

Tool: `tools/ids/image_who.py` with `test_image_who.py`. The definitions and the rule for the owner's question were pushed (63cd262) before the run. **Added after the first run:** how far ownership varies between the groups, the rule applied to IDS, the agreement of the two image datasets, the table of all claims with seeds, and Gaussian noise as a check for ownership. Figure: `fig_f_images.png` (`notebooks/image_figure_who.ipynb`): a, gap between the best and the worst size at sign flip 10 % in the four conditions; b, ownership against damage for the 15 groups, both datasets on the same splits; c, learned classes that are lost, owned by attackers or not.

**F2 and F3 cannot be answered for the images.** There are no false alarms or missed attacks, and no scores on the clients' own rows. Nothing replaces them.

## F1. Which size pays?

**Answer.** With Gaussian noise Small pays most. With flips and IID data the differences are small and go both ways. With non-IID data and sign flip Large is often the worst size, but the seeds rarely agree enough for a claim. Under flips the gap between the sizes is large only where each size has its own ten clients.

Small minus Large, points of macro-F1 damage (rate for the targeted flip). Positive: Small loses more. Bold: claim (clear in points and in percent of the clean score, FedRolex also over a whole rotation). "No claim": clear in points only, or not over a whole rotation.

| Attack | Dataset | HOM FedAvg | HM HeteroFL | HM FedRolex | HM ClusterFedAvg | HM FedDF | HM DC-FL | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | -0.1 | -3.5 no claim | -3.6 | -3.8 no claim | **-3.9** | **-6.3** | -6.8 no claim | -13.8 | **-26.9** | -7.5 | -16.7 (n = 1) | -7.3 (n = 4) |
| Sign flip 30 % | Fashion-MNIST | +0.1 | +0.4 | **+10.6** | -0.3 | -0.1 | **-0.9** | -3.0 | -9.6 (n = 4) | -37.6 no claim | -6.5 (n = 4) | -1.6 (n = 2) | -0.2 (n = 2) |
| Sign flip 20 % | CIFAR-10 | **+1.0** | -1.2 no claim | -0.5 | -1.7 no claim | -2.0 no claim | **-3.4** | -0.3 | -14.0 | -22.5 no claim | -7.6 | -11.6 | -0.8 |
| Sign flip 20 % | Fashion-MNIST | +0.4 | +0.5 | **+6.4** | -0.1 | -0.2 no claim | -0.6 | -7.4 no claim | -10.5 | **-36.4** | -7.5 | -4.4 | +0.4 |
| Sign flip 10 % | CIFAR-10 | +0.3 | +0.3 | -0.1 | -0.1 | -1.2 | -1.6 | +2.6 | **-16.2** | -14.1 no claim | -11.0 | -12.1 | -5.2 |
| Sign flip 10 % | Fashion-MNIST | +0.1 | +0.3 | **+2.3** | -0.1 | +0.1 | -0.2 | -2.9 | -22.4 no claim | -33.4 no claim | -16.0 | -14.2 no claim | -17.5 |
| Random flip 30 % | CIFAR-10 | +2.3 | +0.3 | -2.0 no claim | +0.3 | **+3.8** | -3.3 no claim | +1.4 | -5.4 | -13.2 no claim | -1.7 | -5.7 | -0.7 |
| Random flip 30 % | Fashion-MNIST | +4.3 | **+2.3** | **+9.5** | **+4.9** | +0.8 | -0.1 | -1.5 | -5.9 | -10.3 no claim | -3.5 | +2.4 | +0.9 |
| Random flip 20 % | CIFAR-10 | +1.4 | +0.9 | -0.0 | +1.3 | **+2.9** | -2.2 | +1.9 | -1.7 | -6.3 | -1.8 | -4.5 no claim | -1.9 |
| Random flip 20 % | Fashion-MNIST | **+2.1** | **+1.9** | **+7.3** | **+1.9** | +0.5 | -0.6 | -0.8 | +3.9 | -2.8 | +2.3 | +2.8 | +1.4 |
| Random flip 10 % | CIFAR-10 | **+0.9** | +0.3 | +0.6 | +0.2 | +0.4 | -0.7 | +0.1 | -1.4 | -3.7 | +0.5 | -1.9 | +1.2 |
| Random flip 10 % | Fashion-MNIST | +0.6 | +0.4 | **+3.6** | +0.5 | +0.6 | -0.3 | -0.3 | +3.8 | -1.6 | +0.4 | -0.8 | +0.5 |
| Targeted flip 30 %, rate | CIFAR-10 | **+10.0** | **+10.9** | +4.6 no claim | **+9.9** | -0.1 | **+4.6** | -5.5 | +8.4 | -5.9 | -0.4 | +12.5 | -4.2 |
| Targeted flip 30 %, rate | Fashion-MNIST | **+5.1** | **+5.6** | +4.3 | +5.5 | -0.7 | **+3.6** | +5.8 | -19.1 | -15.2 | -19.1 | -11.2 | -8.7 |
| Gaussian 30 % | CIFAR-10 | **+15.4** | -2.5 | -16.3 no claim | **+17.6** | **+14.2** | **+7.5** | **+9.5** | -9.7 | -16.5 no claim | +0.5 | -3.0 | +0.3 |
| Gaussian 30 % | Fashion-MNIST | **+8.5** | **+4.6** | **+35.4** | **+18.3** | **+8.5** | **+7.3** | **+11.3** | +7.0 | +6.4 | **+15.6** | **+16.3** | **+5.9** |

| Macro-F1 attacks, both datasets, of 14 | HOM FedAvg | HM HeteroFL | HM FedRolex | HM ClusterFedAvg | HM FedDF | HM DC-FL | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Small pays more, with a claim | 5 | 3 | 7 | 4 | 4 | 2 | 2 | 0 | 0 | 1 | 1 | 1 |
| Large pays more, with a claim | 0 | 0 | 0 | 0 | 1 | 3 | 0 | 1 | 2 | 0 | 0 | 0 |
| Clear in points, but no claim | 0 | 2 | 2 | 2 | 2 | 1 | 2 | 1 | 7 | 0 | 2 | 0 |
| No clear direction | 9 | 9 | 5 | 8 | 7 | 8 | 10 | 11 | 5 | 12 | 9 | 11 |
| Collapsed runs | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 2 | 2 |

- **IID data (HOM and HM):** of 84 macro-F1 comparisons Small pays more in 25 and Large in 4. Ten of the 25 are Gaussian noise (12 possible), 6 are FedRolex with flips on Fashion-MNIST. The other 9 are flips, with 0.9 to 4.9 points.
- **Large pays more** in HM with sign flip on CIFAR-10 for FedDF (30 %: -3.9) and for our own method DC-FL (30 %: -6.3, 20 %: -3.4), and with DC-FL on Fashion-MNIST (30 %: -0.9). All four are strong.
- **Non-IID data (HS and HSM):** of 84 comparisons Small pays more in 5, all Gaussian noise. Large pays more in 3: FedRolex on CIFAR-10 (sign flip 30 %) and on Fashion-MNIST (20 %), and HeteroFL on CIFAR-10 (10 %, weak). For FedRolex this shows mostly that Large starts far above the other two sizes (Block 2).
- **Targeted flip (rate):** with IID data the rate rises more for Small in 7 of 12 (+3.6 to +10.9), never with FedDF. With non-IID data 0 of 12.
- FedDF does not make the sizes alike under Gaussian noise (+14.2 and +8.5, as with FedAvg: +15.4 and +8.5). With DC-FL it is +7.5 and +7.3.

**The gap between the best and the worst size of a run.** Above zero by construction. Mean of five seeds, and the number of runs with at least 20 points. In HOM and HS the same 30 clients train every size, so only the size differs. In HM and HSM (ClusterFedAvg) every size has its own ten clients.

| Attack | Dataset | HOM FedAvg: size alone | HM ClusterFedAvg: ten clients, IID | HS FedAvg: size alone, non-IID | HSM ClusterFedAvg: ten clients, non-IID |
|---|---|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 2.2, 0 of 5 | 3.8, 0 of 5 | 7.3, 0 of 5 | 15.7, 1 of 5 |
| Sign flip 30 % | Fashion-MNIST | 0.3, 0 of 5 | 0.7, 0 of 5 | 4.0, 0 of 5 | 14.7, 2 of 4 |
| Sign flip 20 % | CIFAR-10 | 1.1, 0 of 5 | 1.9, 0 of 5 | 3.9, 0 of 5 | 15.6, 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | 0.5, 0 of 5 | 0.6, 0 of 5 | 8.7, 0 of 5 | 18.6, 2 of 5 |
| Sign flip 10 % | CIFAR-10 | 0.6, 0 of 5 | 0.8, 0 of 5 | 3.8, 0 of 5 | 18.0, 2 of 5 |
| Sign flip 10 % | Fashion-MNIST | 0.3, 0 of 5 | 0.4, 0 of 5 | 5.9, 0 of 5 | 43.7, 5 of 5 |
| Random flip 30 % | CIFAR-10 | 3.0, 0 of 5 | 1.8, 0 of 5 | 4.2, 0 of 5 | 9.1, 0 of 5 |
| Random flip 30 % | Fashion-MNIST | 5.4, 0 of 5 | 5.1, 0 of 5 | 4.6, 0 of 5 | 10.6, 0 of 5 |
| Random flip 20 % | CIFAR-10 | 2.0, 0 of 5 | 2.1, 0 of 5 | 4.1, 0 of 5 | 11.2, 0 of 5 |
| Random flip 20 % | Fashion-MNIST | 2.4, 0 of 5 | 2.6, 0 of 5 | 5.3, 0 of 5 | 9.9, 0 of 5 |
| Random flip 10 % | CIFAR-10 | 1.0, 0 of 5 | 1.5, 0 of 5 | 2.8, 0 of 5 | 6.0, 0 of 5 |
| Random flip 10 % | Fashion-MNIST | 0.9, 0 of 5 | 0.7, 0 of 5 | 3.6, 0 of 5 | 6.1, 0 of 5 |
| Gaussian 30 % | CIFAR-10 | 15.4, 0 of 5 | 17.6, 1 of 5 | 9.7, 0 of 5 | 13.5, 0 of 5 |
| Gaussian 30 % | Fashion-MNIST | 8.5, 0 of 5 | 18.3, 0 of 5 | 11.3, 0 of 5 | 16.4, 1 of 5 |

- Sign flip 10 %: the size alone gives 3.8 and 5.9 points with non-IID data, ten clients per size alone (IID data) 0.8 and 0.4, both together **18.0 and 43.7**. HSM minus HS: **+14.2** [5.6, 22.8] (+19.5 +8.7 +23.5 +11.6 +7.9) and **+37.8** [25.8, 49.8] (+51.0 +34.6 +38.2 +40.9 +24.4), as in Block 5. HSM minus HM: **+17.2** [9.8, 24.6] and **+43.3** [33.6, 52.9]. This answers the owner's question from Block 5 as far as our data can.
- **What this does not show (owner).** With ten clients per size and IID data (HM) the mean damage at sign flip 10 % is only 2.8 [2.1, 3.4] points on CIFAR-10 and 0.7 [0.6, 0.7] on Fashion-MNIST. A large gap is not possible there, so the 0.8 and 0.4 do not show that ten clients alone cannot cause a gap. With Gaussian noise the same setting gives **17.6 and 18.3** at a mean damage of 43.9 and 15.9.
- At 20 and 30 % sign flip the gap is smaller because all sizes are near the bottom (Block 2).

**Worst size per run** (seeds, Small / Medium / Large):

| Attack | Dataset | Method | Most damage, points | Most damage, % | Lowest macro-F1 |
|---|---|---|---:|---:|---:|
| Sign flip 10 % | CIFAR-10 | HS FedAvg | 4 / 1 / 0 | 4 / 1 / 0 | 5 / 0 / 0 |
| Sign flip 10 % | CIFAR-10 | HSM HeteroFL | 0 / 1 / 4 | 0 / 0 / 5 | 1 / 1 / 3 |
| Sign flip 10 % | CIFAR-10 | HSM FedRolex | 0 / 0 / 5 | 1 / 3 / 1 | 5 / 0 / 0 |
| Sign flip 10 % | CIFAR-10 | HSM ClusterFedAvg | 1 / 0 / 4 | 1 / 1 / 3 | 1 / 1 / 3 |
| Sign flip 10 % | CIFAR-10 | HSM FedDF | 1 / 1 / 3 | 1 / 1 / 3 | 1 / 1 / 3 |
| Sign flip 10 % | CIFAR-10 | HSM DC-FL | 1 / 1 / 3 | 1 / 1 / 3 | 1 / 1 / 3 |
| Sign flip 10 % | Fashion-MNIST | HS FedAvg | 1 / 1 / 3 | 1 / 1 / 3 | 3 / 2 / 0 |
| Sign flip 10 % | Fashion-MNIST | HSM HeteroFL | 0 / 2 / 3 | 0 / 1 / 4 | 0 / 1 / 4 |
| Sign flip 10 % | Fashion-MNIST | HSM FedRolex | 0 / 0 / 5 | 0 / 2 / 3 | 4 / 1 / 0 |
| Sign flip 10 % | Fashion-MNIST | HSM ClusterFedAvg | 1 / 0 / 4 | 0 / 0 / 5 | 0 / 1 / 4 |
| Sign flip 10 % | Fashion-MNIST | HSM FedDF | 0 / 1 / 4 | 1 / 1 / 3 | 1 / 1 / 3 |
| Sign flip 10 % | Fashion-MNIST | HSM DC-FL | 1 / 1 / 3 | 1 / 1 / 3 | 1 / 1 / 3 |
| Random flip 30 % | CIFAR-10 | HS FedAvg | 2 / 2 / 1 | 4 / 1 / 0 | 5 / 0 / 0 |
| Random flip 30 % | CIFAR-10 | HSM HeteroFL | 1 / 1 / 3 | 1 / 0 / 4 | 4 / 0 / 1 |
| Random flip 30 % | CIFAR-10 | HSM FedRolex | 0 / 0 / 5 | 1 / 2 / 2 | 5 / 0 / 0 |
| Random flip 30 % | CIFAR-10 | HSM ClusterFedAvg | 1 / 2 / 2 | 3 / 0 / 2 | 3 / 0 / 2 |
| Random flip 30 % | CIFAR-10 | HSM FedDF | 0 / 1 / 4 | 3 / 0 / 2 | 3 / 1 / 1 |
| Random flip 30 % | CIFAR-10 | HSM DC-FL | 2 / 1 / 2 | 3 / 1 / 1 | 3 / 1 / 1 |
| Random flip 30 % | Fashion-MNIST | HS FedAvg | 2 / 0 / 3 | 3 / 0 / 2 | 4 / 1 / 0 |
| Random flip 30 % | Fashion-MNIST | HSM HeteroFL | 2 / 0 / 3 | 2 / 0 / 3 | 3 / 0 / 2 |
| Random flip 30 % | Fashion-MNIST | HSM FedRolex | 0 / 1 / 4 | 2 / 3 / 0 | 5 / 0 / 0 |
| Random flip 30 % | Fashion-MNIST | HSM ClusterFedAvg | 1 / 1 / 3 | 2 / 1 / 2 | 3 / 1 / 1 |
| Random flip 30 % | Fashion-MNIST | HSM FedDF | 2 / 3 / 0 | 3 / 2 / 0 | 3 / 2 / 0 |
| Random flip 30 % | Fashion-MNIST | HSM DC-FL | 3 / 2 / 0 | 3 / 2 / 0 | 4 / 1 / 0 |
| Gaussian 30 % | CIFAR-10 | HS FedAvg | 4 / 1 / 0 | 5 / 0 / 0 | 5 / 0 / 0 |
| Gaussian 30 % | CIFAR-10 | HSM HeteroFL | 0 / 1 / 4 | 0 / 2 / 3 | 4 / 1 / 0 |
| Gaussian 30 % | CIFAR-10 | HSM FedRolex | 0 / 1 / 4 | 0 / 4 / 1 | 5 / 0 / 0 |
| Gaussian 30 % | CIFAR-10 | HSM ClusterFedAvg | 1 / 3 / 1 | 3 / 2 / 0 | 4 / 1 / 0 |
| Gaussian 30 % | CIFAR-10 | HSM FedDF | 1 / 2 / 2 | 4 / 1 / 0 | 5 / 0 / 0 |
| Gaussian 30 % | CIFAR-10 | HSM DC-FL | 1 / 2 / 2 | 3 / 1 / 1 | 3 / 1 / 1 |
| Gaussian 30 % | Fashion-MNIST | HS FedAvg | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 |
| Gaussian 30 % | Fashion-MNIST | HSM HeteroFL | 3 / 2 / 0 | 3 / 2 / 0 | 5 / 0 / 0 |
| Gaussian 30 % | Fashion-MNIST | HSM FedRolex | 0 / 5 / 0 | 5 / 0 / 0 | 5 / 0 / 0 |
| Gaussian 30 % | Fashion-MNIST | HSM ClusterFedAvg | 4 / 1 / 0 | 5 / 0 / 0 | 5 / 0 / 0 |
| Gaussian 30 % | Fashion-MNIST | HSM FedDF | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 |
| Gaussian 30 % | Fashion-MNIST | HSM DC-FL | 4 / 1 / 0 | 4 / 1 / 0 | 4 / 1 / 0 |

- **Sign flip 10 %, HSM:** Large loses the most points in 38 of 50 runs of the five mixed-size methods (33 of 50 in percent). All methods share the same five splits, so this is five seeds and not 50. Small minus Large carries a claim in only one of the ten settings (HeteroFL on CIFAR-10, weak).

## Does the worst size follow the data of its group?

**Answer.** Not shown on the images. The attackers' share of the rows cannot be the reason: it is exactly 10, 20 and 30 % in every group, on all four datasets. What can differ is **which classes the attackers own**, and on the images this differs little between the groups.

**Definition (before the run).** ClusterFedAvg in HSM: 15 groups of ten clients (five seeds, three sizes). Both image datasets use the same splits, so these are **the same 15 groups measured twice, not 30**. Ownership of a group: the attackers' part of each class's rows in the group, mean over the ten classes. **Rule:** "the worst size follows the group's ownership" only if the group with the highest ownership is the worst size in at least 4 of 5 seeds, in points and in percent, on both datasets, for sign flip 10 % and random flip 30 %. Luck gives 1.7 of 5, and at least 4 of 5 in 4.5 % of cases.

| Rule: the most owned group is the worst size, seeds of 5 | Sign flip 10 %, points | Sign flip 10 %, percent | Random flip 30 %, points | Random flip 30 %, percent |
|---|---:|---:|---:|---:|
| CIFAR-10 | 0 | 2 | 1 | 0 |
| Fashion-MNIST | 0 | 1 | 1 | 0 |
| Shown (every count at least 4)? | no | | | |
| 5G-NIDD (new values, own splits) | 5 | 5 | 4 | 4 |
| ToN-IoT (new values, own splits) | 2 | 2 | 3 | 3 |

| Mean ownership of the 15 groups | 10 % attackers: lowest to highest; mean gap inside a seed | 30 % attackers: lowest to highest; mean gap inside a seed |
|---|---:|---:|
| CIFAR-10 and Fashion-MNIST (same splits) | 4 to 19 %; 5 points | 21 to 37 %; 6 points |
| 5G-NIDD | 2 to 27 %; 12 points | 10 to 51 %; 23 points |
| ToN-IoT | 2 to 22 %; 8 points | 19 to 39 %; 10 points |

- **The rule fails clearly on the images** (0 to 2 of 5). ToN-IoT would fail too. 5G-NIDD would pass, with 5, 5, 4 and 4.
- **This is a weak test on the images.** Inside a seed the groups differ by 5 to 6 points of ownership, against 12 and 23 points on 5G-NIDD. So "not shown" is not "no".
- **5G-NIDD is no proof either.** With random flip 30 % the group with the highest clean score is the worst size in 4 of 5 seeds as well. The IDS values are new, stand only here and change no frozen number.
- **The start explains points, not percent.** On CIFAR-10 with random flip 30 % the group with the highest clean score loses the most points in 4 of 5 seeds, but the largest part of its score in only 1 of 5.

All possible reasons, for the two attacks of the rule:

| Dataset | Attack | Possible reason | Highest value is the worst size: points | percent | lowest macro-F1 | Rank correlation with the damage in points, 15 groups | with the damage in % | Mean inside a seed, points | in % | Groups below 15 % |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CIFAR-10 | Sign flip 10 % | ownership | 0 of 5 | 2 of 5 | 2 of 5 | +0.33 | +0.31 | -0.20 | +0.40 | 8 of 15 |
| CIFAR-10 | Sign flip 10 % | owned classes | 1 of 5 | 2.5 of 5 | 2.5 of 5 | +0.43 | +0.65 | +0.00 | +0.52 | 8 of 15 |
| CIFAR-10 | Sign flip 10 % | clean score | 2 of 5 | 1 of 5 | 1 of 5 | +0.21 | -0.22 | +0.00 | -0.40 | 8 of 15 |
| CIFAR-10 | Random flip 30 % | ownership | 1 of 5 | 0 of 5 | 2 of 5 | +0.38 | +0.31 | +0.00 | -0.20 | 3 of 15 |
| CIFAR-10 | Random flip 30 % | owned classes | 2.5 of 5 | 1.5 of 5 | 1.5 of 5 | +0.20 | +0.27 | +0.43 | +0.00 | 3 of 15 |
| CIFAR-10 | Random flip 30 % | clean score | 4 of 5 | 1 of 5 | 0 of 5 | +0.54 | -0.19 | +0.50 | -0.20 | 3 of 15 |
| Fashion-MNIST | Sign flip 10 % | ownership | 0 of 5 | 1 of 5 | 2 of 5 | +0.30 | +0.24 | +0.00 | +0.20 | 9 of 15 |
| Fashion-MNIST | Sign flip 10 % | owned classes | 1 of 5 | 1 of 5 | 2 of 5 | +0.35 | +0.41 | +0.17 | +0.17 | 9 of 15 |
| Fashion-MNIST | Sign flip 10 % | clean score | 2 of 5 | 2 of 5 | 1 of 5 | -0.01 | -0.26 | +0.00 | -0.10 | 9 of 15 |
| Fashion-MNIST | Random flip 30 % | ownership | 1 of 5 | 0 of 5 | 0 of 5 | +0.66 | +0.47 | +0.30 | +0.00 | 0 of 15 |
| Fashion-MNIST | Random flip 30 % | owned classes | 1 of 5 | 1 of 5 | 1 of 5 | +0.26 | +0.24 | -0.43 | -0.43 | 0 of 15 |
| Fashion-MNIST | Random flip 30 % | clean score | 3 of 5 | 2 of 5 | 1 of 5 | -0.06 | -0.39 | +0.20 | -0.10 | 0 of 15 |
| 5G-NIDD | Sign flip 10 % | ownership | 5 of 5 | 5 of 5 | 5 of 5 | +0.79 | +0.79 | +0.70 | +0.70 | 0 of 15 |
| 5G-NIDD | Sign flip 10 % | owned classes | 3.7 of 5 | 3.7 of 5 | 3.7 of 5 | +0.78 | +0.78 | +0.91 | +0.91 | 0 of 15 |
| 5G-NIDD | Sign flip 10 % | clean score | 2 of 5 | 2 of 5 | 2 of 5 | +0.56 | +0.56 | +0.50 | +0.50 | 0 of 15 |
| 5G-NIDD | Random flip 30 % | ownership | 4 of 5 | 4 of 5 | 3 of 5 | +0.69 | +0.79 | +0.50 | +0.60 | 0 of 15 |
| 5G-NIDD | Random flip 30 % | owned classes | 3.5 of 5 | 3.5 of 5 | 2.5 of 5 | +0.62 | +0.77 | +0.57 | +0.67 | 0 of 15 |
| 5G-NIDD | Random flip 30 % | clean score | 4 of 5 | 4 of 5 | 3 of 5 | +0.47 | +0.25 | +0.60 | +0.50 | 0 of 15 |
| ToN-IoT | Sign flip 10 % | ownership | 2 of 5 | 2 of 5 | 2 of 5 | +0.57 | +0.61 | +0.40 | +0.40 | 0 of 15 |
| ToN-IoT | Sign flip 10 % | owned classes | 2.5 of 5 | 2.5 of 5 | 2.5 of 5 | +0.46 | +0.50 | +0.42 | +0.42 | 0 of 15 |
| ToN-IoT | Sign flip 10 % | clean score | 1 of 5 | 1 of 5 | 1 of 5 | +0.21 | +0.13 | +0.20 | +0.20 | 0 of 15 |
| ToN-IoT | Random flip 30 % | ownership | 3 of 5 | 3 of 5 | 3 of 5 | +0.05 | +0.03 | +0.10 | +0.10 | 0 of 15 |
| ToN-IoT | Random flip 30 % | owned classes | 1.3 of 5 | 1.3 of 5 | 1.3 of 5 | -0.31 | -0.33 | -0.34 | -0.34 | 0 of 15 |
| ToN-IoT | Random flip 30 % | clean score | 1 of 5 | 1 of 5 | 1 of 5 | +0.14 | +0.00 | +0.00 | +0.00 | 0 of 15 |

**The 15 groups, sign flip 10 %.** Bold: macro-F1 under attack below 15 %.

| Dataset | Seed | Small: ownership, owned classes, clean, damage, left | Medium: ownership, owned classes, clean, damage, left | Large: ownership, owned classes, clean, damage, left | Most owned | Worst (points) | Worst (percent) |
|---|---:|---|---|---|---|---|---|
| CIFAR-10 | 42 | 12 %, 1, 38, 12 (31 %), 26.2 | 8 %, 0, 41, 6 (14 %), 35.0 | 10 %, 1, 32, 28 (85 %), **4.7** | Small | Large | Large |
| CIFAR-10 | 211 | 8 %, 1, 27, 18 (66 %), **9.3** | 10 %, 1, 44, 9 (20 %), 35.3 | 4 %, 0, 40, 21 (53 %), 18.9 | Medium | Large | Small |
| CIFAR-10 | 307 | 13 %, 1, 23, 2 (11 %), 20.5 | 19 %, 2, 31, 28 (90 %), **3.1** | 14 %, 1, 46, 29 (62 %), 17.8 | Medium | Large | Medium |
| CIFAR-10 | 509 | 16 %, 2, 29, 25 (85 %), **4.3** | 11 %, 1, 41, 30 (73 %), **11.2** | 12 %, 1, 42, 38 (91 %), **3.9** | Small | Large | Large |
| CIFAR-10 | 701 | 6 %, 1, 29, 21 (71 %), **8.5** | 8 %, 0, 42, 3 (8 %), 38.7 | 10 %, 1, 22, 18 (81 %), **4.3** | Large | Small | Large |
| Fashion-MNIST | 42 | 12 %, 1, 70, 53 (76 %), 16.6 | 8 %, 0, 73, 18 (24 %), 55.0 | 10 %, 1, 76, 70 (92 %), **5.9** | Small | Large | Large |
| Fashion-MNIST | 211 | 8 %, 1, 63, 49 (78 %), **14.1** | 10 %, 1, 78, 19 (25 %), 58.8 | 4 %, 0, 72, 63 (88 %), **8.9** | Medium | Large | Large |
| Fashion-MNIST | 307 | 13 %, 1, 49, 20 (42 %), 28.4 | 18 %, 2, 59, 53 (91 %), **5.3** | 14 %, 1, 73, 67 (91 %), **6.2** | Medium | Large | Large |
| Fashion-MNIST | 509 | 16 %, 2, 68, 59 (87 %), **9.0** | 12 %, 1, 75, 21 (27 %), 54.2 | 12 %, 1, 74, 66 (89 %), **8.5** | Small | Large | Large |
| Fashion-MNIST | 701 | 6 %, 1, 59, 51 (86 %), **8.5** | 8 %, 0, 77, 20 (26 %), 56.8 | 10 %, 1, 51, 47 (92 %), **4.3** | Large | Small | Large |

**The 15 groups, random flip 30 %.**

| Dataset | Seed | Small: ownership, owned classes, clean, damage, left | Medium: ownership, owned classes, clean, damage, left | Large: ownership, owned classes, clean, damage, left | Most owned | Worst (points) | Worst (percent) |
|---|---:|---|---|---|---|---|---|
| CIFAR-10 | 42 | 27 %, 2, 38, 13 (35 %), 24.8 | 21 %, 2, 41, 3 (6 %), 38.1 | 29 %, 2, 32, 11 (33 %), 21.7 | Large | Small | Small |
| CIFAR-10 | 211 | 29 %, 2, 27, 13 (49 %), **13.8** | 30 %, 3, 44, 15 (34 %), 29.1 | 25 %, 2, 40, 8 (20 %), 31.7 | Medium | Medium | Small |
| CIFAR-10 | 307 | 28 %, 3, 23, 12 (51 %), **11.4** | 37 %, 3, 31, 11 (35 %), 20.5 | 37 %, 3, 46, 20 (43 %), 26.4 | Medium | Large | Small |
| CIFAR-10 | 509 | 33 %, 3, 29, 11 (38 %), 18.2 | 31 %, 1, 41, 18 (45 %), 22.7 | 32 %, 3, 42, 22 (53 %), 19.7 | Small | Large | Large |
| CIFAR-10 | 701 | 34 %, 3, 29, 12 (42 %), 16.8 | 30 %, 3, 42, 18 (42 %), 24.2 | 32 %, 3, 22, 10 (44 %), **12.6** | Small | Medium | Large |
| Fashion-MNIST | 42 | 27 %, 2, 70, 14 (20 %), 55.8 | 21 %, 2, 73, 10 (14 %), 62.8 | 29 %, 2, 76, 15 (19 %), 61.2 | Large | Large | Small |
| Fashion-MNIST | 211 | 29 %, 2, 63, 31 (49 %), 32.0 | 30 %, 3, 78, 19 (24 %), 59.5 | 25 %, 2, 72, 17 (23 %), 55.6 | Medium | Small | Small |
| Fashion-MNIST | 307 | 28 %, 3, 49, 17 (35 %), 31.6 | 37 %, 3, 59, 19 (32 %), 40.0 | 37 %, 3, 73, 32 (44 %), 40.6 | Medium | Large | Large |
| Fashion-MNIST | 509 | 33 %, 3, 68, 18 (26 %), 50.3 | 32 %, 1, 75, 31 (41 %), 44.2 | 32 %, 3, 74, 29 (39 %), 44.8 | Small | Medium | Medium |
| Fashion-MNIST | 701 | 34 %, 3, 59, 19 (32 %), 40.2 | 30 %, 3, 77, 17 (23 %), 59.5 | 32 %, 3, 51, 24 (46 %), 27.5 | Small | Large | Large |

**Do both image datasets have the same worst size?** They share the split. If the split decided, they should agree.

| Both image datasets have the same worst size, seeds | Points | Percent | Lowest macro-F1 |
|---|---:|---:|---:|
| Sign flip 10 % | 5 of 5 | 3 of 5 | 4 of 5 |
| Random flip 30 % | 1 of 5 | 3 of 5 | 3 of 5 |
| Random flip 20 % | 4 of 5 | 4 of 5 | 4 of 5 |
| Random flip 10 % | 2 of 5 | 1 of 5 | 4 of 5 |
| Gaussian 30 % | 2 of 5 | 3 of 5 | 4 of 5 |
| Sign flip 20 % | 4 of 5 | 3 of 5 | 4 of 5 |
| Sign flip 30 % | 3 of 4 | 2 of 4 | 3 of 4 |

- Sign flip 10 % agrees in 5 of 5 seeds, but Large is the worst size in four seeds on both, so 3.4 of 5 would agree by luck alone. Random flip 30 % agrees in 1 of 5.
- The size with the lowest macro-F1 agrees more often (3 or 4 of 5), but the size with the lowest **clean** score already agrees in 4 of 5. So the split shows in the level, already without attack, and less in the damage.
- **What the design cannot separate.** In each seed one size has one group. Large can be the worst size because it is Large, or because of its ten clients. The same groups with other sizes would be needed. This is a limit and is in no plan (as for IDS, section 6b).

## F4. Lost classes: did attackers own them?

**Answer.** Ownership matters with both attacks. With random flip almost only owned classes are lost. With sign flip owned classes are nearly always lost, but most of the others too on Fashion-MNIST. Classes are balanced (10 % each), so none is rare, and the question about rarity does not exist here.

Lost: recall falls by at least 50 points. Learned: clean recall of at least 50 %. Owned: attackers hold more than half of the class's rows among the clients that train the model (30 for FedAvg, ten for ClusterFedAvg). Size models of all seeds together.

| Attack | Dataset | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM ClusterFedAvg |
|---|---|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 0 of 147 | 0 of 146 | 42 of 94 | 33 of 55 |
| Sign flip 30 % | Fashion-MNIST | 0 of 150 | 0 of 150 | 105 of 138 | 74 of 88 |
| Sign flip 20 % | CIFAR-10 | 0 of 147 | 0 of 146 | 11 of 94 | 24 of 55 |
| Sign flip 20 % | Fashion-MNIST | 0 of 150 | 0 of 150 | 30 of 138 | 84 of 113 |
| Sign flip 10 % | CIFAR-10 | 0 of 147 | 0 of 146 | 2 of 94 | 11 of 55 |
| Sign flip 10 % | Fashion-MNIST | 0 of 150 | 0 of 150 | 4 of 138 | 66 of 113 |
| Random flip 30 % | CIFAR-10 | 0 of 147 | 0 of 146 | 3 of 94 | 6 of 55 |
| Random flip 30 % | Fashion-MNIST | 0 of 150 | 0 of 150 | 3 of 138 | 17 of 113 |
| Random flip 20 % | CIFAR-10 | 0 of 147 | 0 of 146 | 0 of 94 | 1 of 55 |
| Random flip 20 % | Fashion-MNIST | 0 of 150 | 0 of 150 | 0 of 138 | 8 of 113 |
| Random flip 10 % | CIFAR-10 | 0 of 147 | 0 of 146 | 0 of 94 | 0 of 55 |
| Random flip 10 % | Fashion-MNIST | 0 of 150 | 0 of 150 | 0 of 138 | 2 of 113 |
| Gaussian 30 % | CIFAR-10 | 1 of 147 | 27 of 146 | 2 of 94 | 6 of 55 |
| Gaussian 30 % | Fashion-MNIST | 0 of 150 | 0 of 150 | 0 of 138 | 19 of 113 |

Ownership effect: fall of the recall of owned minus not owned classes, learned classes only. n below 5: in the other seeds no owned class was learned, or the run collapsed. The rank correlation is taken inside each run.

| Attack | Dataset | Condition, method | Owned: lost of learned | Not owned: lost of learned | Ownership effect on the fall of the recall, learned classes | Rank correlation with ownership inside a run | Lost classes that are owned |
|---|---|---|---:|---:|---|---|---:|
| Sign flip 30 % | CIFAR-10 | HS FedAvg | 5 of 5 | 37 of 89 | +19.9 (n = 3) | +0.47 [-0.07, 1.00] | 5 of 42 |
| Sign flip 30 % | CIFAR-10 | HSM ClusterFedAvg | 11 of 11 | 22 of 44 | +15.2 (n = 4) | +0.48 [0.17, 0.79] clear | 11 of 33 |
| Sign flip 30 % | Fashion-MNIST | HS FedAvg | 11 of 11 | 94 of 127 | +13.1 (n = 4) | +0.49 [0.20, 0.77] clear | 11 of 105 |
| Sign flip 30 % | Fashion-MNIST | HSM ClusterFedAvg | 18 of 18 | 56 of 70 | +17.7 (n = 4) | +0.60 (n = 4) | 18 of 74 |
| Sign flip 20 % | CIFAR-10 | HS FedAvg | 0 of 0 | 11 of 94 | - | +0.51 [0.32, 0.70] clear | 0 of 11 |
| Sign flip 20 % | CIFAR-10 | HSM ClusterFedAvg | 5 of 6 | 19 of 49 | +19.5 (n = 3) | +0.68 [0.55, 0.81] clear | 5 of 24 |
| Sign flip 20 % | Fashion-MNIST | HS FedAvg | 0 of 0 | 30 of 138 | - | +0.57 [0.33, 0.80] clear | 0 of 30 |
| Sign flip 20 % | Fashion-MNIST | HSM ClusterFedAvg | 16 of 16 | 68 of 97 | **+22.6** [15.9, 29.4] strong<br>+24.2 +27.3 +23.6 +13.2 +24.8 | +0.55 [0.34, 0.75] clear | 16 of 84 |
| Sign flip 10 % | CIFAR-10 | HS FedAvg | 0 of 0 | 2 of 94 | - | +0.80 [0.66, 0.95] clear | 0 of 2 |
| Sign flip 10 % | CIFAR-10 | HSM ClusterFedAvg | 2 of 2 | 9 of 53 | +40.9 (n = 2) | +0.55 [0.31, 0.78] clear | 2 of 11 |
| Sign flip 10 % | Fashion-MNIST | HS FedAvg | 0 of 0 | 4 of 138 | - | +0.40 [0.16, 0.64] clear | 0 of 4 |
| Sign flip 10 % | Fashion-MNIST | HSM ClusterFedAvg | 7 of 7 | 59 of 106 | **+33.1** [11.5, 54.6] strong<br>+38.9 +41.6 +37.4 +2.5 +45.0 | +0.23 [-0.25, 0.71] | 7 of 66 |
| Random flip 30 % | CIFAR-10 | HS FedAvg | 2 of 5 | 1 of 89 | +30.6 (n = 3) | +0.53 [0.31, 0.74] clear | 2 of 3 |
| Random flip 30 % | CIFAR-10 | HSM ClusterFedAvg | 6 of 11 | 0 of 44 | +32.8 (n = 4) | +0.78 [0.57, 1.00] clear | 6 of 6 |
| Random flip 30 % | Fashion-MNIST | HS FedAvg | 3 of 11 | 0 of 127 | +23.3 (n = 4) | +0.45 [0.17, 0.73] clear | 3 of 3 |
| Random flip 30 % | Fashion-MNIST | HSM ClusterFedAvg | 12 of 24 | 5 of 89 | **+35.7** [26.3, 45.2] strong<br>+43.4 +37.6 +34.9 +23.3 +39.4 | +0.76 [0.68, 0.84] clear | 12 of 17 |
| Random flip 20 % | CIFAR-10 | HS FedAvg | 0 of 0 | 0 of 94 | - | +0.56 [0.36, 0.76] clear | 0 of 0 |
| Random flip 20 % | CIFAR-10 | HSM ClusterFedAvg | 1 of 6 | 0 of 49 | +24.3 (n = 3) | +0.81 [0.63, 0.99] clear | 1 of 1 |
| Random flip 20 % | Fashion-MNIST | HS FedAvg | 0 of 0 | 0 of 138 | - | +0.52 [0.29, 0.75] clear | 0 of 0 |
| Random flip 20 % | Fashion-MNIST | HSM ClusterFedAvg | 7 of 16 | 1 of 97 | **+32.4** [16.7, 48.1] strong<br>+49.8 +37.4 +34.5 +20.0 +20.1 | +0.70 [0.45, 0.95] clear | 7 of 8 |
| Random flip 10 % | CIFAR-10 | HS FedAvg | 0 of 0 | 0 of 94 | - | +0.82 [0.76, 0.89] clear | 0 of 0 |
| Random flip 10 % | CIFAR-10 | HSM ClusterFedAvg | 0 of 2 | 0 of 53 | +17.8 (n = 2) | +0.77 [0.66, 0.89] clear | 0 of 0 |
| Random flip 10 % | Fashion-MNIST | HS FedAvg | 0 of 0 | 0 of 138 | - | +0.38 [0.04, 0.72] | 0 of 0 |
| Random flip 10 % | Fashion-MNIST | HSM ClusterFedAvg | 2 of 7 | 0 of 106 | +31.4 [-0.6, 63.5]<br>+63.9 +22.8 +26.7 +47.6 -3.9 | +0.48 [0.21, 0.76] clear | 2 of 2 |
| Gaussian 30 % | CIFAR-10 | HS FedAvg | 0 of 5 | 2 of 89 | +3.6 (n = 3) | +0.00 [-0.59, 0.60] | 0 of 2 |
| Gaussian 30 % | CIFAR-10 | HSM ClusterFedAvg | 1 of 11 | 5 of 44 | +3.5 (n = 4) | +0.14 [-0.22, 0.50] | 1 of 6 |
| Gaussian 30 % | Fashion-MNIST | HS FedAvg | 0 of 11 | 0 of 127 | +6.3 (n = 4) | +0.02 [-0.11, 0.15] | 0 of 0 |
| Gaussian 30 % | Fashion-MNIST | HSM ClusterFedAvg | 3 of 24 | 16 of 89 | +1.8 [-14.6, 18.2]<br>-9.2 +13.3 +17.4 -0.1 -12.2 | -0.03 [-0.37, 0.30] | 3 of 19 |

- **IID data:** flips lose no class at all (0 of 3,558 checks in the table, HOM and HM together). Gaussian noise loses 27 of 146 with ClusterFedAvg on CIFAR-10.
- **Random flip 30 %, HSM:** 6 of 11 owned classes are lost on CIFAR-10 and 12 of 24 on Fashion-MNIST, against **0 of 44 and 5 of 89** of the others. On Fashion-MNIST owned classes fall by 35.7 [26.3, 45.2] points more (strong). On CIFAR-10 one seed has no owned class that was learned, so there is no interval.
- **Sign flip 20 %, HSM:** owned classes are nearly always lost (5 of 6 on CIFAR-10, 16 of 16 on Fashion-MNIST), but so are many others (19 of 49 and 68 of 97). On Fashion-MNIST owned classes fall by **22.6** [15.9, 29.4] points more (strong). **So ownership matters with both attacks, but sign flip also destroys the other classes (owner).** Of the lost classes 79 and 81 % are not owned, because most classes are not owned.
- **Rank correlation** of the fall with ownership: clearly positive in 20 of the 23 complete cases with flips. With Gaussian noise in 0 of 4. This fits, because noise uses no labels.
- **How this fits the test above:** ownership says which class falls inside a model. It does not say which size loses most, because the groups own about equally much, and with sign flip most lost classes are not owned.
- **CIFAR-10 has few learned classes in HSM:** 55 of 150 for ClusterFedAvg. A class that was never learned cannot be lost, so counts on CIFAR-10 understate the harm of non-IID data.

**Lost by all three sizes, of those lost by at least one (HSM):**

| HSM: classes lost by all three sizes, of those lost by at least one | ClusterFedAvg | HeteroFL | FedRolex | FedDF | DC-FL |
|---|---:|---:|---:|---:|---:|
| Sign flip 30 %, CIFAR-10 | 0 of 30 | 0 of 31 | 0 of 19 | 1 of 6 (4 collapsed) | 2 of 24 (1 collapsed) |
| Sign flip 30 %, Fashion-MNIST | 11 of 36 (1 collapsed) | 10 of 37 (1 collapsed) | 5 of 42 | 13 of 18 (3 collapsed) | 11 of 17 (3 collapsed) |
| Sign flip 20 %, CIFAR-10 | 1 of 21 | 1 of 31 | 0 of 10 | 2 of 28 | 3 of 26 |
| Sign flip 20 %, Fashion-MNIST | 12 of 43 | 18 of 48 | 8 of 39 | 27 of 44 | 20 of 42 |
| Sign flip 10 %, CIFAR-10 | 0 of 10 | 1 of 13 | 0 of 5 | 1 of 23 | 2 of 15 |
| Sign flip 10 %, Fashion-MNIST | 3 of 42 | 12 of 44 | 3 of 34 | 15 of 43 | 3 of 34 |
| Random flip 30 %, CIFAR-10 | 0 of 6 | 0 of 9 | 0 of 3 | 0 of 18 | 0 of 7 |
| Random flip 30 %, Fashion-MNIST | 0 of 16 | 0 of 14 | 0 of 10 | 2 of 7 | 2 of 5 |
| Random flip 20 %, CIFAR-10 | 0 of 1 | 0 of 3 | 0 of 0 | 0 of 9 | 0 of 4 |
| Random flip 20 %, Fashion-MNIST | 0 of 8 | 0 of 9 | 0 of 1 | 2 of 5 | 1 of 7 |
| Random flip 10 %, CIFAR-10 | 0 of 0 | 0 of 1 | 0 of 0 | 0 of 1 | 0 of 3 |
| Random flip 10 %, Fashion-MNIST | 0 of 2 | 0 of 4 | 0 of 0 | 1 of 1 | 0 of 0 |
| Gaussian 30 %, CIFAR-10 | 0 of 6 | 0 of 7 | 0 of 4 | 0 of 14 | 0 of 5 |
| Gaussian 30 %, Fashion-MNIST | 0 of 18 | 0 of 8 | 0 of 10 | 0 of 25 | 1 of 8 |

- Random flip 30 % and sign flip 20 % together: FedDF 31 of 97, DC-FL 25 of 80, ClusterFedAvg 13 of 86, HeteroFL 19 of 102, FedRolex 8 of 62. Most of it is Fashion-MNIST with sign flip 20 %, where all methods are near the bottom. On CIFAR-10 FedDF has 2 of 46. So the IDS pattern (FedDF 37 of 53, DC-FL 25 of 37, ClusterFedAvg 2 of 107) is much weaker here.

## All Small minus Large results with a claim

| Attack | Dataset | Method | Small minus Large, points | Seeds 42, 211, 307, 509, 701 | In % of the clean score |
|---|---|---|---|---|---|
| Sign flip 30 % | CIFAR-10 | HM FedDF | **-3.9** [-5.4, -2.5] strong | -5.8 -2.7 -4.0 -4.0 -3.2 | **-3.1** [-4.8, -1.4] strong |
| Sign flip 30 % | CIFAR-10 | HM DC-FL | **-6.3** [-7.9, -4.6] strong | -8.5 -6.1 -6.0 -5.9 -4.8 | **-5.2** [-7.4, -3.1] strong |
| Sign flip 30 % | CIFAR-10 | HSM FedRolex | **-26.9** [-37.6, -16.2] strong; 33-96: **-24.9** | -23.0 -34.8 -33.2 -29.7 -13.8 | **-12.6** [-20.4, -4.9] strong |
| Sign flip 30 % | Fashion-MNIST | HM FedRolex | **+10.6** [6.2, 15.0] strong; 33-96: **+12.3** | +16.1 +6.9 +11.6 +8.2 +10.1 | **+18.5** [12.2, 24.9] strong |
| Sign flip 30 % | Fashion-MNIST | HM DC-FL | **-0.9** [-1.5, -0.4] strong | -1.0 -0.6 -1.1 -1.6 -0.5 | **-1.0** [-1.6, -0.4] strong |
| Sign flip 20 % | CIFAR-10 | HOM FedAvg | **+1.0** [0.2, 1.8] weak | +0.6 +1.7 +1.0 +0.2 +1.5 | **+2.6** [1.6, 3.6] strong |
| Sign flip 20 % | CIFAR-10 | HM DC-FL | **-3.4** [-4.9, -1.8] strong | -5.2 -2.4 -2.2 -3.9 -3.1 | **-3.0** [-5.0, -1.1] strong |
| Sign flip 20 % | Fashion-MNIST | HM FedRolex | **+6.4** [5.0, 7.8] strong; 33-96: **+7.4** | +6.1 +6.2 +6.6 +5.0 +8.2 | **+10.9** [8.6, 13.2] strong |
| Sign flip 20 % | Fashion-MNIST | HSM FedRolex | **-36.4** [-47.1, -25.7] strong; 33-96: **-36.4** | -38.9 -41.6 -44.0 -35.2 -22.1 | **-3.9** [-7.2, -0.6] weak |
| Sign flip 10 % | CIFAR-10 | HSM HeteroFL | **-16.2** [-28.8, -3.6] weak | -26.9 -13.7 -22.2 -17.9 -0.3 | **-25.1** [-43.8, -6.4] moderate |
| Sign flip 10 % | Fashion-MNIST | HM FedRolex | **+2.3** [1.0, 3.6] strong; 33-96: **+3.0** | +1.2 +3.4 +2.2 +1.3 +3.3 | **+3.9** [1.8, 6.0] strong |
| Random flip 30 % | CIFAR-10 | HM FedDF | **+3.8** [0.7, 6.8] weak | +0.1 +6.1 +4.6 +2.5 +5.5 | **+6.2** [2.2, 10.3] strong |
| Random flip 30 % | Fashion-MNIST | HM HeteroFL | **+2.3** [0.8, 3.7] strong | +3.1 +1.6 +2.0 +0.9 +3.8 | **+2.8** [1.2, 4.4] strong |
| Random flip 30 % | Fashion-MNIST | HM FedRolex | **+9.5** [7.9, 11.1] strong; 33-96: **+6.8** | +8.4 +9.7 +8.0 +10.4 +11.0 | **+18.7** [16.3, 21.0] strong |
| Random flip 30 % | Fashion-MNIST | HM ClusterFedAvg | **+4.9** [2.6, 7.2] strong | +4.4 +4.8 +7.3 +5.6 +2.2 | **+5.7** [3.1, 8.3] strong |
| Random flip 20 % | CIFAR-10 | HM FedDF | **+2.9** [0.5, 5.2] moderate | +1.0 +3.6 +1.4 +2.8 +5.7 | **+4.5** [1.3, 7.8] moderate |
| Random flip 20 % | Fashion-MNIST | HOM FedAvg | **+2.1** [0.1, 4.1] weak | +1.2 +4.4 +1.4 +2.9 +0.4 | **+2.4** [0.3, 4.6] weak |
| Random flip 20 % | Fashion-MNIST | HM HeteroFL | **+1.9** [1.1, 2.6] strong | +2.9 +1.7 +1.2 +1.9 +1.7 | **+2.3** [1.4, 3.1] strong |
| Random flip 20 % | Fashion-MNIST | HM FedRolex | **+7.3** [6.3, 8.3] strong; 33-96: **+5.6** | +7.6 +8.4 +7.2 +6.6 +6.5 | **+13.1** [11.7, 14.4] strong |
| Random flip 20 % | Fashion-MNIST | HM ClusterFedAvg | **+1.9** [1.0, 2.8] strong | +2.4 +2.8 +0.9 +1.9 +1.6 | **+2.3** [1.3, 3.2] strong |
| Random flip 10 % | CIFAR-10 | HOM FedAvg | **+0.9** [0.2, 1.5] weak | +0.6 +1.2 +1.1 +0.0 +1.4 | **+1.5** [0.6, 2.4] strong |
| Random flip 10 % | Fashion-MNIST | HM FedRolex | **+3.6** [2.8, 4.4] strong; 33-96: **+2.9** | +2.5 +4.0 +3.7 +3.7 +4.0 | **+6.3** [5.0, 7.5] strong |
| Targeted flip 30 % | CIFAR-10 | HOM FedAvg | **+10.0** [7.2, 12.9] strong | +13.2 +10.1 +8.5 +7.2 +11.0 | rate |
| Targeted flip 30 % | CIFAR-10 | HM HeteroFL | **+10.9** [5.1, 16.8] strong | +12.1 +17.3 +6.0 +12.6 +6.5 | rate |
| Targeted flip 30 % | CIFAR-10 | HM ClusterFedAvg | **+9.9** [2.6, 17.1] moderate | +9.8 +18.5 +2.9 +6.6 +11.4 | rate |
| Targeted flip 30 % | CIFAR-10 | HM DC-FL | **+4.6** [1.3, 7.9] moderate | +5.5 +8.4 +2.3 +2.0 +4.8 | rate |
| Targeted flip 30 % | Fashion-MNIST | HOM FedAvg | **+5.1** [2.1, 8.0] strong | +5.7 +2.9 +2.3 +7.5 +6.9 | rate |
| Targeted flip 30 % | Fashion-MNIST | HM HeteroFL | **+5.6** [2.5, 8.6] strong | +5.7 +5.9 +1.8 +5.7 +8.7 | rate |
| Targeted flip 30 % | Fashion-MNIST | HM DC-FL | **+3.6** [2.1, 5.0] strong | +3.7 +3.1 +2.2 +3.4 +5.4 | rate |
| Gaussian 30 % | CIFAR-10 | HOM FedAvg | **+15.4** [13.5, 17.3] strong | +17.5 +14.8 +16.4 +14.4 +13.8 | **+26.6** [24.2, 28.9] strong |
| Gaussian 30 % | CIFAR-10 | HM ClusterFedAvg | **+17.6** [14.5, 20.6] strong | +16.3 +21.5 +18.3 +16.3 +15.4 | **+32.4** [28.9, 36.0] strong |
| Gaussian 30 % | CIFAR-10 | HM FedDF | **+14.2** [11.8, 16.6] strong | +12.2 +17.1 +13.7 +15.0 +12.9 | **+25.8** [22.9, 28.6] strong |
| Gaussian 30 % | CIFAR-10 | HM DC-FL | **+7.5** [4.5, 10.5] strong | +3.8 +10.3 +6.9 +8.5 +7.9 | **+19.0** [15.7, 22.2] strong |
| Gaussian 30 % | CIFAR-10 | HS FedAvg | **+9.5** [4.4, 14.7] strong | +10.9 +3.8 +15.1 +9.9 +7.8 | **+27.8** [19.6, 36.1] strong |
| Gaussian 30 % | Fashion-MNIST | HOM FedAvg | **+8.5** [7.3, 9.7] strong | +7.6 +9.6 +7.3 +8.7 +9.3 | **+9.5** [8.2, 10.9] strong |
| Gaussian 30 % | Fashion-MNIST | HM HeteroFL | **+4.6** [1.7, 7.5] strong | +5.4 +3.2 +1.3 +7.3 +5.7 | **+5.7** [2.4, 8.9] strong |
| Gaussian 30 % | Fashion-MNIST | HM FedRolex | **+35.4** [34.1, 36.6] strong; 33-96: **+30.4** | +34.9 +34.1 +36.8 +36.0 +35.1 | **+61.1** [58.4, 63.8] strong |
| Gaussian 30 % | Fashion-MNIST | HM ClusterFedAvg | **+18.3** [17.2, 19.5] strong | +17.0 +19.5 +18.3 +19.0 +17.9 | **+20.5** [19.2, 21.8] strong |
| Gaussian 30 % | Fashion-MNIST | HM FedDF | **+8.5** [7.2, 9.8] strong | +7.9 +7.4 +9.6 +9.6 +7.9 | **+9.6** [8.1, 11.0] strong |
| Gaussian 30 % | Fashion-MNIST | HM DC-FL | **+7.3** [6.8, 7.9] strong | +6.7 +7.1 +7.6 +7.8 +7.4 | **+8.3** [7.7, 8.9] strong |
| Gaussian 30 % | Fashion-MNIST | HS FedAvg | **+11.3** [7.6, 14.9] strong | +11.5 +12.1 +15.5 +8.0 +9.0 | **+15.3** [10.9, 19.7] strong |
| Gaussian 30 % | Fashion-MNIST | HSM ClusterFedAvg | **+15.6** [4.9, 26.4] moderate | +27.7 +11.2 +4.7 +15.3 +19.3 | **+27.3** [16.8, 37.9] strong |
| Gaussian 30 % | Fashion-MNIST | HSM FedDF | **+16.3** [8.0, 24.6] strong | +23.2 +12.8 +23.7 +9.2 +12.7 | **+22.2** [12.4, 31.9] strong |
| Gaussian 30 % | Fashion-MNIST | HSM DC-FL | **+5.9** [4.6, 7.2] strong | +5.7 +6.8 +4.5 +6.9 +5.5 | **+8.7** [7.2, 10.1] strong |

## Sentences

- **Safe (F1):** "Under Gaussian noise with IID data, the smallest model lost more macro-F1 than the largest one with FedAvg, ClusterFedAvg, FedDF and our own method DC-FL on both image datasets." **Beside it, the exceptions on CIFAR-10 (owner):** HeteroFL shows no clear direction (-2.5 [-5.4, 0.4]). FedRolex goes the other way in points (-16.3 [-19.6, -12.9]) but not in percent of the clean score (+22.5 [19.2, 25.8]), so it carries no claim. **Do not write:** "Small models are the most vulnerable."
- **Safe (gap):** "With 10 % sign-flipping clients and non-IID data, the best and the worst size differed by 4 points of damage on CIFAR-10 and 6 on Fashion-MNIST when all clients trained one common size (FedAvg), and by 18 and 44 when each size had its own ten clients (ClusterFedAvg)." **Do not write:** "The size causes the gap", or "the data of the group cause the gap."
- **Safe (F4):** "With 30 % random flipping, ClusterFedAvg lost 12 of 24 classes that attackers mostly owned on Fashion-MNIST, but 5 of 89 others. With 20 % sign flipping on Fashion-MNIST, all 16 classes that attackers mostly owned were lost, but also 68 of 97 others." (owner's wording) **Do not write:** "Attackers only hurt the classes they own", or "ownership decides which size suffers."
- **Not to be written from the 5G-NIDD row:** "the worst size follows the attackers' classes." One of three splits passes a rule that was made for the images.

**Speaks against it:** 84 and 84 comparisons without correction for luck; HOM and HM share seeds, data and attackers; both image datasets share the split; owned classes are few (11 and 24 learned at 30 %).

**Place (owner, 26 December):** all of F1 and F4 in the appendix, with one sentence each in the main text. The group values of 5G-NIDD and ToN-IoT stay only in this file.

**IDS, one line each.** F1: partly the same. Flips at 30 % with IID data: IDS 7 for Small and 1 for Large of 24, images 5 and 3 (in points alone, as IDS was counted, 5 and 7). With non-IID data 1 of 24 on both. Gap: same direction on all four. Group test: different (5G-NIDD would pass, the three others not). F4: same direction with both attacks (rank correlation clear in 21 of 23 on IDS, 20 of 23 here). Lost by all sizes: same direction for FedDF and DC-FL, but much weaker.

## Against the first reading (sections 1 to 3)

The first reading says nothing about damage per size with noise or random flip, and nothing about lost classes. No number of it changes. Its size gap at 20 % (row 4a) stays, with the reading from Block 5.
