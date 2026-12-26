# Images: first reading, 26 December 2026

All 1,440 main runs are read (CIFAR-10 and Fashion-MNIST, five seeds). The boosted flip (65 of 160 read) and the placement test (0 of 120) are still running and are not judged here. Full registered output: `IMAGE_REGISTERED_2026-12-26.txt`, written by `tools/ids/image_analysis.py`, which was pushed before any image damage was read. Main numbers were computed a second time from the round-by-round file with separate code and agree.

Damage in points of macro-F1 (source-to-target rate for the targeted flip), rounds 65-96, positive is more damage. Clear, strong, moderate and weak as for IDS. **The wording of the five messages is the owner's decision and still open.** Four statements below need care: see the end of Block 1.

## Rules for all image results (owner, 26 December 2026)

Exploratory. Rule 1 was made **after** the FedRolex result of A4 (Block 1) had been seen, and the paper must say so.

1. **FedRolex.** The registered number for rounds 65-96 always stays in the table. A FedRolex result carries a claim only if it is also clear, in the same direction, over a whole rotation (rounds 33-96). Both numbers are always given.
2. **Low scores.** Where macro-F1 under attack is below 15 %, the score stands beside the damage in every block.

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
2. **Message 3 at 20 %.** Not only at 30 % is macro-F1 almost gone. ClusterFedAvg falls to **5.9** (CIFAR-10) and **9.4** (Fashion-MNIST), against 34.8 and 54.3 for FedAvg. It can hardly lose more. At 10 % it has 16.1 and 22.7, against 47.2 and 71.7.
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
