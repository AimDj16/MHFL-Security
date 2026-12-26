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
12. **Message 5 (server training)** names random flip in HM, names the opposite result on 5G-NIDD, and gives the collapses in HSM beside it: sign flip 30 %, of ten runs each FedDF 8, DC-FL 5, ClusterFedAvg 1. Beside the counts stands: "We found no sign that their models grew faster (five seeds, wide intervals). They stopped at shorter models than ClusterFedAvg in the same dataset and seed in 12 of 13 cases." Not "did not grow faster", and not that the counts show no danger: under our registered rule these runs ended early more often, and that is a practical disadvantage of both methods, whatever the cause. It also says that the help of FedDF under random flip is gone after the attack (+2.1 strong on CIFAR-10 and +0.3 weak on Fashion-MNIST, slightly more damage than ClusterFedAvg), and that DC-FL then leaves the same as ClusterFedAvg.
13. **Message 4 has two parts, each with its own numbers and attacker share.** "Unequal": the gap between the sizes at 10 %. "Can last": what remains at 20 %, with 10 % beside it. The same paragraph says that the image learning rate falls during training: both arms use the same schedule, so the comparison between them is fair, but the recovery time itself is not general.
14. **Shared splits, in the main text in two sentences.** Method: all datasets, methods and attacks use the same five random draws for client sizes, attackers and splits, so comparisons inside a seed are paired. Limits: agreement across datasets is not independent confirmation of anything that depends on the split.
15. **Choices made after seeing the results are named in the text for messages 2, 3, 4 and 5.** Message 2 names random and sign flips (after the image results). Message 3 stresses 20 % although 30 % is registered. Message 4 uses 10 % for the gap (after the image results). Message 5 names random flip. For messages 3 and 5 the text adds: they were written down on 24 December, after IDS and before the image results were read, so the images repeat a choice made earlier, on the same five splits.
16. **Message 2 never leaves FedRolex out silently.** First all 12 comparisons of random and sign flip on the images (10 clear, 8 with a claim), then the 8 without FedRolex (6 and 6).
17. **The weak part of the registered main results goes in the limits:** the targeted-flip rate, clear in 4 of 10.
18. **Order in the paper: message 2, 1, 3, 4, 5** (model heterogeneity alone, data heterogeneity alone, model heterogeneity added to non-IID data, unequal and lasting, server training). Model heterogeneity comes first. The numbers of the messages in the files stay as they are.
19. **Messages 3 and 4 say that both arms have the same non-IID data,** so the difference comes from going from one common size to mixed sizes. The limit stays beside it: the number of clients per model changes too (30 against ten), and so does the data behind each model.
20. **All five messages are about untargeted damage.** A sixth on targeted attacks is planned by the owner: "Targeted flips can succeed while macro-F1 barely changes, and mixed model sizes did not clearly make them stronger." It is **not written yet and not checked**. The boosted flip (D3) comes first.
21. **Numbers from Roux, Yu, Cheng and Zhang 2025b do not go into the paper** before they are checked in the paper itself. Vo et al. 2025 stays "to read" beside message 3.

## Limits for all blocks

- **CIFAR-10 and Fashion-MNIST use the same client splits (owner, 26 December; confirmed with `image_attacks.py`).** For every seed, each client has the same model size and the same attacker level on both datasets. By class position the class parts of a client differ by at most 0.19 percentage points. So two datasets with the same five splits are not two fully independent confirmations of anything that depends on the split. This changes no result.
- **All four datasets share the draws of the splits (new, Block 10).** In every seed each client has the same model size and the same attacker level on all four datasets. Who holds which class, by class position, correlates by 0.90 to 0.92 between ToN-IoT and the images, by 0.50 to 0.68 between 5G-NIDD and the others, and by 0 between different seeds. So "on all four datasets" means four datasets on the same five draws, not four independent confirmations of anything that depends on the split. This changes no number.
- **The learning rate falls** in the image runs (cosine, 50 % of the peak when the attack stops) and is constant on IDS (Block 9).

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

# Block 9: how fast does damage appear, and what remains? (G1, G2)

Impact (rounds 65-96), what is left (161-192) and recovery (impact minus left) of a run are **registered** for the images as secondary results. Everything else is **exploratory**: the blocks of rounds, onset, outcomes per run and per size, times and all comparisons between conditions.

Tool: `tools/ids/image_time.py` with `test_image_time.py`. It runs the code of `ids_onset.py` and `ids_recovery.py`. The definitions were pushed (15058cf) before the run. **Added after the first run:** the counts of runs with 10 points or more left, and the fate of every size model by its own score at the stop (IDS bins). Figure: `fig_g_images.png` (`notebooks/image_figure_time.ipynb`). The tool also prints onset at 5 and 20 points, times at 2 and 10 points, the blocks in percent and the blocks of the other attacks.

**Definitions.**
- Every score is compared with the clean run **in the same rounds**, because clean models still learn (owner).
- Limits as for IDS: onset 10 points (5, 20), recovery 5 points (2, 10), 50 points for a lost size model. In percent there is no IDS limit. The same numbers 5 and 10 are read in percent of the clean score, so no new number was chosen.
- Outcome: **recovered** (below 5 left), **partly** (5 to 10), **not recovered** (10 or more), **not hit** (below 5 at the stop and at the end), **collapsed** (counted apart).
- FedRolex: a rotation is 64 rounds. Rounds 1-32 and 65-96 are the same half, so growth compares like with like. What is left is also given over rounds 129-192.

**The learning rate falls (new limit).** The image clients use a cosine schedule: 50 % of the peak at round 96, 25 % at round 128, 7 % at round 160, 0 at the end. The mean is 82 % of the peak during the attack and 18 % afterwards. The IDS clients use a constant rate, and IDS has 160 rounds after the stop, the images 96. So recovery times of IDS and images cannot be compared directly. The schedule alone does not stop recovery: clean models still gain up to 9.5 points after round 96, and FedAvg in HS recovers from 18.9 and 29.7 points to 2.0 and 2.7.

## G1. How fast does damage appear?

**Answer.** The sign-flip damage of non-IID data grows during the attack (at 30 % on both datasets, on Fashion-MNIST also at 20 and 10 %). The extra damage of ClusterFedAvg is absent at first on CIFAR-10, but there from the first rounds on Fashion-MNIST. At 10 % it grows clearly on both.

Damage in rounds 1-32 / 33-64 / 65-96, points:

| Attack | Dataset | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 11.9 / 12.0 / 11.1 | 13.0 / 14.6 / 15.2 | 19.5 / 35.2 / 40.6 | 13.5 / 29.8 / 35.7 | 10.0 / 21.0 / 25.3 | 13.4 / 26.4 / 32.9 | 15.5 / 32.2 / 38.4 (n = 1) | 12.4 / 29.3 / 37.0 (n = 4) |
| Sign flip 30 % | Fashion-MNIST | 6.0 / 3.1 / 2.4 | 6.3 / 3.9 / 3.9 | 30.1 / 55.5 / 68.2 | 35.9 / 60.8 / 65.2 (n = 4) | 24.2 / 41.5 / 48.5 | 36.0 / 59.9 / 63.7 (n = 4) | 53.9 / 72.7 / 74.8 (n = 2) | 38.6 / 65.7 / 71.0 (n = 2) |
| Sign flip 20 % | CIFAR-10 | 6.5 / 6.4 / 5.7 | 7.0 / 7.1 / 7.0 | 11.6 / 17.6 / 18.6 | 9.2 / 24.3 / 33.6 | 6.6 / 16.1 / 21.5 | 8.2 / 21.2 / 29.3 | 11.6 / 28.5 / 36.6 | 8.0 / 22.6 / 31.9 |
| Sign flip 20 % | Fashion-MNIST | 3.0 / 1.5 / 1.2 | 3.1 / 1.8 / 1.7 | 8.1 / 16.2 / 25.4 | 25.3 / 55.0 / 64.5 | 18.2 / 36.9 / 46.9 | 25.1 / 50.6 / 58.4 | 44.9 / 67.2 / 71.0 | 26.2 / 52.3 / 61.9 |
| Sign flip 10 % | CIFAR-10 | 2.7 / 2.6 / 2.2 | 3.0 / 2.9 / 2.8 | 3.9 / 6.0 / 6.2 | 2.4 / 14.1 / 23.9 | 2.5 / 7.5 / 13.7 | 2.3 / 11.6 / 19.2 | 4.5 / 19.2 / 27.5 | 2.8 / 13.4 / 20.8 |
| Sign flip 10 % | Fashion-MNIST | 1.1 / 0.5 / 0.4 | 1.2 / 0.7 / 0.7 | 0.2 / 2.5 / 7.9 | 12.8 / 41.8 / 56.7 | 8.3 / 27.8 / 41.6 | 13.9 / 36.7 / 45.1 | 28.6 / 57.1 / 64.6 | 11.4 / 32.9 / 39.5 |
| Random flip 30 % | CIFAR-10 | 10.9 / 12.1 / 10.6 | 11.3 / 13.2 / 11.8 | 10.4 / 15.8 / 18.4 | 6.0 / 12.7 / 15.0 | 4.0 / 8.8 / 10.6 | 4.2 / 9.6 / 13.1 | 5.2 / 13.2 / 16.9 | 3.7 / 11.4 / 15.0 |
| Random flip 30 % | Fashion-MNIST | 24.9 / 17.3 / 12.0 | 26.2 / 19.2 / 12.7 | 8.2 / 12.7 / 15.6 | 11.6 / 19.7 / 20.8 | 9.2 / 14.0 / 17.5 | 10.5 / 18.9 / 20.7 | 15.0 / 14.3 / 14.3 | 11.8 / 17.7 / 16.1 |
| Random flip 20 % | CIFAR-10 | 5.5 / 5.7 / 5.1 | 6.3 / 6.6 / 5.9 | 6.5 / 11.3 / 12.3 | 4.4 / 9.5 / 10.1 | 2.4 / 5.9 / 6.7 | 3.0 / 6.9 / 9.1 | 3.4 / 9.6 / 11.8 | 3.2 / 10.8 / 13.4 |
| Random flip 20 % | Fashion-MNIST | 11.0 / 7.1 / 4.7 | 12.6 / 8.3 / 5.2 | 2.3 / 5.8 / 7.6 | 6.6 / 11.7 / 12.5 | 4.7 / 7.8 / 8.7 | 6.3 / 11.3 / 11.8 | 9.1 / 9.3 / 9.4 | 7.3 / 10.2 / 10.7 |
| Random flip 10 % | CIFAR-10 | 1.8 / 1.9 / 1.7 | 2.2 / 2.5 / 2.3 | 2.1 / 5.0 / 7.3 | 0.9 / 4.6 / 5.6 | 1.0 / 3.2 / 3.7 | 0.2 / 3.3 / 4.4 | 0.6 / 3.6 / 4.5 | 1.7 / 6.0 / 5.4 |
| Random flip 10 % | Fashion-MNIST | 1.8 / 1.0 / 0.8 | 2.2 / 1.8 / 1.2 | 0.9 / 2.3 / 3.3 | 3.0 / 5.9 / 5.8 | 2.2 / 3.6 / 4.2 | 2.8 / 4.9 / 5.5 | 5.0 / 5.9 / 4.9 | 4.9 / 6.4 / 3.4 |
| Targeted flip 30 %, rate | CIFAR-10 | 54.5 / 37.9 / 30.4 | 53.4 / 37.8 / 31.0 | 30.1 / 23.3 / 22.5 | 16.5 / 19.3 / 21.4 | 18.8 / 21.9 / 17.4 | 11.8 / 14.7 / 15.2 | 24.8 / 32.0 / 30.4 | 10.7 / 19.3 / 25.1 |
| Targeted flip 30 %, rate | Fashion-MNIST | 35.1 / 26.5 / 21.8 | 34.2 / 26.3 / 22.5 | 25.7 / 29.3 / 28.9 | 23.0 / 25.6 / 24.2 | 22.1 / 24.1 / 25.8 | 16.5 / 20.8 / 20.8 | 42.2 / 49.4 / 49.3 | 26.5 / 29.8 / 18.8 |
| Gaussian 30 % | CIFAR-10 | 20.2 / 26.1 / 28.9 | 31.7 / 40.8 / 43.9 | 13.4 / 23.0 / 26.6 | 8.1 / 17.9 / 21.9 | 6.3 / 13.6 / 17.6 | 9.1 / 17.2 / 22.6 | 10.2 / 22.1 / 28.7 | 8.0 / 19.1 / 25.4 |
| Gaussian 30 % | Fashion-MNIST | 6.8 / 7.0 / 7.7 | 16.5 / 15.1 / 15.9 | 9.9 / 9.8 / 11.4 | 14.0 / 17.2 / 18.1 | 12.9 / 19.7 / 24.8 | 17.1 / 23.6 / 24.1 | 28.0 / 29.8 / 30.4 | 15.5 / 21.3 / 21.2 |

**Does the IDS message hold?** On IDS the damage of non-IID data was there from the first rounds, and the extra damage of mixed sizes came later. Rule fixed before the run, claims on both scales:

| Sign flip | Dataset | HS - HOM clear from rounds 1-32 | HSM - HS (ClusterFedAvg) grows |
|---|---|---:|---:|
| 30 % | CIFAR-10 | yes | no |
| 30 % | Fashion-MNIST | yes | no |
| 20 % | CIFAR-10 | yes | yes |
| 20 % | Fashion-MNIST | no | no |
| 10 % | CIFAR-10 | no | yes |
| 10 % | Fashion-MNIST | no | yes |

Differences between conditions. Points with strength, five seeds, percent of the clean score:

| Attack | Dataset | Difference | Rounds 1-32 | Rounds 33-64 | Rounds 65-96 | Growth |
|---|---|---|---|---|---|---|
| Sign flip 30 % | CIFAR-10 | HS - HOM | **+7.6** [5.0, 10.2] strong<br>+8.0 +4.5 +8.1 +6.9 +10.3<br>**+42.6** in %; claim yes | **+23.1** [14.7, 31.6] strong<br>+30.9 +16.1 +21.6 +17.5 +29.5<br>**+57.1** in %; claim yes | **+29.5** [18.0, 41.1] strong<br>+41.5 +18.4 +29.1 +23.1 +35.6<br>**+62.0** in %; claim yes | **+22.0** [12.2, 31.7] strong<br>+33.5 +13.8 +20.9 +16.1 +25.3<br>**+19.3** in %; claim yes |
| Sign flip 30 % | CIFAR-10 | HSM - HS, HeteroFL | **-6.0** [-9.2, -2.7] strong<br>-4.3 -3.6 -8.8 -4.4 -8.8<br>+7.6 in %; claim no: percent | -5.4 [-14.1, 3.4]<br>-13.3 +3.2 -6.3 +0.4 -10.8<br>**+15.9** in % | -4.9 [-17.3, 7.6]<br>-14.5 +9.6 -7.0 +0.5 -13.0<br>+16.7 in % | +1.1 [-9.9, 12.2]<br>-10.2 +13.2 +1.9 +4.9 -4.1<br>+9.1 in % |
| Sign flip 30 % | CIFAR-10 | HSM - HS, FedRolex | **-9.4** [-12.1, -6.7] strong<br>-6.9 -8.4 -11.6 -8.4 -11.8<br>+3.3 in %; claim no: percent | **-14.1** [-23.1, -5.2] strong<br>-20.8 -9.5 -10.0 -7.3 -23.0<br>+10.0 in %; claim no: percent | **-15.3** [-28.2, -2.4] weak<br>-26.2 -4.6 -11.5 -7.8 -26.5<br>+10.5 in %; claim no: percent | -5.9 [-18.7, 7.0]<br>-19.3 +3.9 +0.1 +0.6 -14.7<br>+7.2 in % |
| Sign flip 30 % | CIFAR-10 | HSM - HS, ClusterFedAvg | **-6.1** [-10.3, -1.8] moderate<br>-3.9 -2.6 -9.3 -4.3 -10.2<br>**+14.0** in %; claim no: percent | -8.8 [-18.8, 1.2]<br>-16.0 -1.0 -8.0 -1.0 -18.0<br>+17.7 in % | -7.7 [-20.9, 5.6]<br>-18.1 +5.0 -8.9 +1.5 -17.8<br>+17.1 in % | -1.6 [-13.0, 9.8]<br>-14.2 +7.6 +0.4 +5.8 -7.6<br>+3.1 in % |
| Sign flip 30 % | CIFAR-10 | HM - HOM, ClusterFedAvg | **+1.2** [0.5, 1.8] strong<br>+1.0 +0.5 +2.0 +1.0 +1.3<br>**+2.5** in %; claim yes | **+2.6** [1.8, 3.4] strong<br>+3.5 +2.7 +2.3 +2.4 +1.8<br>**+3.7** in %; claim yes | **+4.2** [3.2, 5.1] strong<br>+5.4 +4.2 +3.4 +4.2 +3.5<br>**+5.6** in %; claim yes | **+3.0** [1.6, 4.5] strong<br>+4.4 +3.8 +1.5 +3.2 +2.2<br>**+3.0** in %; claim yes |
| Sign flip 30 % | Fashion-MNIST | HS - HOM | **+24.0** [16.1, 32.0] strong<br>+26.2 +17.1 +25.4 +18.5 +33.0<br>**+49.3** in %; claim yes | **+52.4** [37.8, 66.9] strong<br>+67.4 +39.8 +56.1 +41.2 +57.3<br>**+71.6** in %; claim yes | **+65.8** [58.6, 73.0] strong<br>+74.8 +62.8 +65.8 +59.1 +66.6<br>**+83.2** in %; claim yes | **+41.8** [34.6, 48.9] strong<br>+48.6 +45.7 +40.3 +40.6 +33.6<br>**+33.9** in %; claim yes |
| Sign flip 30 % | Fashion-MNIST | HSM - HS, HeteroFL | +5.8 [-4.6, 16.3]<br>+4.7 +13.1 -0.6 +15.7 -3.7<br>**+24.6** in % | +5.3 [-11.8, 22.4]<br>-4.9 +19.5 -3.2 +21.2 -6.0<br>+18.7 in % | -0.8 (n = 4)<br>- +1.3 -5.1 +9.6 -8.7 | -6.9 (n = 4)<br>- -11.8 -4.5 -6.1 -5.0 |
| Sign flip 30 % | Fashion-MNIST | HSM - HS, FedRolex | -5.9 [-15.5, 3.6]<br>-4.0 -0.9 -10.6 +2.6 -16.6<br>**+19.2** in % | -14.0 [-29.7, 1.8]<br>-25.3 -3.1 -19.0 +2.1 -24.6<br>+13.4 in % | **-19.8** [-28.3, -11.3] strong<br>-24.8 -17.0 -21.7 -9.2 -26.1<br>+5.0 in %; claim no: percent | **-13.9** [-19.5, -8.2] strong<br>-20.7 -16.1 -11.1 -11.8 -9.5<br>**-14.2** in %; claim yes |
| Sign flip 30 % | Fashion-MNIST | HSM - HS, ClusterFedAvg | +6.0 [-7.5, 19.4]<br>+11.1 +14.9 +0.1 +14.0 -10.3<br>**+29.2** in % | +4.4 [-13.6, 22.5]<br>-4.6 +20.2 -6.9 +20.5 -7.1<br>+19.6 in % | -5.3 (n = 4)<br>-6.7 - -12.7 +7.8 -9.6 | -9.0 (n = 4)<br>-17.8 - -12.8 -6.2 +0.7 |
| Sign flip 30 % | Fashion-MNIST | HM - HOM, ClusterFedAvg | +0.3 [-0.2, 0.8]<br>+0.8 +0.4 -0.4 +0.3 +0.3<br>+0.3 in % | **+0.8** [0.6, 1.1] strong<br>+1.0 +0.6 +0.6 +0.9 +1.0<br>**+0.9** in %; claim yes | **+1.5** [1.3, 1.7] strong<br>+1.4 +1.4 +1.5 +1.4 +1.8<br>**+1.7** in %; claim yes | **+1.2** [0.7, 1.8] strong<br>+0.6 +1.0 +1.9 +1.1 +1.5<br>**+1.3** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HS - HOM | **+5.1** [4.1, 6.2] strong<br>+3.6 +5.1 +5.8 +5.5 +5.5<br>**+26.5** in %; claim yes | **+11.2** [6.1, 16.3] strong<br>+6.0 +12.7 +16.0 +7.8 +13.4<br>**+28.2** in %; claim yes | **+12.8** [6.5, 19.2] strong<br>+5.9 +13.3 +19.7 +10.5 +14.8<br>**+27.8** in %; claim yes | **+7.7** [2.3, 13.2] moderate<br>+2.3 +8.1 +13.9 +5.0 +9.2<br>+1.3 in %; claim no: percent |
| Sign flip 20 % | CIFAR-10 | HSM - HS, HeteroFL | -2.4 [-7.1, 2.3]<br>+3.4 -5.5 -6.0 -1.4 -2.4<br>+9.0 in % | +6.8 [-2.6, 16.1]<br>+16.2 +2.7 -3.6 +9.9 +8.6<br>**+35.0** in % | **+15.0** [3.9, 26.1] weak<br>+25.4 +18.7 +1.3 +16.9 +12.6<br>**+51.2** in %; claim yes | **+17.4** [9.1, 25.6] strong<br>+22.0 +24.2 +7.3 +18.3 +15.0<br>**+42.2** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HSM - HS, FedRolex | -5.0 [-9.0, -1.0]<br>+0.1 -8.8 -5.4 -6.1 -5.0<br>+6.0 in % | -1.5 [-10.8, 7.9]<br>+9.3 -9.3 -6.4 +2.8 -3.8<br>+27.6 in % | +2.9 [-7.4, 13.1]<br>+13.8 +0.3 -6.5 +8.9 -2.0<br>**+39.1** in % | +7.9 [-0.6, 16.4]<br>+13.6 +9.0 -1.1 +15.0 +3.0<br>**+33.1** in % |
| Sign flip 20 % | CIFAR-10 | HSM - HS, ClusterFedAvg | -3.4 [-7.7, 1.0]<br>+1.8 -5.5 -6.5 -1.4 -5.3<br>+10.0 in % | +3.7 [-3.1, 10.5]<br>+9.7 -1.3 -0.9 +9.4 +1.5<br>**+38.3** in % | **+10.8** [2.5, 19.0] weak<br>+18.3 +7.9 +2.7 +16.9 +8.0<br>**+49.1** in %; claim yes | **+14.1** [9.8, 18.5] strong<br>+16.5 +13.4 +9.1 +18.3 +13.4<br>**+39.1** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HM - HOM, ClusterFedAvg | +0.5 [-0.2, 1.2]<br>+0.5 +0.1 +1.4 -0.1 +0.7<br>**+1.2** in % | **+0.8** [0.3, 1.3] strong<br>+0.9 +1.2 +0.9 +0.1 +0.7<br>**+1.1** in %; claim yes | **+1.3** [0.9, 1.7] strong<br>+1.6 +1.7 +0.9 +1.2 +1.2<br>**+1.8** in %; claim yes | +0.8 [-0.2, 1.8]<br>+1.1 +1.5 -0.4 +1.2 +0.5<br>+0.5 in % |
| Sign flip 20 % | Fashion-MNIST | HS - HOM | +5.1 [-2.8, 13.0]<br>-3.8 +4.6 +13.3 +2.8 +8.6<br>+11.8 in % | **+14.7** [4.9, 24.4] moderate<br>+2.9 +10.7 +22.1 +18.1 +19.7<br>**+20.4** in %; claim yes | **+24.2** [10.0, 38.4] strong<br>+5.0 +24.8 +30.1 +25.8 +35.2<br>**+30.9** in %; claim yes | **+19.1** [10.7, 27.5] strong<br>+8.8 +20.2 +16.9 +23.0 +26.6<br>**+19.2** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HSM - HS, HeteroFL | **+17.2** [4.0, 30.5] moderate<br>+33.2 +9.8 +7.6 +22.8 +12.7<br>**+41.4** in %; claim yes | **+38.8** [22.1, 55.6] strong<br>+60.4 +40.6 +25.2 +37.9 +30.1<br>**+62.2** in %; claim yes | **+39.1** [19.3, 58.9] strong<br>+63.6 +39.6 +27.5 +42.2 +22.6<br>**+60.3** in %; claim yes | **+21.9** [11.4, 32.4] strong<br>+30.4 +29.8 +19.9 +19.5 +9.9<br>**+19.0** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HSM - HS, FedRolex | +10.1 [-2.4, 22.5]<br>+27.4 +5.1 +1.8 +9.2 +6.9<br>**+43.3** in % | **+20.7** [5.1, 36.3] moderate<br>+42.4 +19.6 +11.0 +17.4 +13.3<br>**+56.4** in %; claim yes | **+21.5** [2.7, 40.3] weak<br>+45.7 +19.6 +12.5 +23.9 +5.8<br>**+55.5** in %; claim yes | +11.4 [2.2, 20.7]<br>+18.4 +14.5 +10.7 +14.7 -1.0<br>+12.2 in % |
| Sign flip 20 % | Fashion-MNIST | HSM - HS, ClusterFedAvg | **+17.0** [4.8, 29.1] moderate<br>+31.5 +14.4 +9.6 +21.7 +7.6<br>**+45.2** in %; claim yes | **+34.4** [20.1, 48.7] strong<br>+52.9 +36.1 +25.8 +33.4 +24.0<br>**+58.6** in %; claim yes | **+33.0** [13.5, 52.4] strong<br>+59.0 +32.2 +22.6 +32.0 +19.0<br>**+54.4** in %; claim yes | **+16.0** [7.3, 24.7] strong<br>+27.5 +17.9 +13.0 +10.2 +11.4<br>+9.2 in %; claim no: percent |
| Sign flip 20 % | Fashion-MNIST | HM - HOM, ClusterFedAvg | +0.1 [-0.5, 0.7]<br>+0.1 -0.0 +0.8 +0.3 -0.6<br>+0.1 in % | **+0.3** [0.1, 0.5] weak<br>+0.5 +0.0 +0.3 +0.4 +0.2<br>**+0.3** in %; claim yes | **+0.5** [0.2, 0.8] strong<br>+0.7 +0.1 +0.7 +0.5 +0.4<br>**+0.5** in %; claim yes | +0.4 [-0.2, 1.0]<br>+0.7 +0.1 -0.1 +0.2 +1.1<br>+0.4 in % |
| Sign flip 10 % | CIFAR-10 | HS - HOM | +1.2 [-2.2, 4.5]<br>+3.0 +0.7 +4.2 -2.8 +0.6<br>+7.5 in % | +3.5 [-1.9, 8.8]<br>+2.8 +2.2 +10.9 -0.3 +1.8<br>+9.1 in % | +3.9 [-3.7, 11.6]<br>+4.7 -0.2 +14.4 +1.4 -0.6<br>+8.9 in % | +2.8 [-3.0, 8.6]<br>+1.6 -0.9 +10.2 +4.1 -1.2<br>+1.4 in % |
| Sign flip 10 % | CIFAR-10 | HSM - HS, HeteroFL | -1.5 [-6.1, 3.2]<br>-2.0 -3.3 -6.0 +4.0 -0.1<br>-1.8 in % | +8.0 [-3.2, 19.3]<br>+8.6 +1.6 -3.4 +18.7 +14.6<br>+28.2 in % | **+17.7** [3.8, 31.7] weak<br>+18.2 +12.5 +1.6 +27.4 +28.8<br>**+50.1** in %; claim yes | **+19.2** [9.2, 29.2] strong<br>+20.2 +15.9 +7.6 +23.4 +29.0<br>**+51.9** in %; claim yes |
| Sign flip 10 % | CIFAR-10 | HSM - HS, FedRolex | -1.4 [-4.4, 1.5]<br>-1.9 -4.6 -2.3 +1.6 +0.0<br>+5.6 in % | +1.4 [-5.2, 8.0]<br>+0.8 -4.6 -2.7 +7.1 +6.6<br>+18.3 in % | +7.5 [-3.6, 18.7]<br>+3.1 +5.4 -4.0 +18.0 +15.1<br>**+36.3** in % | +8.9 [-0.3, 18.2]<br>+5.0 +10.0 -1.7 +16.3 +15.0<br>+30.7 in % |
| Sign flip 10 % | CIFAR-10 | HSM - HS, ClusterFedAvg | -1.6 [-6.4, 3.1]<br>-2.6 -2.8 -4.6 +5.1 -3.2<br>+1.0 in % | +5.6 [-3.7, 14.8]<br>+4.1 +2.1 +0.2 +18.7 +2.7<br>**+29.9** in % | **+13.0** [1.7, 24.2] weak<br>+8.0 +14.2 +3.2 +27.3 +12.2<br>**+44.3** in %; claim yes | **+14.6** [7.6, 21.6] strong<br>+10.6 +17.0 +7.8 +22.3 +15.4<br>**+43.2** in %; claim yes |
| Sign flip 10 % | CIFAR-10 | HM - HOM, ClusterFedAvg | +0.2 [-0.5, 0.9]<br>-0.2 +0.2 +1.1 -0.3 +0.3<br>+0.5 in % | +0.3 [-0.6, 1.2]<br>-0.6 +1.3 +0.8 +0.0 -0.1<br>+0.5 in % | +0.5 [-0.3, 1.4]<br>+0.2 +1.6 +0.8 -0.0 +0.1<br>+0.7 in % | +0.3 [-0.6, 1.2]<br>+0.3 +1.5 -0.3 +0.3 -0.2<br>+0.2 in % |
| Sign flip 10 % | Fashion-MNIST | HS - HOM | -0.9 [-8.2, 6.3]<br>-5.6 -0.8 +8.7 -1.9 -5.3<br>-1.2 in % | +2.0 [-5.2, 9.2]<br>-1.5 -1.7 +11.8 +2.8 -1.4<br>+2.8 in % | +7.6 [-1.9, 17.0]<br>+0.2 +7.4 +19.1 +1.3 +9.8<br>+9.6 in % | **+8.5** [2.9, 14.1] moderate<br>+5.8 +8.2 +10.4 +3.2 +15.0<br>**+10.8** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HSM - HS, HeteroFL | **+12.6** [5.0, 20.3] strong<br>+19.0 +6.5 +5.8 +14.1 +17.7<br>**+28.6** in %; claim yes | **+39.3** [27.1, 51.4] strong<br>+47.8 +27.9 +29.4 +46.7 +44.6<br>**+60.2** in %; claim yes | **+48.8** [29.0, 68.5] strong<br>+63.8 +31.5 +35.0 +66.1 +47.5<br>**+71.0** in %; claim yes | **+36.2** [21.8, 50.5] strong<br>+44.8 +25.0 +29.2 +52.0 +29.8<br>**+42.4** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HSM - HS, FedRolex | +8.1 [-0.3, 16.5]<br>+12.6 +2.8 +1.6 +6.0 +17.5<br>**+28.2** in % | **+25.3** [13.1, 37.5] strong<br>+34.5 +23.7 +10.2 +24.4 +33.6<br>**+56.5** in %; claim yes | **+33.7** [19.1, 48.3] strong<br>+48.1 +31.5 +17.1 +41.2 +30.6<br>**+67.5** in %; claim yes | **+25.6** [12.3, 38.9] strong<br>+35.5 +28.7 +15.4 +35.2 +13.2<br>**+39.3** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HSM - HS, ClusterFedAvg | **+13.7** [5.0, 22.3] strong<br>+21.0 +5.6 +10.0 +21.0 +10.9<br>**+32.6** in %; claim yes | **+34.2** [28.4, 40.0] strong<br>+37.6 +31.3 +29.3 +40.5 +32.2<br>**+55.0** in %; claim yes | **+37.1** [25.7, 48.5] strong<br>+46.4 +36.0 +27.4 +46.7 +29.1<br>**+57.5** in %; claim yes | **+23.4** [16.6, 30.2] strong<br>+25.4 +30.4 +17.5 +25.7 +18.2<br>**+24.9** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HM - HOM, ClusterFedAvg | +0.1 [-0.5, 0.7]<br>-0.0 -0.1 +0.9 +0.0 -0.4<br>+0.1 in % | **+0.1** [0.1, 0.2] strong<br>+0.2 +0.1 +0.2 +0.2 +0.1<br>**+0.2** in %; claim yes | **+0.3** [0.2, 0.4] strong<br>+0.3 +0.2 +0.4 +0.2 +0.3<br>**+0.3** in %; claim yes | +0.2 [-0.3, 0.7]<br>+0.3 +0.3 -0.5 +0.2 +0.6<br>+0.2 in % |

- **ClusterFedAvg against FedAvg of the same size (HSM minus HS), 10 %:** CIFAR-10 -1.6, +5.6, +13.0, growth **+14.6** [7.6, 21.6] strong. Fashion-MNIST +13.7, +34.2, +37.1, growth **+23.4** [16.6, 30.2] strong. Both also in percent (+43.2 and +24.9).
- **20 %:** CIFAR-10 growth **+14.1** [9.8, 18.5] strong. On Fashion-MNIST +16.0 is clear in points but not in percent, no claim: the models are near the bottom and cannot lose more.
- **30 %:** no growth of the extra damage. Nearly all is lost in both arms.
- **Non-IID data alone (HS minus HOM):** the damage keeps growing too. At 30 % **+22.0** [12.2, 31.7] and **+41.8** [34.6, 48.9], both scales, both strong. On Fashion-MNIST also at 20 and 10 % (+19.1 strong, +8.5 moderate). On CIFAR-10 20 % is clear in points only and 10 % not clear. At 30 % in rounds 1-32 26 % (CIFAR-10) and 36 % (Fashion-MNIST) of the later damage is there.
- **HOM and HM:** on Fashion-MNIST damage falls while the attack goes on (30 %: 6.0 to 2.4 and 6.3 to 3.9, claims). On CIFAR-10 it stays (11.9 to 11.1) or rises a little (13.0 to 15.2).

**The model's own score**, rounds 65-96 minus 33-64 (bold: clear):

| Attack | Dataset | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| No attack | CIFAR-10 | **+5.1** | **+4.8** | **+5.6** | **+5.4** | **+4.1** | **+6.5** | **+7.7** | **+7.2** |
| No attack | Fashion-MNIST | **+1.2** | **+1.1** | **+5.3** | **+4.7** | **+6.8** | **+4.4** | **+3.3** | **+4.9** |
| Sign flip 30 % | CIFAR-10 | **+6.0** | **+4.1** | +0.2 | -0.5 | -0.1 | **-0.1** | -0.1 (n = 1) | -0.2 (n = 4) |
| Sign flip 30 % | Fashion-MNIST | **+1.9** | **+1.1** | -7.5 | -0.9 (n = 4) | -0.1 | -0.1 (n = 4) | -0.2 (n = 2) | -1.2 (n = 2) |
| Sign flip 20 % | CIFAR-10 | **+5.7** | **+4.9** | **+4.6** | **-3.8** | -1.2 | **-1.7** | -0.4 | -2.1 |
| Sign flip 20 % | Fashion-MNIST | **+1.5** | **+1.2** | -3.9 | **-4.9** | -3.2 | **-3.3** | -0.5 | **-4.7** |
| Sign flip 10 % | CIFAR-10 | **+5.4** | **+4.8** | **+5.5** | **-4.4** | -2.1 | -1.1 | -0.6 | -0.2 |
| Sign flip 10 % | Fashion-MNIST | **+1.4** | **+1.1** | -0.1 | **-10.3** | **-7.0** | -3.9 | -4.2 | -1.7 |
| Random flip 30 % | CIFAR-10 | **+6.6** | **+6.1** | **+3.0** | **+3.2** | **+2.3** | **+2.9** | **+4.0** | **+3.7** |
| Random flip 30 % | Fashion-MNIST | **+6.6** | **+7.6** | **+2.4** | **+3.5** | **+3.3** | **+2.6** | +3.3 | **+6.5** |
| Gaussian 30 % | CIFAR-10 | **+2.3** | **+1.6** | **+2.0** | +1.4 | +0.2 | **+1.1** | **+1.2** | +0.9 |
| Gaussian 30 % | Fashion-MNIST | **+0.5** | +0.3 | **+3.7** | **+3.8** | **+1.7** | **+3.9** | **+2.7** | **+5.0** |

- With sign flip at 20 % HeteroFL and ClusterFedAvg get worse during training on both datasets, while every clean model still gains. HeteroFL also at 10 %.

**Every size over time**, rounds 1-32 / 33-64 / 65-96:

| Sign flip | Dataset | Condition, method | Small | Medium | Large |
|---|---|---|---:|---:|---:|
| 30 % | CIFAR-10 | HS FedAvg | 16.6 / 30.1 / 36.3 | 21.4 / 37.2 / 42.5 | 20.4 / 38.2 / 43.1 |
| 30 % | CIFAR-10 | HSM ClusterFedAvg | 12.8 / 22.0 / 27.0 | 15.3 / 31.1 / 37.4 | 12.1 / 26.1 / 34.5 |
| 30 % | Fashion-MNIST | HS FedAvg | 30.2 / 51.3 / 66.8 | 29.1 / 56.0 / 68.0 | 30.9 / 59.0 / 69.8 |
| 30 % | Fashion-MNIST | HSM ClusterFedAvg | 30.7 / 53.9 / 59.0 | 38.8 / 62.8 / 66.6 | 38.6 / 63.0 / 65.5 |
| 20 % | CIFAR-10 | HS FedAvg | 9.7 / 15.7 / 18.1 | 13.1 / 18.4 / 19.3 | 11.9 / 18.6 / 18.4 |
| 20 % | CIFAR-10 | HSM ClusterFedAvg | 8.0 / 17.5 / 24.2 | 8.0 / 23.7 / 32.0 | 8.6 / 22.5 / 31.8 |
| 20 % | Fashion-MNIST | HS FedAvg | 9.2 / 13.9 / 20.9 | 8.0 / 17.8 / 27.0 | 7.1 / 16.9 / 28.3 |
| 20 % | Fashion-MNIST | HSM ClusterFedAvg | 21.8 / 47.3 / 56.2 | 20.3 / 43.9 / 55.4 | 33.3 / 60.6 / 63.6 |
| 10 % | CIFAR-10 | HS FedAvg | 2.9 / 6.0 / 7.7 | 4.5 / 5.6 / 5.6 | 4.3 / 6.5 / 5.2 |
| 10 % | CIFAR-10 | HSM ClusterFedAvg | 2.4 / 10.1 / 15.6 | 1.6 / 9.7 / 15.2 | 2.7 / 15.0 / 26.6 |
| 10 % | Fashion-MNIST | HS FedAvg | -0.1 / 2.3 / 6.2 | 0.1 / 3.2 / 8.5 | 0.5 / 2.0 / 9.1 |
| 10 % | Fashion-MNIST | HSM ClusterFedAvg | 7.1 / 30.3 / 46.5 | 9.1 / 20.7 / 26.2 | 25.4 / 59.1 / 62.5 |

- The mean hides the sizes at 10 % in HSM. On Fashion-MNIST Large is at 59.1 in rounds 33-64, Medium at 20.7.

**Onset:** first 8-round block from which damage stays at 10 points or more until round 96, per seed (-: never):

| Attack | Dataset | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 9 1 9 1 1 | 9 9 1 1 1 | 1 9 9 9 9 | 9 9 17 9 9 | 9 25 17 17 17 | 9 9 17 9 17 | coll. coll. 9 coll. coll. | 9 coll. 17 9 17 |
| Sign flip 30 % | Fashion-MNIST | - - - - - | - - - - - | 9 1 1 1 1 | coll. 1 9 1 1 | 9 9 9 1 9 | 1 coll. 9 1 9 | coll. coll. 1 1 coll. | coll. coll. 1 9 coll. |
| Sign flip 20 % | CIFAR-10 | - - - - - | - - - - - | 9 9 17 9 9 | 9 25 33 17 17 | 17 49 17 25 25 | 9 25 25 17 25 | 9 17 17 9 17 | 9 25 33 9 25 |
| Sign flip 20 % | Fashion-MNIST | - - - - - | - - - - - | - 49 1 25 9 | 9 9 9 9 9 | 9 17 9 9 9 | 9 9 9 9 9 | 1 1 1 1 1 | 1 9 1 9 9 |
| Sign flip 10 % | CIFAR-10 | - - - - - | - - - - - | - - 25 - - | 41 65 49 25 41 | 81 - 41 49 49 | 49 57 41 25 57 | 25 49 33 25 25 | 57 - 33 25 57 |
| Sign flip 10 % | Fashion-MNIST | - - - - - | - - - - - | - 89 65 - 73 | 17 25 9 9 17 | 25 25 17 25 17 | 17 25 9 17 25 | 9 9 1 9 9 | 25 89 9 9 25 |
| Random flip 30 % | CIFAR-10 | - 9 - 9 9 | 17 9 9 9 9 | 57 17 9 17 17 | 81 33 41 25 25 | 81 - 33 73 - | - 81 57 33 57 | 25 41 41 25 33 | 33 33 49 49 73 |
| Random flip 30 % | Fashion-MNIST | - 81 - - - | - 1 - - 1 | - 41 25 33 9 | 25 17 9 9 17 | 49 41 17 9 41 | 17 17 9 17 25 | 65 9 9 65 9 | 17 - 9 81 17 |
| Gaussian 30 % | CIFAR-10 | 1 1 1 1 1 | 1 1 1 1 1 | 9 9 9 9 9 | 17 25 17 17 33 | 33 41 17 33 65 | 9 25 17 17 25 | 9 25 17 9 17 | 17 17 33 25 25 |
| Gaussian 30 % | Fashion-MNIST | - - - - - | 1 1 1 1 1 | 33 65 73 - 73 | 9 9 9 1 65 | 9 17 17 9 9 | 1 9 9 1 17 | 1 1 1 1 1 | 17 9 33 9 1 |

- **Sign flip 10 %:** ClusterFedAvg reaches 10 points in all ten runs (rounds 25 to 57 on CIFAR-10, 9 to 25 on Fashion-MNIST), FedAvg in HS in one and three of five.
- **Other attacks (exploratory).** Random flip 30 % on Fashion-MNIST hurts IID models more at first (HS minus HOM **-16.6** [-22.1, -11.2] in rounds 1-32), and no longer in rounds 65-96 (+3.7, not clear). The growth of +20.3 [15.3, 25.3] is strong on both scales. On CIFAR-10 +8.4 is clear in points only.

**Clean macro-F1** in the same blocks:

| Dataset | Condition, method | Rounds 1-32 | 33-64 | 65-96 | 161-192 |
|---|---|---:|---:|---:|---:|
| CIFAR-10 | HOM FedAvg | 55.7 | 73.8 | 78.9 | 83.2 |
| CIFAR-10 | HM HeteroFL | 50.5 | 70.0 | 75.3 | 79.3 |
| CIFAR-10 | HM FedRolex | 37.1 | 51.3 | 56.7 | 63.3 |
| CIFAR-10 | HM ClusterFedAvg | 54.5 | 72.4 | 77.2 | 80.2 |
| CIFAR-10 | HM FedDF | 54.1 | 71.2 | 75.9 | 78.3 |
| CIFAR-10 | HM DC-FL | 55.1 | 72.4 | 76.7 | 79.8 |
| CIFAR-10 | HS FedAvg | 30.3 | 47.8 | 53.4 | 63.9 |
| CIFAR-10 | HSM HeteroFL | 18.6 | 32.9 | 38.4 | 46.2 |
| CIFAR-10 | HSM FedRolex | 14.6 | 24.5 | 28.6 | 33.7 |
| CIFAR-10 | HSM ClusterFedAvg | 17.2 | 28.8 | 35.3 | 46.4 |
| CIFAR-10 | HSM FedDF | 18.8 | 34.6 | 42.3 | 43.7 |
| CIFAR-10 | HSM DC-FL | 16.9 | 31.8 | 39.0 | 46.9 |
| Fashion-MNIST | HOM FedAvg | 84.1 | 90.9 | 92.2 | 93.3 |
| Fashion-MNIST | HM HeteroFL | 80.1 | 89.0 | 90.8 | 92.1 |
| Fashion-MNIST | HM FedRolex | 60.3 | 71.9 | 79.1 | 85.7 |
| Fashion-MNIST | HM ClusterFedAvg | 83.8 | 90.5 | 91.7 | 92.4 |
| Fashion-MNIST | HM FedDF | 83.6 | 90.1 | 91.3 | 91.9 |
| Fashion-MNIST | HM DC-FL | 84.5 | 90.9 | 91.8 | 92.4 |
| Fashion-MNIST | HS FedAvg | 54.0 | 74.4 | 79.7 | 85.9 |
| Fashion-MNIST | HSM HeteroFL | 44.2 | 64.9 | 69.5 | 71.6 |
| Fashion-MNIST | HSM FedRolex | 31.6 | 46.3 | 53.1 | 60.4 |
| Fashion-MNIST | HSM ClusterFedAvg | 41.9 | 63.3 | 67.8 | 70.2 |
| Fashion-MNIST | HSM FedDF | 59.5 | 76.0 | 79.4 | 79.3 |
| Fashion-MNIST | HSM DC-FL | 45.7 | 69.4 | 74.3 | 83.2 |

**Speaks against it:** (1) an early model has little to lose (clean ClusterFedAvg in HSM: 17.2 and 41.9 in rounds 1-32), so growth in points is partly growth of what can be lost. The percent values guard against that. (2) The attack starts on an untrained model. (3) It ends at round 96, so we do not know whether the growth goes on. (4) At 20 and 30 % the bottom limits the growth.

**Safe (G1):** "With 10 % sign-flipping clients and non-IID data, the extra damage of ClusterFedAvg over FedAvg of the same size grew during the attack on both image datasets, from -1.6 to +13.0 points on CIFAR-10 and from +13.7 to +37.1 on Fashion-MNIST (rounds 1-32 to 65-96)." **Do not write:** "The damage of mixed sizes needs time", or "short attacks are harmless" (on Fashion-MNIST it is there from the first rounds).

**IDS (G1): partly the same.** The growth of ClusterFedAvg's extra damage: same direction. Different: on Fashion-MNIST it does not start at zero, and on the images the damage of non-IID data alone grows too, also in percent.

## G2. What remains after the attack stops?

**Answer.** With non-IID data and mixed sizes, sign-flip damage stays until the end, already at 10 % attackers. With non-IID data alone it disappears at 10 and 20 %, but at 30 % only in part. What remains goes with **how deep a model had fallen when the attack stopped**. Gaussian noise leaves damage as well, on CIFAR-10 in every condition.

**Like with like:** FedAvg in HS against ClusterFedAvg in HSM, rounds 161-192:

| Sign flip | Dataset | Condition, method | Runs with 10 points or more left | Size models with 10 or more left | Size models that lost 50 or more |
|---|---|---|---:|---:|---:|
| 30 % | CIFAR-10 | HS FedAvg | 3 of 5 | 8 of 15 | 6 of 15 |
| 30 % | CIFAR-10 | HSM ClusterFedAvg | 5 of 5 | 15 of 15 | 4 of 15 |
| 30 % | Fashion-MNIST | HS FedAvg | 4 of 5 | 12 of 15 | 7 of 15 |
| 30 % | Fashion-MNIST | HSM ClusterFedAvg | 4 of 4, 1 collapsed | 12 of 12 | 12 of 12 |
| 20 % | CIFAR-10 | HS FedAvg | 0 of 5 | 0 of 15 | 0 of 15 |
| 20 % | CIFAR-10 | HSM ClusterFedAvg | 5 of 5 | 13 of 15 | 1 of 15 |
| 20 % | Fashion-MNIST | HS FedAvg | 0 of 5 | 0 of 15 | 0 of 15 |
| 20 % | Fashion-MNIST | HSM ClusterFedAvg | 5 of 5 | 13 of 15 | 8 of 15 |
| 10 % | CIFAR-10 | HS FedAvg | 0 of 5 | 0 of 15 | 0 of 15 |
| 10 % | CIFAR-10 | HSM ClusterFedAvg | 4 of 5 | 9 of 15 | 0 of 15 |
| 10 % | Fashion-MNIST | HS FedAvg | 0 of 5 | 0 of 15 | 0 of 15 |
| 10 % | Fashion-MNIST | HSM ClusterFedAvg | 5 of 5 | 10 of 15 | 6 of 15 |

- **20 %: none of five against all five, on both datasets.** 10 %: none of five against four (CIFAR-10) and five (Fashion-MNIST). In percent of the clean score, at 10 and at 20 %: none of five against five of five on both.
- **30 % in HS splits.** Seeds 42 and 701 keep 58 to 70 points, 74 to 95 % of the clean score. The other seeds keep 6 to 11 (CIFAR-10) and 9 to 41 (Fashion-MNIST). The mean of 28.8 and 40.3 describes no single run.
- **IDS (frozen, both datasets together):** 30 % 1 of 10 against 7 of 8 (2 collapsed), 20 % 0 of 10 against 6 of 10, 10 % 0 of 10 against 2 of 10.

**All attacks, runs with 10 points or more left:**

| Runs with 10 points or more left | Dataset | HOM (one method) | HM (five methods) | HS (one method) | HSM (five methods) |
|---|---|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 0 of 5 | 0 of 25 | 3 of 5 | 19 of 19, 6 collapsed |
| Sign flip 30 % | Fashion-MNIST | 0 of 5 | 0 of 25 | 4 of 5 | 16 of 16, 9 collapsed |
| Sign flip 20 % | CIFAR-10 | 0 of 5 | 0 of 25 | 0 of 5 | 24 of 25 |
| Sign flip 20 % | Fashion-MNIST | 0 of 5 | 0 of 25 | 0 of 5 | 25 of 25 |
| Sign flip 10 % | CIFAR-10 | 0 of 5 | 0 of 25 | 0 of 5 | 16 of 25 |
| Sign flip 10 % | Fashion-MNIST | 0 of 5 | 0 of 25 | 0 of 5 | 24 of 25 |
| Random flip 30 % | CIFAR-10 | 0 of 5 | 0 of 25 | 0 of 5 | 0 of 25 |
| Random flip 30 % | Fashion-MNIST | 0 of 5 | 0 of 25 | 0 of 5 | 0 of 25 |
| Random flip 20 % | CIFAR-10 | 0 of 5 | 0 of 25 | 0 of 5 | 0 of 25 |
| Random flip 20 % | Fashion-MNIST | 0 of 5 | 0 of 25 | 0 of 5 | 0 of 25 |
| Random flip 10 % | CIFAR-10 | 0 of 5 | 0 of 25 | 0 of 5 | 0 of 25 |
| Random flip 10 % | Fashion-MNIST | 0 of 5 | 0 of 25 | 0 of 5 | 0 of 25 |
| Targeted flip 30 %, rate | CIFAR-10 | 0 of 5 | 0 of 25 | 0 of 5 | 2 of 25 |
| Targeted flip 30 %, rate | Fashion-MNIST | 0 of 5 | 0 of 25 | 0 of 5 | 1 of 25 |
| Gaussian 30 % | CIFAR-10 | 5 of 5 | 25 of 25 | 5 of 5 | 25 of 25 |
| Gaussian 30 % | Fashion-MNIST | 0 of 5 | 5 of 25 | 0 of 5 | 19 of 25 |

- **Sign flip:** none of 180 runs with IID data (HOM, HM), 7 of 30 in HS, 124 of 135 finished runs in HSM, and 15 collapsed. HM and HSM hold five methods and HOM and HS one, so do not compare these counts directly.
- **Gaussian noise:** all 60 runs on CIFAR-10, also with IID data and FedAvg (20.6 [19.7, 21.5] left, 25 % of the clean score). On Fashion-MNIST 24 of 60: FedRolex in HM and 19 of 25 in HSM.
- **Random flip:** 0 of 360 runs. **Targeted flip (rate):** 3 of 120, all with server training in HSM.

**How many recover?** Recovered / partly / not recovered, mean of the sizes, points:

| Attack | Dataset | HOM FedAvg | HM HeteroFL | HM FedRolex | HM ClusterFedAvg | HM FedDF | HM DC-FL | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 3 / 2 / 0 | 1 / 4 / 0 | 0 / 5 / 0 | 1 / 4 / 0 | 0 / 5 / 0 | 5 / 0 / 0 | 0 / 2 / 3 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 1; collapsed 4 | 0 / 0 / 3; collapsed 2 |
| Sign flip 30 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 5 / 0 / 0 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 1 / 4 | 0 / 0 / 4; collapsed 1 | 0 / 0 / 5 | 0 / 0 / 4; collapsed 1 | 0 / 0 / 1; collapsed 4 | 0 / 0 / 2; collapsed 3 |
| Sign flip 20 % | CIFAR-10 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 0 / 0 / 5 | 0 / 1 / 4 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |
| Sign flip 20 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 5 / 0 / 0 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |
| Sign flip 10 % | CIFAR-10 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 2 / 0 / 0; not hit 3 | 1 / 1 / 3 | 3 / 0 / 2 | 0 / 1 / 4 | 0 / 1 / 4 | 2 / 0 / 3 |
| Sign flip 10 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 3 / 0 / 0; not hit 2 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 1 / 0 / 4 |
| Random flip 30 % | CIFAR-10 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 4 / 1 / 0 | 4 / 1 / 0 | 5 / 0 / 0 | 4 / 1 / 0 | 5 / 0 / 0 |
| Random flip 30 % | Fashion-MNIST | 5 / 0 / 0 | 3 / 0 / 0; not hit 2 | 5 / 0 / 0 | 5 / 0 / 0 | 0 / 0 / 0; not hit 5 | 4 / 0 / 0; not hit 1 | 5 / 0 / 0 | 3 / 2 / 0 | 3 / 2 / 0 | 4 / 1 / 0 | 5 / 0 / 0 | 3 / 2 / 0 |
| Random flip 20 % | CIFAR-10 | 1 / 0 / 0; not hit 4 | 2 / 0 / 0; not hit 3 | 5 / 0 / 0 | 5 / 0 / 0 | 1 / 0 / 0; not hit 4 | 2 / 0 / 0; not hit 3 | 5 / 0 / 0 | 5 / 0 / 0 | 3 / 0 / 0; not hit 2 | 5 / 0 / 0 | 5 / 0 / 0 | 3 / 1 / 0; not hit 1 |
| Random flip 20 % | Fashion-MNIST | 1 / 0 / 0; not hit 4 | 0 / 0 / 0; not hit 5 | 5 / 0 / 0 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 4 / 0 / 0; not hit 1 | 4 / 1 / 0 | 3 / 1 / 0; not hit 1 | 5 / 0 / 0 | 4 / 0 / 0; not hit 1 | 2 / 1 / 0; not hit 2 |
| Random flip 10 % | CIFAR-10 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 5 / 0 / 0 | 3 / 0 / 0; not hit 2 | 3 / 0 / 0; not hit 2 | 2 / 0 / 0; not hit 3 | 3 / 0 / 0; not hit 2 | 3 / 0 / 0; not hit 2 |
| Random flip 10 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 1 / 0 / 0; not hit 4 | 2 / 1 / 0; not hit 2 | 2 / 0 / 0; not hit 3 | 2 / 0 / 0; not hit 3 | 1 / 0 / 0; not hit 4 | 2 / 0 / 0; not hit 3 |
| Targeted flip 30 %, rate | CIFAR-10 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 1 / 2 / 0; not hit 2 | 5 / 0 / 0 | 4 / 0 / 1 | 2 / 0 / 1; not hit 2 |
| Targeted flip 30 %, rate | Fashion-MNIST | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 4 / 0 / 0; not hit 1 | 5 / 0 / 0 | 4 / 0 / 0; not hit 1 | 2 / 2 / 0; not hit 1 | 3 / 0 / 1; not hit 1 |
| Gaussian 30 % | CIFAR-10 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |
| Gaussian 30 % | Fashion-MNIST | 5 / 0 / 0 | 5 / 0 / 0 | 0 / 0 / 5 | 0 / 5 / 0 | 0 / 5 / 0 | 5 / 0 / 0 | 1 / 4 / 0 | 1 / 2 / 2 | 0 / 0 / 5 | 1 / 2 / 2 | 0 / 0 / 5 | 0 / 0 / 5 |

The same in percent of the clean score:

| Attack | Dataset | HOM FedAvg | HM HeteroFL | HM FedRolex | HM ClusterFedAvg | HM FedDF | HM DC-FL | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 1 / 4 / 0 | 0 / 5 / 0 | 0 / 0 / 5 | 0 / 5 / 0 | 0 / 5 / 0 | 0 / 5 / 0 | 0 / 2 / 3 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 1; collapsed 4 | 0 / 0 / 3; collapsed 2 |
| Sign flip 30 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 3 / 2 / 0 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 5 | 0 / 0 / 4; collapsed 1 | 0 / 0 / 5 | 0 / 0 / 4; collapsed 1 | 0 / 0 / 1; collapsed 4 | 0 / 0 / 2; collapsed 3 |
| Sign flip 20 % | CIFAR-10 | 5 / 0 / 0 | 5 / 0 / 0 | 0 / 5 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 4 / 1 / 0 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |
| Sign flip 20 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 4 / 0 / 0; not hit 1 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 5 / 0 / 0 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |
| Sign flip 10 % | CIFAR-10 | 0 / 0 / 0; not hit 5 | 1 / 0 / 0; not hit 4 | 4 / 0 / 0; not hit 1 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 3 / 0 / 0; not hit 2 | 0 / 1 / 4 | 0 / 2 / 3 | 0 / 0 / 5 | 0 / 0 / 5 | 1 / 1 / 3 |
| Sign flip 10 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 3 / 0 / 0; not hit 2 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 1 / 4 |
| Random flip 30 % | CIFAR-10 | 5 / 0 / 0 | 5 / 0 / 0 | 3 / 2 / 0 | 5 / 0 / 0 | 4 / 1 / 0 | 5 / 0 / 0 | 4 / 1 / 0 | 2 / 2 / 1 | 0 / 2 / 3 | 2 / 2 / 1 | 4 / 0 / 1 | 2 / 3 / 0 |
| Random flip 30 % | Fashion-MNIST | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 5 / 0 / 0 | 1 / 0 / 0; not hit 4 | 4 / 0 / 0; not hit 1 | 5 / 0 / 0 | 3 / 0 / 2 | 1 / 2 / 2 | 4 / 1 / 0 | 4 / 1 / 0 | 3 / 2 / 0 |
| Random flip 20 % | CIFAR-10 | 5 / 0 / 0 | 5 / 0 / 0 | 4 / 1 / 0 | 5 / 0 / 0 | 4 / 0 / 0; not hit 1 | 5 / 0 / 0 | 3 / 2 / 0 | 4 / 1 / 0 | 1 / 3 / 1 | 4 / 1 / 0 | 2 / 2 / 1 | 4 / 0 / 1 |
| Random flip 20 % | Fashion-MNIST | 1 / 0 / 0; not hit 4 | 1 / 0 / 0; not hit 4 | 5 / 0 / 0 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 5 / 0 / 0 | 4 / 0 / 1 | 2 / 2 / 1 | 5 / 0 / 0 | 5 / 0 / 0 | 1 / 2 / 0; not hit 2 |
| Random flip 10 % | CIFAR-10 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 3 / 0 / 0; not hit 2 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 5 / 0 / 0 | 4 / 0 / 0; not hit 1 | 0 / 3 / 1; not hit 1 | 4 / 0 / 0; not hit 1 | 3 / 1 / 0; not hit 1 | 4 / 0 / 0; not hit 1 |
| Random flip 10 % | Fashion-MNIST | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 0 / 0 / 0; not hit 5 | 2 / 0 / 0; not hit 3 | 3 / 0 / 1; not hit 1 | 4 / 0 / 0; not hit 1 | 4 / 0 / 0; not hit 1 | 2 / 0 / 0; not hit 3 | 2 / 0 / 0; not hit 3 |
| Gaussian 30 % | CIFAR-10 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |
| Gaussian 30 % | Fashion-MNIST | 5 / 0 / 0 | 3 / 2 / 0 | 0 / 0 / 5 | 0 / 5 / 0 | 0 / 5 / 0 | 3 / 2 / 0 | 1 / 4 / 0 | 0 / 2 / 3 | 0 / 0 / 5 | 0 / 2 / 3 | 0 / 0 / 5 | 0 / 0 / 5 |

Runs in which **every size** that was hit has recovered on **both scales**, of the runs with a size that was hit:

| Attack | Dataset | HOM FedAvg | HM HeteroFL | HM FedRolex | HM ClusterFedAvg | HM FedDF | HM DC-FL | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 1; collapsed 4 | 0 of 3; collapsed 2 |
| Sign flip 30 % | Fashion-MNIST | 0 of 0 | 1 of 1 | 0 of 5 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 5 | 0 of 4; collapsed 1 | 0 of 5 | 0 of 4; collapsed 1 | 0 of 1; collapsed 4 | 0 of 2; collapsed 3 |
| Sign flip 20 % | CIFAR-10 | 2 of 5 | 4 of 5 | 0 of 5 | 4 of 5 | 2 of 5 | 4 of 5 | 1 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | 0 of 0 | 0 of 0 | 0 of 4 | 0 of 0 | 0 of 0 | 0 of 0 | 1 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | 0 of 0 | 0 of 0 | 1 of 3 | 0 of 0 | 0 of 0 | 0 of 0 | 3 of 4 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 1 of 5 |
| Sign flip 10 % | Fashion-MNIST | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 3 of 3 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Random flip 30 % | CIFAR-10 | 4 of 5 | 4 of 5 | 0 of 5 | 4 of 5 | 1 of 5 | 5 of 5 | 1 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Random flip 30 % | Fashion-MNIST | 5 of 5 | 5 of 5 | 3 of 5 | 5 of 5 | 2 of 2 | 4 of 4 | 3 of 5 | 1 of 5 | 1 of 5 | 0 of 5 | 4 of 5 | 1 of 5 |
| Random flip 20 % | CIFAR-10 | 4 of 5 | 4 of 4 | 3 of 5 | 5 of 5 | 1 of 3 | 4 of 4 | 0 of 5 | 2 of 5 | 1 of 5 | 3 of 5 | 2 of 5 | 0 of 5 |
| Random flip 20 % | Fashion-MNIST | 1 of 1 | 1 of 1 | 5 of 5 | 5 of 5 | 0 of 0 | 0 of 0 | 5 of 5 | 0 of 5 | 1 of 4 | 3 of 5 | 5 of 5 | 0 of 3 |
| Random flip 10 % | CIFAR-10 | 0 of 0 | 0 of 0 | 2 of 2 | 0 of 0 | 0 of 0 | 0 of 0 | 4 of 5 | 3 of 4 | 0 of 3 | 2 of 4 | 3 of 4 | 2 of 4 |
| Random flip 10 % | Fashion-MNIST | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 2 of 2 | 1 of 4 | 0 of 2 | 2 of 5 | 3 of 3 | 2 of 2 |
| Targeted flip 30 %, rate | CIFAR-10 | 5 of 5 | 5 of 5 | 2 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 3 of 5 | 4 of 5 | 2 of 5 | 4 of 5 | 3 of 5 | 4 of 5 |
| Targeted flip 30 %, rate | Fashion-MNIST | 5 of 5 | 5 of 5 | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 3 of 5 | 4 of 5 | 2 of 5 | 5 of 5 | 3 of 5 | 3 of 5 |
| Gaussian 30 % | CIFAR-10 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Gaussian 30 % | Fashion-MNIST | 1 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |

- **Sign flip in HSM:** 7 of 135 finished runs recover in points, all at 10 % (FedRolex 3 and HeteroFL 1 on CIFAR-10, DC-FL 2 and 1). With every size and both scales it is 1 of 135.
- **FedAvg in HS at 20 %:** all ten runs recover in the mean, but with every size on both scales only two. What is left there is small: no size model keeps more than 5.9 points.
- **HM at 30 % on CIFAR-10:** 18 of 25 runs keep 5 to 10 points. Small, but still there.

**How much is left?** Registered values with five seeds:

| Attack | Dataset | Condition, method | At the stop, 89-96 | Left, 161-192 | Left, % of clean | Recovery I - L | Macro-F1: attacked / clean, 161-192 | Collapsed |
|---|---|---|---|---|---|---|---|---|
| Sign flip 30 % | CIFAR-10 | HOM FedAvg | **+10.9** [10.2, 11.5] strong<br>+10.6 +11.6 +10.5 +10.3 +11.2 | **+4.9** [4.2, 5.6] strong<br>+4.8 +5.5 +4.0 +4.8 +5.4 | **+6.0** [5.1, 6.9] strong<br>+5.9 +6.8 +4.9 +5.8 +6.6 | **+6.2** [5.4, 6.9] strong<br>+6.2 +6.2 +7.1 +5.7 +5.7 | 78.3 / 83.2 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HM HeteroFL | **+14.5** [12.9, 16.1] strong<br>+16.1 +14.3 +12.5 +14.8 +14.7 | **+5.5** [4.4, 6.5] strong<br>+6.1 +5.8 +4.0 +5.6 +5.9 | **+7.0** [5.7, 8.3] strong<br>+7.7 +7.3 +5.1 +7.1 +7.5 | **+8.9** [8.0, 9.8] strong<br>+10.2 +8.5 +8.6 +8.8 +8.5 | 73.8 / 79.3 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HM FedRolex | **+15.2** [13.4, 17.0] strong<br>+17.5 +14.1 +14.1 +14.6 +15.7 | **+7.8** [6.3, 9.3] strong; 129-192: **+8.7**<br>+9.7 +7.2 +6.8 +8.1 +7.1 | **+14.0** [11.5, 16.5] strong<br>+17.3 +13.1 +12.4 +14.5 +12.6 | **+6.9** [5.8, 8.0] strong; whole rotations: **+5.6**<br>+6.5 +6.7 +7.7 +5.7 +7.9 | 55.5 / 63.3 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HM ClusterFedAvg | **+15.6** [14.7, 16.6] strong<br>+16.5 +16.3 +14.8 +15.4 +15.2 | **+5.1** [4.6, 5.6] strong<br>+5.3 +5.0 +5.0 +4.4 +5.5 | **+6.4** [5.8, 6.9] strong<br>+6.6 +6.3 +6.3 +5.6 +6.9 | **+10.2** [9.1, 11.2] strong<br>+11.1 +10.9 +9.6 +10.2 +9.1 | 75.2 / 80.2 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HM FedDF | **+14.4** [13.7, 15.1] strong<br>+15.0 +14.1 +14.3 +14.9 +13.6 | **+5.6** [5.0, 6.2] strong<br>+5.3 +6.0 +5.2 +5.4 +6.3 | **+7.2** [6.4, 7.9] strong<br>+6.7 +7.6 +6.6 +6.9 +8.0 | **+8.4** [7.1, 9.8] strong<br>+9.4 +7.8 +8.9 +9.2 +6.8 | 72.7 / 78.3 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HM DC-FL | **+13.5** [12.6, 14.4] strong<br>+13.2 +12.5 +13.9 +13.8 +14.3 | **+4.6** [4.2, 5.0] strong<br>+4.1 +4.8 +4.5 +4.9 +4.9 | **+5.8** [5.3, 6.3] strong<br>+5.2 +6.0 +5.6 +6.1 +6.2 | **+8.5** [7.8, 9.2] strong<br>+9.0 +7.6 +8.9 +8.4 +8.8 | 75.2 / 79.8 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HS FedAvg | **+42.5** [31.9, 53.1] strong<br>+54.1 +32.2 +42.9 +36.7 +46.7 | +28.8 [-7.2, 64.7]<br>+62.5 +6.2 +11.2 +5.7 +58.2 | +45.2 [-11.1, 101.5]<br>+95.4 +9.2 +17.8 +9.5 +94.1 | +11.8 [-13.9, 37.6]<br>-10.0 +23.9 +29.0 +27.8 -11.5 | 35.2 / 63.9 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HSM HeteroFL | **+37.0** [31.9, 42.2] strong<br>+41.0 +42.0 +33.3 +33.8 +34.9 | **+37.3** [30.2, 44.4] strong<br>+47.0 +38.0 +33.8 +34.6 +33.3 | **+80.3** [72.1, 88.4] strong<br>+91.4 +77.0 +75.1 +76.9 +80.9 | -1.6 [-6.9, 3.7]<br>-9.0 +1.7 -0.5 -0.7 +0.4 | **8.9** / 46.2 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HSM FedRolex | **+26.9** [22.4, 31.4] strong<br>+28.3 +27.2 +30.5 +27.8 +20.9 | **+29.2** [26.0, 32.3] strong; 129-192: **+28.7**<br>+30.2 +30.9 +30.6 +29.3 +24.7 | **+84.4** [81.0, 87.9] strong<br>+88.2 +82.0 +81.9 +83.5 +86.5 | **-3.9** [-5.5, -2.3] strong; whole rotations: **-5.5**<br>-3.9 -5.3 -1.9 -3.6 -4.5 | **4.5** / 33.7 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HSM ClusterFedAvg | **+34.6** [31.4, 37.8] strong<br>+34.6 +37.5 +33.8 +36.3 +30.7 | **+43.9** [38.9, 48.9] strong<br>+47.3 +47.9 +42.4 +44.0 +37.9 | **+94.2** [92.2, 96.3] strong<br>+95.6 +95.6 +92.0 +95.0 +93.0 | **-11.0** [-13.3, -8.6] strong<br>-12.9 -12.8 -11.0 -9.0 -9.0 | **2.5** / 46.4 | 0 of 5 |
| Sign flip 30 % | CIFAR-10 | HSM FedDF | +40.5 (n = 1)<br>- - +40.5 - - | +38.1 (n = 1)<br>- - +38.1 - - | +94.0 (n = 1)<br>- - +94.0 - - | +0.3 (n = 1)<br>- - +0.3 - - | **2.4** / 43.7 | 4 of 5 |
| Sign flip 30 % | CIFAR-10 | HSM DC-FL | +40.5 (n = 3)<br>- - +37.2 +45.2 +39.3 | +45.1 (n = 3)<br>- - +43.4 +47.0 +44.7 | +95.3 (n = 3)<br>- - +95.6 +95.2 +95.2 | -8.9 (n = 3)<br>- - -8.5 -6.3 -11.8 | **2.2** / 46.9 | 2 of 5 |
| Sign flip 30 % | Fashion-MNIST | HOM FedAvg | **+2.4** [2.3, 2.4] strong<br>+2.4 +2.4 +2.4 +2.3 +2.4 | **+0.7** [0.7, 0.8] strong<br>+0.7 +0.7 +0.7 +0.8 +0.9 | **+0.8** [0.7, 0.9] strong<br>+0.7 +0.7 +0.8 +0.8 +0.9 | **+1.7** [1.5, 1.8] strong<br>+1.7 +1.7 +1.8 +1.7 +1.5 | 92.5 / 93.3 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HM HeteroFL | **+4.2** [3.9, 4.4] strong<br>+4.3 +4.0 +4.0 +4.1 +4.5 | **+1.0** [0.8, 1.3] strong<br>+0.8 +1.4 +1.0 +0.9 +1.2 | **+1.1** [0.8, 1.4] strong<br>+0.9 +1.5 +1.1 +1.0 +1.3 | **+3.1** [2.7, 3.5] strong<br>+3.4 +2.6 +3.0 +3.3 +3.2 | 91.0 / 92.1 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HM FedRolex | **+8.2** [6.5, 10.0] strong<br>+10.4 +7.3 +8.9 +7.2 +7.4 | **+3.7** [3.0, 4.4] strong; 129-192: **+4.9**<br>+3.8 +4.2 +4.3 +2.9 +3.3 | **+4.6** [3.7, 5.5] strong<br>+4.8 +5.1 +5.3 +3.6 +4.1 | **+5.3** [4.6, 6.0] strong; whole rotations: **+5.6**<br>+5.8 +4.5 +5.6 +4.8 +5.8 | 82.0 / 85.7 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HM ClusterFedAvg | **+4.0** [3.9, 4.1] strong<br>+4.0 +4.1 +3.9 +4.0 +4.0 | **+0.7** [0.4, 0.9] strong<br>+0.6 +0.6 +0.4 +1.0 +0.7 | **+0.7** [0.5, 1.0] strong<br>+0.6 +0.7 +0.5 +1.1 +0.8 | **+3.3** [2.9, 3.6] strong<br>+3.2 +3.2 +3.5 +2.9 +3.5 | 91.7 / 92.4 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HM FedDF | **+3.8** [3.6, 4.0] strong<br>+3.6 +4.0 +3.8 +4.1 +3.7 | **+1.0** [0.9, 1.2] strong<br>+1.1 +1.1 +0.9 +1.1 +1.0 | **+1.1** [1.0, 1.3] strong<br>+1.2 +1.2 +1.0 +1.2 +1.1 | **+2.8** [2.5, 3.1] strong<br>+2.4 +2.9 +2.9 +3.0 +2.7 | 90.9 / 91.9 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HM DC-FL | **+2.6** [2.4, 2.8] strong<br>+2.6 +2.7 +2.9 +2.4 +2.6 | **+0.5** [0.3, 0.8] strong<br>+0.5 +0.6 +0.7 +0.2 +0.8 | **+0.6** [0.3, 0.9] strong<br>+0.5 +0.6 +0.8 +0.2 +0.8 | **+2.1** [1.8, 2.4] strong<br>+2.0 +2.3 +2.2 +2.4 +1.8 | 91.8 / 92.4 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HS FedAvg | **+70.3** [63.6, 77.1] strong<br>+78.7 +69.5 +70.4 +63.4 +69.8 | **+40.3** [5.7, 74.9] weak<br>+66.1 +15.6 +40.6 +9.4 +69.8 | **+47.0** [6.7, 87.4] weak<br>+74.6 +18.5 +47.5 +10.9 +83.7 | +27.9 [-1.0, 56.9]<br>+11.0 +49.6 +27.7 +52.2 -0.8 | 45.6 / 85.9 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HSM HeteroFL | +66.6 (n = 4)<br>- +65.7 +65.0 +72.8 +62.9 | +56.5 (n = 4)<br>- +47.6 +57.4 +61.9 +59.3 | +80.1 (n = 4)<br>- +69.9 +81.4 +84.7 +84.3 | +8.7 (n = 4)<br>- +18.9 +5.8 +9.2 +0.9 | **14.0** / 71.6 | 1 of 5 |
| Sign flip 30 % | Fashion-MNIST | HSM FedRolex | **+49.2** [42.5, 56.0] strong<br>+52.1 +51.4 +48.5 +54.0 +40.2 | **+52.6** [45.0, 60.2] strong; 129-192: **+52.4**<br>+59.2 +51.6 +46.1 +58.6 +47.5 | **+87.8** [79.4, 96.3] strong<br>+94.9 +81.4 +79.7 +92.4 +90.6 | -4.1 [-7.8, -0.5]; whole rotations: **-7.5**<br>-6.8 -3.4 +0.5 -6.3 -4.7 | **7.8** / 60.4 | 0 of 5 |
| Sign flip 30 % | Fashion-MNIST | HSM ClusterFedAvg | +65.2 (n = 4)<br>+71.2 - +57.5 +69.7 +62.3 | +66.1 (n = 4)<br>+69.1 - +61.1 +69.9 +64.4 | +94.4 (n = 4)<br>+91.2 - +96.3 +94.1 +96.0 | -2.5 (n = 4)<br>+1.4 - -5.6 -0.6 -5.1 | **4.1** / 70.2 | 1 of 5 |
| Sign flip 30 % | Fashion-MNIST | HSM FedDF | +72.9 (n = 1)<br>- - +72.9 - - | +75.5 (n = 1)<br>- - +75.5 - - | +97.0 (n = 1)<br>- - +97.0 - - | -3.0 (n = 1)<br>- - -3.0 - - | **2.3** / 79.3 | 4 of 5 |
| Sign flip 30 % | Fashion-MNIST | HSM DC-FL | +73.1 (n = 2)<br>- - +71.2 +75.1 - | +78.9 (n = 2)<br>- - +76.7 +81.1 - | +96.1 (n = 2)<br>- - +94.6 +97.6 - | -7.9 (n = 2)<br>- - -6.3 -9.5 - | **3.2** / 83.2 | 3 of 5 |
| Sign flip 20 % | CIFAR-10 | HOM FedAvg | **+5.6** [5.2, 5.9] strong<br>+5.9 +5.5 +5.2 +5.6 +5.7 | **+2.9** [2.4, 3.3] strong<br>+3.0 +2.7 +2.3 +3.1 +3.1 | **+3.5** [3.0, 4.0] strong<br>+3.7 +3.3 +2.8 +3.8 +3.8 | **+2.9** [2.5, 3.2] strong<br>+3.1 +3.0 +3.1 +2.7 +2.4 | 80.4 / 83.2 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HM HeteroFL | **+7.1** [6.1, 8.1] strong<br>+7.5 +7.0 +5.8 +7.7 +7.5 | **+3.0** [2.6, 3.4] strong<br>+2.7 +3.1 +2.7 +3.1 +3.4 | **+3.8** [3.3, 4.4] strong<br>+3.4 +3.9 +3.4 +3.9 +4.4 | **+4.1** [3.3, 4.8] strong<br>+4.9 +3.8 +3.3 +4.3 +4.0 | 76.3 / 79.3 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HM FedRolex | **+7.7** [6.8, 8.6] strong<br>+8.4 +6.7 +7.7 +7.3 +8.5 | **+4.5** [4.3, 4.7] strong; 129-192: **+5.0**<br>+4.2 +4.4 +4.8 +4.6 +4.5 | **+8.1** [7.5, 8.7] strong<br>+7.3 +8.0 +8.6 +8.2 +8.3 | **+3.4** [2.9, 4.0] strong; whole rotations: **+2.7**<br>+3.6 +3.8 +3.1 +2.8 +3.8 | 58.8 / 63.3 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HM ClusterFedAvg | **+7.2** [6.5, 7.9] strong<br>+8.0 +7.5 +6.5 +7.3 +6.8 | **+2.6** [2.3, 2.9] strong<br>+3.0 +2.5 +2.4 +2.6 +2.6 | **+3.3** [3.0, 3.6] strong<br>+3.7 +3.2 +3.0 +3.3 +3.2 | **+4.4** [4.0, 4.9] strong<br>+4.7 +4.9 +4.0 +4.4 +4.2 | 77.6 / 80.2 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HM FedDF | **+7.0** [6.5, 7.6] strong<br>+7.1 +7.6 +6.8 +6.5 +7.3 | **+3.3** [2.8, 3.8] strong<br>+3.1 +3.6 +3.4 +2.7 +3.7 | **+4.2** [3.6, 4.9] strong<br>+4.0 +4.6 +4.4 +3.5 +4.7 | **+3.7** [3.3, 4.0] strong<br>+3.9 +4.0 +3.5 +3.7 +3.3 | 75.0 / 78.3 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HM DC-FL | **+6.5** [6.1, 6.9] strong<br>+6.8 +6.7 +6.2 +6.1 +6.8 | **+2.4** [2.0, 2.7] strong<br>+2.5 +2.4 +2.3 +2.0 +2.8 | **+3.0** [2.5, 3.5] strong<br>+3.1 +3.1 +2.9 +2.5 +3.5 | **+3.9** [3.5, 4.3] strong<br>+4.4 +4.0 +3.5 +3.8 +3.9 | 77.4 / 79.8 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HS FedAvg | **+18.9** [12.8, 25.1] strong<br>+12.5 +18.7 +26.5 +18.5 +18.4 | **+2.0** [0.5, 3.6] moderate<br>+2.7 +3.7 +0.6 +1.1 +2.1 | **+3.1** [0.9, 5.2] moderate<br>+4.0 +5.4 +1.1 +1.7 +3.1 | **+16.5** [9.7, 23.4] strong<br>+9.4 +15.4 +24.5 +15.2 +18.2 | 61.9 / 63.9 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HSM HeteroFL | **+35.3** [28.1, 42.6] strong<br>+40.5 +41.2 +26.9 +33.4 +34.6 | **+30.5** [17.4, 43.6] strong<br>+41.8 +33.6 +13.2 +33.1 +30.8 | **+65.3** [38.0, 92.6] strong<br>+81.7 +69.4 +26.8 +73.2 +75.4 | +3.1 [-5.0, 11.1]<br>-4.3 +4.1 +13.3 +0.1 +2.1 | 15.7 / 46.2 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HSM FedRolex | **+23.2** [18.3, 28.1] strong<br>+27.8 +21.6 +20.5 +27.0 +19.0 | **+20.2** [9.3, 31.0] strong; 129-192: **+20.6**<br>+29.1 +15.4 +7.4 +25.5 +23.5 | **+61.7** [28.2, 95.2] strong<br>+84.0 +41.8 +24.6 +74.7 +83.4 | +1.3 [-6.9, 9.5]; whole rotations: -1.8<br>-3.3 +3.9 +11.3 -0.3 -5.2 | **13.5** / 33.7 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HSM ClusterFedAvg | **+31.3** [28.9, 33.8] strong<br>+30.9 +29.9 +30.7 +34.8 +30.5 | **+32.6** [27.9, 37.4] strong<br>+34.0 +28.2 +29.1 +36.7 +35.4 | **+72.7** [58.7, 86.8] strong<br>+67.7 +60.5 +66.7 +80.5 +88.2 | **-3.3** [-6.2, -0.4] moderate<br>-3.6 -1.2 -1.2 -3.4 -7.0 | **13.8** / 46.4 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HSM FedDF | **+38.8** [35.2, 42.4] strong<br>+41.9 +35.4 +38.6 +36.5 +41.5 | **+34.6** [28.2, 41.1] strong<br>+40.4 +29.4 +29.1 +35.6 +38.7 | **+79.2** [69.8, 88.7] strong<br>+82.6 +70.8 +72.1 +81.8 +88.7 | +2.0 [-2.1, 6.0]<br>+0.1 +3.9 +6.8 -0.9 -0.1 | **9.1** / 43.7 | 0 of 5 |
| Sign flip 20 % | CIFAR-10 | HSM DC-FL | **+36.6** [27.2, 46.0] strong<br>+42.7 +24.7 +34.6 +43.1 +37.8 | **+28.4** [15.2, 41.6] strong<br>+29.5 +14.6 +21.0 +37.3 +39.6 | **+61.9** [35.7, 88.1] strong<br>+68.5 +32.2 +48.9 +75.5 +84.3 | +3.6 [-5.9, 13.0]<br>+6.5 +8.8 +10.5 +0.2 -8.2 | 18.5 / 46.9 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HOM FedAvg | **+1.2** [1.0, 1.4] strong<br>+1.0 +1.4 +1.2 +1.1 +1.2 | **+0.4** [0.2, 0.5] strong<br>+0.6 +0.3 +0.3 +0.3 +0.4 | **+0.4** [0.2, 0.6] strong<br>+0.6 +0.3 +0.3 +0.3 +0.5 | **+0.8** [0.5, 1.1] strong<br>+0.5 +1.2 +0.9 +0.8 +0.8 | 92.9 / 93.3 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HM HeteroFL | **+2.0** [1.7, 2.3] strong<br>+2.0 +2.0 +2.0 +1.6 +2.2 | **+0.5** [0.3, 0.8] strong<br>+0.4 +0.8 +0.3 +0.5 +0.5 | **+0.6** [0.3, 0.8] strong<br>+0.5 +0.9 +0.4 +0.6 +0.6 | **+1.5** [1.1, 1.8] strong<br>+1.7 +1.1 +1.7 +1.2 +1.7 | 91.5 / 92.1 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HM FedRolex | **+3.8** [2.2, 5.5] strong<br>+3.9 +4.9 +5.0 +1.7 +3.8 | **+2.1** [1.6, 2.6] strong; 129-192: **+2.8**<br>+2.1 +2.5 +2.2 +1.5 +2.2 | **+2.6** [2.0, 3.2] strong<br>+2.6 +3.1 +2.8 +1.8 +2.8 | **+2.4** [1.4, 3.4] strong; whole rotations: **+2.3**<br>+1.2 +2.1 +3.0 +2.2 +3.3 | 83.6 / 85.7 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HM ClusterFedAvg | **+1.8** [1.6, 2.0] strong<br>+2.0 +1.7 +1.9 +1.6 +1.7 | **+0.4** [0.3, 0.5] strong<br>+0.5 +0.4 +0.3 +0.3 +0.5 | **+0.4** [0.3, 0.6] strong<br>+0.6 +0.5 +0.3 +0.4 +0.5 | **+1.3** [1.1, 1.5] strong<br>+1.3 +1.2 +1.6 +1.2 +1.2 | 92.0 / 92.4 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HM FedDF | **+1.7** [1.3, 2.0] strong<br>+1.7 +1.5 +1.9 +1.3 +1.9 | **+0.5** [0.3, 0.7] strong<br>+0.6 +0.5 +0.3 +0.5 +0.6 | **+0.6** [0.4, 0.7] strong<br>+0.7 +0.5 +0.3 +0.5 +0.7 | **+1.2** [0.9, 1.5] strong<br>+1.1 +1.1 +1.7 +1.0 +1.2 | 91.4 / 91.9 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HM DC-FL | **+1.3** [1.0, 1.5] strong<br>+1.6 +1.1 +1.2 +1.2 +1.3 | +0.2 [-0.1, 0.5]<br>+0.2 +0.2 -0.0 +0.1 +0.5 | +0.2 [-0.1, 0.5]<br>+0.2 +0.2 -0.0 +0.1 +0.6 | **+1.2** [0.8, 1.6] strong<br>+1.4 +1.0 +1.4 +1.3 +0.8 | 92.2 / 92.4 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HS FedAvg | **+29.7** [11.9, 47.4] strong<br>+7.2 +33.2 +36.0 +26.5 +45.4 | **+2.7** [1.7, 3.6] strong<br>+2.1 +3.0 +1.7 +3.0 +3.6 | **+3.1** [1.9, 4.3] strong<br>+2.4 +3.5 +1.9 +3.5 +4.3 | **+22.7** [8.8, 36.6] strong<br>+4.0 +23.4 +29.7 +23.9 +32.8 | 83.2 / 85.9 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HSM HeteroFL | **+66.5** [61.0, 72.0] strong<br>+69.6 +67.5 +62.6 +71.4 +61.3 | **+48.3** [37.8, 58.8] strong<br>+49.6 +48.5 +36.6 +60.3 +46.5 | **+67.5** [53.0, 82.1] strong<br>+65.5 +71.0 +50.0 +82.5 +68.5 | **+16.2** [9.4, 23.1] strong<br>+20.1 +17.4 +22.3 +8.8 +12.4 | 23.3 / 71.6 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HSM FedRolex | **+48.6** [41.9, 55.3] strong<br>+51.0 +51.1 +46.9 +53.9 +40.1 | **+44.1** [31.3, 57.0] strong; 129-192: **+44.5**<br>+57.6 +49.9 +31.1 +37.4 +44.6 | **+75.6** [57.2, 93.9] strong<br>+92.3 +80.1 +58.3 +61.9 +85.2 | +2.8 [-9.0, 14.5]; whole rotations: -2.6<br>-5.8 -4.1 +12.7 +13.4 -2.4 | 16.2 / 60.4 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HSM ClusterFedAvg | **+59.6** [54.4, 64.9] strong<br>+66.5 +57.8 +55.2 +60.1 +58.6 | **+45.1** [38.8, 51.3] strong<br>+53.2 +44.4 +39.4 +43.7 +44.8 | **+64.6** [58.6, 70.5] strong<br>+69.7 +62.3 +62.4 +58.9 +69.6 | **+13.3** [10.9, 15.7] strong<br>+11.9 +14.1 +14.6 +15.2 +10.6 | 25.1 / 70.2 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HSM FedDF | **+71.5** [68.4, 74.7] strong<br>+74.9 +71.5 +71.1 +72.3 +67.8 | **+61.6** [48.5, 74.6] strong<br>+61.9 +64.8 +43.5 +69.9 +67.7 | **+77.6** [61.0, 94.2] strong<br>+73.8 +85.4 +55.8 +85.4 +87.7 | +9.5 [-3.9, 22.8]<br>+11.6 +6.8 +27.0 +1.5 +0.5 | 17.8 / 79.3 | 0 of 5 |
| Sign flip 20 % | Fashion-MNIST | HSM DC-FL | **+65.5** [58.0, 72.9] strong<br>+72.3 +58.5 +70.5 +60.6 +65.3 | **+52.8** [40.0, 65.6] strong<br>+60.4 +36.8 +62.1 +56.0 +48.6 | **+63.7** [48.2, 79.2] strong<br>+71.3 +44.6 +76.3 +67.5 +58.7 | **+9.1** [2.0, 16.2] weak<br>+5.4 +15.2 +6.9 +2.9 +15.2 | 30.4 / 83.2 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HOM FedAvg | **+2.2** [1.9, 2.6] strong<br>+2.4 +1.9 +2.1 +2.2 +2.5 | **+1.4** [1.0, 1.7] strong<br>+1.5 +1.1 +1.1 +1.4 +1.8 | **+1.7** [1.2, 2.1] strong<br>+1.9 +1.3 +1.4 +1.7 +2.2 | **+0.9** [0.7, 1.1] strong<br>+1.0 +0.8 +1.0 +0.8 +0.6 | 81.9 / 83.2 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HM HeteroFL | **+3.0** [2.1, 3.8] strong<br>+2.8 +2.9 +2.0 +3.8 +3.4 | **+1.4** [1.0, 1.9] strong<br>+1.2 +1.8 +0.9 +1.7 +1.5 | **+1.9** [1.3, 2.4] strong<br>+1.6 +2.3 +1.2 +2.2 +1.9 | **+1.5** [1.0, 2.1] strong<br>+1.6 +1.1 +1.1 +1.7 +2.1 | 77.8 / 79.3 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HM FedRolex | **+3.4** [1.8, 5.1] strong<br>+5.0 +1.5 +3.2 +3.1 +4.4 | **+1.9** [1.6, 2.2] strong; 129-192: **+2.1**<br>+2.2 +1.5 +2.1 +1.9 +1.8 | **+3.4** [2.8, 4.0] strong<br>+3.6 +2.6 +3.8 +3.5 +3.5 | **+1.2** [0.7, 1.6] strong; whole rotations: **+1.1**<br>+1.5 +0.7 +1.3 +0.9 +1.5 | 61.4 / 63.3 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HM ClusterFedAvg | **+2.8** [2.3, 3.4] strong<br>+2.7 +3.5 +3.0 +2.3 +2.6 | **+0.9** [0.4, 1.3] strong<br>+0.6 +1.1 +0.8 +0.5 +1.4 | **+1.1** [0.5, 1.7] strong<br>+0.7 +1.4 +1.0 +0.7 +1.8 | **+1.9** [1.2, 2.5] strong<br>+2.1 +2.4 +2.2 +1.7 +1.1 | 79.3 / 80.2 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HM FedDF | **+2.8** [2.3, 3.2] strong<br>+2.5 +2.8 +2.6 +2.6 +3.3 | **+1.2** [0.7, 1.7] strong<br>+0.8 +1.4 +0.9 +1.1 +1.7 | **+1.5** [0.8, 2.1] strong<br>+1.0 +1.8 +1.1 +1.4 +2.2 | **+1.6** [1.4, 1.8] strong<br>+1.7 +1.6 +1.8 +1.4 +1.4 | 77.1 / 78.3 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HM DC-FL | **+2.5** [2.0, 3.1] strong<br>+2.4 +2.6 +2.9 +1.8 +3.0 | **+0.8** [0.2, 1.5] moderate<br>+0.3 +1.1 +0.8 +0.4 +1.6 | **+1.0** [0.2, 1.9] moderate<br>+0.3 +1.4 +0.9 +0.5 +2.0 | **+1.6** [1.3, 2.0] strong<br>+2.0 +1.6 +1.8 +1.4 +1.4 | 79.0 / 79.8 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HS FedAvg | +6.5 [-2.4, 15.3]<br>+8.1 +2.2 +17.9 +4.4 -0.4 | +0.3 [-1.4, 2.1]<br>+2.0 -0.2 +1.5 -0.1 -1.5 | +0.5 [-2.1, 3.2]<br>+2.9 -0.4 +2.4 -0.0 -2.3 | +5.8 [-0.7, 12.4]<br>+5.1 +2.0 +15.1 +3.7 +3.3 | 63.6 / 63.9 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HSM HeteroFL | **+26.6** [16.7, 36.6] strong<br>+30.8 +16.1 +20.0 +32.0 +34.2 | **+16.9** [2.1, 31.7] weak<br>+17.1 +4.1 +5.9 +29.7 +27.8 | **+37.7** [2.9, 72.5] weak<br>+32.9 +8.5 +13.6 +65.6 +68.0 | **+7.0** [1.1, 12.8] weak<br>+8.2 +10.2 +12.2 +1.4 +2.8 | 29.3 / 46.2 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HSM FedRolex | **+16.2** [8.6, 23.7] strong<br>+15.5 +8.3 +14.1 +24.9 +18.2 | +8.4 [-0.7, 17.5]; 129-192: **+9.0**<br>+2.1 +3.0 +4.3 +15.1 +17.5 | +28.1 [-3.8, 60.0]<br>+7.9 +9.1 +12.7 +46.9 +63.9 | +5.3 [0.7, 9.8]; whole rotations: +1.6<br>+8.1 +4.1 +8.3 +6.4 -0.6 | 25.2 / 33.7 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HSM ClusterFedAvg | **+21.6** [12.8, 30.4] strong<br>+15.0 +20.2 +23.1 +33.0 +16.8 | **+17.9** [4.3, 31.5] moderate<br>+9.0 +10.5 +16.9 +36.4 +16.7 | **+40.8** [10.2, 71.3] moderate<br>+18.9 +22.5 +33.9 +79.4 +49.0 | +1.2 [-5.1, 7.6]<br>+6.1 +5.4 +2.9 -5.5 -2.7 | 28.5 / 46.4 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HSM FedDF | **+29.8** [24.0, 35.7] strong<br>+32.8 +21.8 +29.5 +32.4 +32.7 | **+23.1** [11.5, 34.7] strong<br>+20.4 +10.0 +22.2 +35.3 +27.4 | **+52.9** [26.0, 79.7] strong<br>+41.3 +24.2 +55.1 +81.5 +62.3 | +4.4 [-2.7, 11.6]<br>+10.2 +9.0 +4.9 -4.0 +2.1 | 20.7 / 43.7 | 0 of 5 |
| Sign flip 10 % | CIFAR-10 | HSM DC-FL | **+24.7** [8.7, 40.6] strong<br>+24.7 +6.3 +24.5 +42.7 +25.1 | +15.0 [-4.0, 34.0]<br>-1.1 +4.4 +11.7 +37.3 +22.8 | +32.2 [-6.8, 71.2]<br>-2.5 +9.3 +28.5 +75.5 +50.2 | +5.8 [-5.6, 17.2]<br>+19.3 +4.1 +10.0 -0.1 -4.2 | 31.8 / 46.9 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HOM FedAvg | **+0.3** [0.2, 0.4] strong<br>+0.2 +0.3 +0.4 +0.3 +0.4 | **+0.2** [0.0, 0.3] weak<br>+0.3 +0.1 +0.1 +0.2 +0.3 | **+0.2** [0.0, 0.4] moderate<br>+0.3 +0.1 +0.1 +0.2 +0.4 | **+0.2** [0.0, 0.3] weak<br>+0.1 +0.4 +0.3 +0.2 +0.1 | 93.1 / 93.3 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HM HeteroFL | **+0.8** [0.6, 1.0] strong<br>+0.9 +0.8 +0.9 +0.5 +0.9 | **+0.3** [0.1, 0.5] weak<br>+0.2 +0.5 +0.2 +0.0 +0.4 | **+0.3** [0.1, 0.5] weak<br>+0.2 +0.5 +0.2 +0.0 +0.4 | **+0.5** [0.3, 0.8] strong<br>+0.7 +0.2 +0.7 +0.6 +0.5 | 91.8 / 92.1 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HM FedRolex | **+1.2** [0.5, 2.0] strong<br>+0.4 +1.4 +2.0 +1.5 +0.9 | **+0.9** [0.5, 1.2] strong; 129-192: **+1.1**<br>+0.5 +1.3 +0.7 +0.9 +1.0 | **+1.1** [0.6, 1.6] strong<br>+0.6 +1.6 +0.9 +1.1 +1.2 | **+0.8** [0.3, 1.3] strong; whole rotations: **+0.9**<br>+0.4 +0.8 +1.0 +0.4 +1.3 | 84.8 / 85.7 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HM ClusterFedAvg | **+0.6** [0.6, 0.7] strong<br>+0.6 +0.6 +0.7 +0.6 +0.7 | **+0.3** [0.1, 0.5] moderate<br>+0.5 +0.1 +0.2 +0.2 +0.4 | **+0.3** [0.1, 0.5] moderate<br>+0.6 +0.1 +0.2 +0.3 +0.4 | **+0.4** [0.2, 0.6] strong<br>+0.1 +0.5 +0.5 +0.4 +0.3 | 92.1 / 92.4 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HM FedDF | **+0.7** [0.6, 0.7] strong<br>+0.7 +0.6 +0.7 +0.7 +0.6 | **+0.3** [0.1, 0.4] moderate<br>+0.3 +0.4 +0.1 +0.1 +0.4 | **+0.3** [0.1, 0.5] moderate<br>+0.3 +0.4 +0.1 +0.1 +0.5 | **+0.4** [0.2, 0.7] strong<br>+0.5 +0.3 +0.6 +0.6 +0.2 | 91.7 / 91.9 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HM DC-FL | **+0.5** [0.4, 0.6] strong<br>+0.6 +0.5 +0.4 +0.4 +0.6 | -0.0 [-0.1, 0.1]<br>-0.0 +0.1 +0.0 -0.2 -0.0 | -0.0 [-0.2, 0.1]<br>-0.0 +0.1 +0.0 -0.2 -0.0 | **+0.5** [0.4, 0.6] strong<br>+0.6 +0.5 +0.4 +0.6 +0.6 | 92.4 / 92.4 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HS FedAvg | +9.0 [-1.9, 20.0]<br>+1.0 +11.4 +20.4 -0.7 +13.1 | +1.0 [-0.3, 2.3]<br>+1.5 +1.6 +0.9 +1.8 -0.8 | +1.1 [-0.4, 2.7]<br>+1.6 +1.9 +1.0 +2.1 -1.0 | +6.9 [-3.1, 17.0]<br>-0.9 +6.2 +18.6 -0.1 +11.0 | 84.9 / 85.9 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HSM HeteroFL | **+60.9** [50.3, 71.4] strong<br>+67.7 +49.1 +58.2 +70.5 +58.9 | **+31.4** [21.7, 41.1] strong<br>+37.2 +21.8 +24.3 +34.6 +39.1 | **+43.3** [29.2, 57.4] strong<br>+49.1 +30.5 +32.3 +48.0 +56.6 | **+25.3** [16.7, 33.9] strong<br>+27.1 +17.6 +30.1 +33.1 +18.7 | 40.2 / 71.6 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HSM FedRolex | **+43.4** [37.4, 49.5] strong<br>+47.3 +43.6 +39.2 +49.1 +37.9 | **+33.8** [22.3, 45.3] strong; 129-192: **+34.6**<br>+32.1 +44.2 +21.7 +29.2 +41.8 | **+59.4** [39.7, 79.1] strong<br>+55.7 +70.4 +41.1 +49.6 +80.4 | +7.8 [-4.5, 20.2]; whole rotations: +0.1<br>+16.5 -4.8 +14.8 +13.5 -1.0 | 26.5 / 60.4 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HSM ClusterFedAvg | **+48.8** [45.0, 52.6] strong<br>+52.5 +49.4 +49.1 +49.2 +43.9 | **+32.9** [22.0, 43.9] strong<br>+43.7 +23.3 +25.3 +39.5 +32.8 | **+47.0** [32.8, 61.1] strong<br>+58.5 +30.8 +39.8 +53.4 +52.4 | **+12.1** [1.7, 22.5] weak<br>+3.2 +20.5 +21.6 +8.8 +6.5 | 37.2 / 70.2 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HSM FedDF | **+66.7** [65.0, 68.4] strong<br>+66.1 +68.3 +67.3 +67.0 +64.7 | **+53.6** [42.5, 64.7] strong<br>+40.1 +49.5 +56.4 +61.6 +60.5 | **+67.7** [52.5, 82.9] strong<br>+47.7 +65.1 +72.4 +75.2 +78.4 | **+11.0** [0.7, 21.3] weak<br>+21.8 +16.8 +10.1 +4.0 +2.4 | 25.7 / 79.3 | 0 of 5 |
| Sign flip 10 % | Fashion-MNIST | HSM DC-FL | **+42.9** [21.6, 64.2] strong<br>+42.6 +14.9 +60.1 +52.6 +44.4 | **+29.4** [7.4, 51.3] weak<br>+19.3 +4.2 +40.3 +48.9 +34.1 | **+35.4** [8.6, 62.1] weak<br>+22.6 +5.0 +49.2 +58.9 +41.0 | +10.2 [-0.7, 21.1]<br>+21.8 +5.4 +17.0 +1.0 +5.7 | 53.8 / 83.2 | 0 of 5 |

What is left for every attack, points and percent of the clean score (bold: clear):

| Attack | Dataset | HOM FedAvg | HM HeteroFL | HM FedRolex | HM ClusterFedAvg | HM FedDF | HM DC-FL | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | **+4.9**<br>**+6.0** % | **+5.5**<br>**+7.0** % | **+7.8**<br>**+14.0** % | **+5.1**<br>**+6.4** % | **+5.6**<br>**+7.2** % | **+4.6**<br>**+5.8** % | +28.8<br>+45.2 % | **+37.3**<br>**+80.3** % | **+29.2**<br>**+84.4** % | **+43.9**<br>**+94.2** % | +38.1 (n = 1)<br>+94.0 (n = 1) % | +45.1 (n = 3)<br>+95.3 (n = 3) % |
| Sign flip 30 % | Fashion-MNIST | **+0.7**<br>**+0.8** % | **+1.0**<br>**+1.1** % | **+3.7**<br>**+4.6** % | **+0.7**<br>**+0.7** % | **+1.0**<br>**+1.1** % | **+0.5**<br>**+0.6** % | **+40.3**<br>**+47.0** % | +56.5 (n = 4)<br>+80.1 (n = 4) % | **+52.6**<br>**+87.8** % | +66.1 (n = 4)<br>+94.4 (n = 4) % | +75.5 (n = 1)<br>+97.0 (n = 1) % | +78.9 (n = 2)<br>+96.1 (n = 2) % |
| Sign flip 20 % | CIFAR-10 | **+2.9**<br>**+3.5** % | **+3.0**<br>**+3.8** % | **+4.5**<br>**+8.1** % | **+2.6**<br>**+3.3** % | **+3.3**<br>**+4.2** % | **+2.4**<br>**+3.0** % | **+2.0**<br>**+3.1** % | **+30.5**<br>**+65.3** % | **+20.2**<br>**+61.7** % | **+32.6**<br>**+72.7** % | **+34.6**<br>**+79.2** % | **+28.4**<br>**+61.9** % |
| Sign flip 20 % | Fashion-MNIST | **+0.4**<br>**+0.4** % | **+0.5**<br>**+0.6** % | **+2.1**<br>**+2.6** % | **+0.4**<br>**+0.4** % | **+0.5**<br>**+0.6** % | +0.2<br>+0.2 % | **+2.7**<br>**+3.1** % | **+48.3**<br>**+67.5** % | **+44.1**<br>**+75.6** % | **+45.1**<br>**+64.6** % | **+61.6**<br>**+77.6** % | **+52.8**<br>**+63.7** % |
| Sign flip 10 % | CIFAR-10 | **+1.4**<br>**+1.7** % | **+1.4**<br>**+1.9** % | **+1.9**<br>**+3.4** % | **+0.9**<br>**+1.1** % | **+1.2**<br>**+1.5** % | **+0.8**<br>**+1.0** % | +0.3<br>+0.5 % | **+16.9**<br>**+37.7** % | +8.4<br>+28.1 % | **+17.9**<br>**+40.8** % | **+23.1**<br>**+52.9** % | +15.0<br>+32.2 % |
| Sign flip 10 % | Fashion-MNIST | **+0.2**<br>**+0.2** % | **+0.3**<br>**+0.3** % | **+0.9**<br>**+1.1** % | **+0.3**<br>**+0.3** % | **+0.3**<br>**+0.3** % | -0.0<br>-0.0 % | +1.0<br>+1.1 % | **+31.4**<br>**+43.3** % | **+33.8**<br>**+59.4** % | **+32.9**<br>**+47.0** % | **+53.6**<br>**+67.7** % | **+29.4**<br>**+35.4** % |
| Random flip 30 % | CIFAR-10 | **+2.0**<br>**+2.5** % | **+1.7**<br>**+2.2** % | **+2.7**<br>**+4.9** % | **+1.4**<br>**+1.8** % | **+3.5**<br>**+4.5** % | **+1.5**<br>**+1.9** % | **+2.7**<br>**+4.1** % | **+3.2**<br>**+7.5** % | **+4.0**<br>**+12.0** % | **+2.5**<br>**+6.2** % | +3.0<br>+7.0 % | **+2.8**<br>**+5.9** % |
| Random flip 30 % | Fashion-MNIST | **+0.4**<br>**+0.4** % | **+0.4**<br>**+0.5** % | **+1.5**<br>**+1.9** % | **+0.3**<br>**+0.3** % | **+0.6**<br>**+0.7** % | +0.3<br>+0.3 % | **+2.2**<br>**+2.5** % | **+4.7**<br>**+6.6** % | **+4.9**<br>**+8.5** % | +1.3<br>+1.8 % | +1.2<br>+1.5 % | **+4.3**<br>**+5.2** % |
| Random flip 20 % | CIFAR-10 | **+1.3**<br>**+1.6** % | **+1.2**<br>**+1.6** % | **+2.0**<br>**+3.7** % | **+1.0**<br>**+1.3** % | **+2.3**<br>**+3.0** % | **+1.0**<br>**+1.2** % | **+2.7**<br>**+4.2** % | +1.0<br>+2.1 % | **+2.3**<br>**+6.8** % | +1.3<br>+2.6 % | +1.7<br>+3.9 % | +1.8<br>+3.4 % |
| Random flip 20 % | Fashion-MNIST | +0.2<br>+0.2 % | **+0.3**<br>**+0.3** % | **+1.1**<br>**+1.3** % | **+0.2**<br>**+0.2** % | **+0.5**<br>**+0.5** % | -0.0<br>-0.0 % | +0.6<br>+0.6 % | +2.6<br>+3.6 % | +2.3<br>+4.5 % | +0.0<br>+0.0 % | **+1.5**<br>**+1.9** % | **+3.9**<br>**+4.7** % |
| Random flip 10 % | CIFAR-10 | **+0.7**<br>**+0.8** % | **+0.7**<br>**+1.0** % | **+1.0**<br>**+1.9** % | +0.3<br>+0.3 % | **+0.9**<br>**+1.1** % | +0.3<br>+0.4 % | **+0.7**<br>**+1.0** % | -0.2<br>-0.8 % | **+1.7**<br>**+5.6** % | +0.4<br>+1.0 % | -0.4<br>-0.8 % | -1.0<br>-2.4 % |
| Random flip 10 % | Fashion-MNIST | +0.0<br>+0.0 % | +0.2<br>+0.2 % | **+0.5**<br>**+0.7** % | +0.1<br>+0.1 % | **+0.3**<br>**+0.3** % | -0.1<br>-0.2 % | -0.1<br>-0.1 % | +2.1<br>+3.0 % | +1.1<br>+2.1 % | +0.4<br>+0.6 % | -0.9<br>-1.2 % | +1.1<br>+1.3 % |
| Targeted flip 30 %, rate | CIFAR-10 | -0.0 | -0.0 | +1.6 | +0.4 | +0.2 | -0.2 | -0.7 | -0.5 | +3.1 | -0.5 | +2.0 | -2.2 |
| Targeted flip 30 %, rate | Fashion-MNIST | -0.0 | -0.2 | **+1.5** | +0.2 | -0.1 | +0.1 | -1.1 | -2.3 | +0.7 | -2.9 | +3.1 | +2.5 |
| Gaussian 30 % | CIFAR-10 | **+20.6**<br>**+25.1** % | **+23.3**<br>**+29.6** % | **+30.5**<br>**+51.7** % | **+28.3**<br>**+35.8** % | **+31.9**<br>**+40.8** % | **+24.8**<br>**+31.5** % | **+21.3**<br>**+33.7** % | **+21.2**<br>**+45.4** % | **+16.7**<br>**+50.4** % | **+22.3**<br>**+47.6** % | **+20.5**<br>**+46.7** % | **+23.7**<br>**+50.8** % |
| Gaussian 30 % | Fashion-MNIST | **+3.5**<br>**+3.7** % | **+4.5**<br>**+4.9** % | **+21.6**<br>**+26.6** % | **+6.1**<br>**+6.6** % | **+7.6**<br>**+8.3** % | **+4.3**<br>**+4.7** % | **+6.2**<br>**+7.2** % | **+8.7**<br>**+12.1** % | **+20.9**<br>**+38.3** % | **+8.6**<br>**+11.8** % | **+14.5**<br>**+18.4** % | **+17.4**<br>**+20.9** % |

**Every size, sign flip** (points, percent, macro-F1 at the end; seeds; recovered / partly / not):

| Attack | Dataset | Condition, method | Small | Medium | Large |
|---|---|---|---|---|---|
| Sign flip 30 % | CIFAR-10 | HS FedAvg | +26.5, +46.7 %, left with 30.7<br>+55.4 +6.0 +14.7 +5.6 +51.0<br>0 / 2 / 3 | +30.7, +46.9 %, left with 35.3<br>+64.9 +7.9 +11.5 +7.8 +61.6<br>0 / 2 / 3 | +29.1, +42.1 %, left with 39.6<br>+67.3 +4.8 +7.5 +3.7 +62.1<br>2 / 1 / 2 |
| Sign flip 30 % | CIFAR-10 | HSM HeteroFL | **+31.8**, **+80.8** %, left with **6.9**<br>+45.8 +30.1 +19.3 +30.9 +33.1<br>0 / 0 / 5 | **+42.4**, **+83.5** %, left with **8.4**<br>+51.9 +39.5 +42.1 +35.6 +42.9<br>0 / 0 / 5 | **+37.8**, **+76.6** %, left with **11.3**<br>+43.4 +44.4 +39.9 +37.5 +23.9<br>0 / 0 / 5 |
| Sign flip 30 % | CIFAR-10 | HSM FedRolex | **+13.2**, **+77.2** %, left with **3.9**<br>+14.7 +11.3 +12.0 +12.9 +15.0<br>0 / 0 / 5 | **+27.8**, **+84.9** %, left with **5.0**<br>+28.4 +29.2 +26.7 +27.5 +26.9<br>0 / 0 / 5 | **+46.6**, **+91.2** %, left with **4.7**<br>+47.6 +52.2 +53.2 +47.7 +32.2<br>0 / 0 / 5 |
| Sign flip 30 % | CIFAR-10 | HSM ClusterFedAvg | **+37.8**, **+91.8** %, left with **3.2**<br>+45.8 +38.7 +27.8 +39.2 +37.6<br>0 / 0 / 5 | **+49.8**, **+95.9** %, left with **2.1**<br>+50.6 +54.8 +46.7 +48.4 +48.3<br>0 / 0 / 5 | **+44.1**, **+94.9** %, left with **2.3**<br>+45.4 +50.3 +52.5 +44.4 +27.8<br>0 / 0 / 5 |
| Sign flip 30 % | CIFAR-10 | HSM FedDF | +38.2 (n = 1), +95.5 (n = 1) %, left with **1.8**<br>- - +38.2 - -<br>0 / 0 / 1; collapsed 4 | +37.5 (n = 1), +95.1 (n = 1) %, left with **1.9**<br>- - +37.5 - -<br>0 / 0 / 1; collapsed 4 | +38.6 (n = 1), +91.5 (n = 1) %, left with **3.6**<br>- - +38.6 - -<br>0 / 0 / 1; collapsed 4 |
| Sign flip 30 % | CIFAR-10 | HSM DC-FL | +42.7 (n = 3), +94.9 (n = 3) %, left with **2.3**<br>- - +41.3 +44.5 +42.3<br>0 / 0 / 3; collapsed 2 | +44.5 (n = 3), +95.8 (n = 3) %, left with **1.9**<br>- - +37.0 +47.5 +49.0<br>0 / 0 / 3; collapsed 2 | +48.0 (n = 3), +95.3 (n = 3) %, left with **2.4**<br>- - +51.9 +49.1 +43.0<br>0 / 0 / 3; collapsed 2 |
| Sign flip 30 % | Fashion-MNIST | HS FedAvg | **+50.2**, **+59.7** %, left with 34.0<br>+85.4 +25.6 +50.3 +10.9 +79.0<br>0 / 0 / 5 | **+35.1**, **+41.2** %, left with 50.6<br>+53.5 +9.6 +38.1 +9.3 +65.1<br>0 / 2 / 3 | **+35.5**, **+40.3** %, left with 52.2<br>+59.6 +11.5 +33.4 +8.0 +65.2<br>0 / 1 / 4 |
| Sign flip 30 % | Fashion-MNIST | HSM HeteroFL | +62.7 (n = 4), +97.1 (n = 4) %, left with **1.9**<br>- +60.0 +58.0 +65.9 +66.8<br>0 / 0 / 4; collapsed 1 | +61.1 (n = 4), +80.0 (n = 4) %, left with **14.3**<br>- +37.4 +51.5 +78.7 +76.7<br>0 / 0 / 4; collapsed 1 | +45.9 (n = 4), +63.2 (n = 4) %, left with 25.9<br>- +45.5 +62.7 +41.0 +34.3<br>0 / 0 / 4; collapsed 1 |
| Sign flip 30 % | Fashion-MNIST | HSM FedRolex | **+36.4**, **+88.8** %, left with **4.6**<br>+37.8 +34.0 +32.8 +42.3 +34.9<br>0 / 0 / 5 | **+59.0**, **+89.5** %, left with **6.9**<br>+63.2 +58.3 +54.5 +64.8 +54.0<br>0 / 0 / 5 | **+62.5**, **+85.1** %, left with **11.9**<br>+76.6 +62.5 +50.9 +68.7 +53.6<br>0 / 0 / 5 |
| Sign flip 30 % | Fashion-MNIST | HSM ClusterFedAvg | +68.0 (n = 4), +95.6 (n = 4) %, left with **3.2**<br>+72.6 - +60.0 +70.4 +69.0<br>0 / 0 / 4; collapsed 1 | +64.0 (n = 4), +91.5 (n = 4) %, left with **6.3**<br>+62.9 - +52.7 +68.8 +71.5<br>0 / 0 / 4; collapsed 1 | +66.4 (n = 4), +96.1 (n = 4) %, left with **2.7**<br>+71.6 - +70.7 +70.6 +52.8<br>0 / 0 / 4; collapsed 1 |
| Sign flip 30 % | Fashion-MNIST | HSM FedDF | +75.6 (n = 1), +97.6 (n = 1) %, left with **1.8**<br>- - +75.6 - -<br>0 / 0 / 1; collapsed 4 | +75.4 (n = 1), +96.4 (n = 1) %, left with **2.8**<br>- - +75.4 - -<br>0 / 0 / 1; collapsed 4 | +75.6 (n = 1), +97.0 (n = 1) %, left with **2.3**<br>- - +75.6 - -<br>0 / 0 / 1; collapsed 4 |
| Sign flip 30 % | Fashion-MNIST | HSM DC-FL | +78.1 (n = 2), +97.5 (n = 2) %, left with **2.0**<br>- - +76.2 +80.0 -<br>0 / 0 / 2; collapsed 3 | +79.9 (n = 2), +96.4 (n = 2) %, left with **3.0**<br>- - +78.3 +81.5 -<br>0 / 0 / 2; collapsed 3 | +78.6 (n = 2), +94.3 (n = 2) %, left with **4.7**<br>- - +75.4 +81.8 -<br>0 / 0 / 2; collapsed 3 |
| Sign flip 20 % | CIFAR-10 | HS FedAvg | +1.4, +2.3 %, left with 55.8<br>+1.3 +2.7 +3.3 +0.7 -1.0<br>5 / 0 / 0 | **+2.7**, **+4.1** %, left with 63.3<br>+3.1 +5.2 +1.1 +0.7 +3.6<br>4 / 1 / 0 | +2.0, +2.8 %, left with 66.7<br>+3.8 +3.1 -2.4 +1.8 +3.7<br>5 / 0 / 0 |
| Sign flip 20 % | CIFAR-10 | HSM HeteroFL | **+26.7**, **+64.8** %, left with **12.0**<br>+45.8 +30.9 +3.0 +26.0 +28.0<br>1 / 0 / 4 | **+31.3**, **+61.7** %, left with 19.5<br>+37.2 +30.8 +17.5 +32.2 +38.7<br>0 / 0 / 5 | **+33.5**, **+69.4** %, left with 15.6<br>+42.4 +39.3 +19.0 +41.2 +25.6<br>0 / 0 / 5 |
| Sign flip 20 % | CIFAR-10 | HSM FedRolex | **+10.6**, **+61.0** %, left with **6.4**<br>+13.5 +6.4 +5.2 +12.6 +15.5<br>0 / 2 / 3 | **+20.5**, **+63.4** %, left with **12.2**<br>+27.0 +13.7 +9.4 +25.2 +27.3<br>0 / 1 / 4 | **+29.4**, **+60.7** %, left with 21.8<br>+46.9 +26.1 +7.7 +38.6 +27.8<br>0 / 1 / 4 |
| Sign flip 20 % | CIFAR-10 | HSM ClusterFedAvg | **+30.1**, **+75.3** %, left with **10.9**<br>+6.6 +38.7 +25.0 +40.0 +40.2<br>0 / 1 / 4 | **+33.3**, **+65.6** %, left with 18.5<br>+51.0 +5.4 +46.2 +25.9 +38.1<br>0 / 1 / 4 | **+34.5**, **+77.3** %, left with **11.9**<br>+44.3 +40.5 +15.9 +44.0 +27.7<br>0 / 0 / 5 |
| Sign flip 20 % | CIFAR-10 | HSM FedDF | **+33.4**, **+80.6** %, left with **8.4**<br>+29.6 +36.1 +27.7 +35.7 +37.9<br>0 / 0 / 5 | **+33.3**, **+76.1** %, left with **10.6**<br>+41.7 +25.7 +35.8 +28.2 +35.0<br>0 / 0 / 5 | **+37.2**, **+80.8** %, left with **8.3**<br>+49.8 +26.4 +23.6 +42.9 +43.3<br>0 / 0 / 5 |
| Sign flip 20 % | CIFAR-10 | HSM DC-FL | **+30.8**, **+68.8** %, left with **14.0**<br>+9.0 +41.6 +25.1 +44.7 +33.8<br>0 / 1 / 4 | **+26.2**, **+57.6** %, left with 21.7<br>+37.9 +7.9 +26.2 +16.9 +42.2<br>0 / 1 / 4 | +28.1, +59.1 %, left with 19.6<br>+41.6 -5.6 +11.6 +50.3 +42.8<br>1 / 0 / 4 |
| Sign flip 20 % | Fashion-MNIST | HS FedAvg | **+3.9**, **+4.7** %, left with 80.3<br>+1.1 +2.7 +5.5 +5.9 +4.5<br>3 / 2 / 0 | +2.1, +2.5 %, left with 83.5<br>+2.8 +4.7 -0.6 +3.0 +0.9<br>5 / 0 / 0 | +1.9, +2.2 %, left with 85.8<br>+2.4 +1.6 +0.1 +0.1 +5.4<br>4 / 1 / 0 |
| Sign flip 20 % | Fashion-MNIST | HSM HeteroFL | **+47.3**, **+71.6** %, left with 18.4<br>+45.1 +60.2 +19.4 +65.9 +46.1<br>0 / 0 / 5 | **+52.7**, **+69.1** %, left with 23.0<br>+56.0 +36.4 +47.0 +78.7 +45.5<br>0 / 0 / 5 | **+44.8**, **+61.9** %, left with 28.6<br>+47.6 +48.8 +43.3 +36.4 +47.9<br>0 / 0 / 5 |
| Sign flip 20 % | Fashion-MNIST | HSM FedRolex | **+34.9**, **+85.3** %, left with **6.0**<br>+36.7 +35.9 +29.7 +38.3 +33.9<br>0 / 0 / 5 | **+53.4**, **+81.2** %, left with **12.4**<br>+61.5 +56.9 +44.2 +50.4 +53.9<br>0 / 0 / 5 | **+44.1**, **+60.3** %, left with 30.2<br>+74.6 +57.1 +19.5 +23.4 +46.1<br>0 / 0 / 5 |
| Sign flip 20 % | Fashion-MNIST | HSM ClusterFedAvg | **+49.0**, **+69.9** %, left with 21.2<br>+11.1 +64.5 +33.1 +66.0 +70.2<br>0 / 0 / 5 | +25.4, +37.4 %, left with 44.0<br>+75.3 +5.8 +39.7 -4.8 +11.2<br>1 / 1 / 3 | **+60.8**, **+86.5** %, left with **10.0**<br>+73.2 +62.9 +45.3 +69.7 +52.9<br>0 / 0 / 5 |
| Sign flip 20 % | Fashion-MNIST | HSM FedDF | **+61.3**, **+78.6** %, left with 17.2<br>+39.6 +73.3 +42.8 +77.0 +74.0<br>0 / 0 / 5 | **+53.3**, **+66.8** %, left with 26.4<br>+63.6 +52.0 +44.6 +52.6 +53.7<br>0 / 0 / 5 | **+70.0**, **+87.5** %, left with **9.8**<br>+82.6 +69.1 +43.0 +80.1 +75.3<br>0 / 0 / 5 |
| Sign flip 20 % | Fashion-MNIST | HSM DC-FL | **+56.2**, **+69.1** %, left with 25.5<br>+22.4 +78.2 +51.3 +70.4 +58.9<br>0 / 0 / 5 | **+42.8**, **+51.4** %, left with 40.9<br>+75.1 +13.9 +79.9 +16.4 +28.6<br>0 / 0 / 5 | **+59.4**, **+70.5** %, left with 24.8<br>+83.8 +18.3 +54.9 +81.4 +58.4<br>0 / 0 / 5 |
| Sign flip 10 % | CIFAR-10 | HS FedAvg | +0.4, +0.7 %, left with 56.8<br>-0.4 -0.9 +2.5 +1.5 -0.6<br>4 / 0 / 0; not hit 1 | +0.9, +1.3 %, left with 65.1<br>+3.5 +0.8 +1.3 +0.6 -1.7<br>2 / 0 / 0; not hit 3 | -0.3, -0.5 %, left with 69.0<br>+3.1 -0.6 +0.6 -2.5 -2.1<br>2 / 0 / 0; not hit 3 |
| Sign flip 10 % | CIFAR-10 | HSM HeteroFL | **+14.4**, **+36.2** %, left with 24.3<br>+11.6 +4.1 +3.7 +23.4 +29.3<br>2 / 0 / 3 | **+17.0**, +34.6 %, left with 33.8<br>+11.3 +2.0 +9.9 +27.5 +34.1<br>1 / 1 / 3 | **+19.4**, **+42.3** %, left with 29.8<br>+28.4 +6.1 +4.2 +38.0 +20.1<br>1 / 1 / 3 |
| Sign flip 10 % | CIFAR-10 | HSM FedRolex | +5.6, +31.4 %, left with **11.4**<br>+1.8 +1.8 +1.9 +9.1 +13.4<br>2 / 1 / 1; not hit 1 | +10.2, +32.0 %, left with 22.5<br>+3.7 +2.6 +5.5 +16.4 +23.1<br>2 / 1 / 2 | +9.4, +20.9 %, left with 41.8<br>+0.9 +4.6 +5.5 +20.0 +16.1<br>2 / 1 / 2 |
| Sign flip 10 % | CIFAR-10 | HSM ClusterFedAvg | +14.2, +34.0 %, left with 26.8<br>-0.5 +13.9 -1.1 +35.3 +23.7<br>1 / 0 / 3; not hit 1 | +15.6, +31.6 %, left with 36.3<br>+1.2 +1.4 +46.7 +30.0 -1.4<br>3 / 0 / 2 | **+23.9**, **+56.7** %, left with 22.5<br>+26.4 +16.2 +5.0 +43.9 +27.9<br>1 / 0 / 4 |
| Sign flip 10 % | CIFAR-10 | HSM FedDF | **+21.2**, **+51.1** %, left with 20.6<br>+13.2 +13.9 +15.4 +39.3 +24.1<br>0 / 0 / 5 | **+19.9**, **+46.4** %, left with 24.0<br>+15.4 +8.0 +32.9 +28.0 +15.0<br>0 / 1 / 4 | **+28.1**, **+61.2** %, left with 17.4<br>+32.6 +8.0 +18.3 +38.6 +43.2<br>0 / 1 / 4 |
| Sign flip 10 % | CIFAR-10 | HSM DC-FL | +16.5, +36.4 %, left with 28.3<br>-1.7 +14.3 +5.2 +44.1 +20.7<br>1 / 1 / 3 | +11.0, +24.5 %, left with 37.0<br>-1.9 +4.9 +25.4 +22.1 +4.3<br>3 / 0 / 2 | +17.6, +35.8 %, left with 30.2<br>+0.3 -6.0 +4.5 +45.5 +43.5<br>2 / 0 / 2; not hit 1 |
| Sign flip 10 % | Fashion-MNIST | HS FedAvg | +0.8, +0.9 %, left with 83.4<br>+1.6 -1.3 +0.8 +4.3 -1.3<br>2 / 0 / 0; not hit 3 | +1.0, +1.1 %, left with 84.7<br>+2.3 +3.8 +0.1 +0.5 -1.8<br>3 / 0 / 0; not hit 2 | **+1.2**, **+1.4** %, left with 86.5<br>+0.5 +2.4 +1.7 +0.6 +0.8<br>3 / 0 / 0; not hit 2 |
| Sign flip 10 % | Fashion-MNIST | HSM HeteroFL | **+26.1**, **+38.7** %, left with 39.6<br>+35.0 +11.2 +10.5 +33.3 +40.3<br>0 / 0 / 5 | **+30.8**, **+40.2** %, left with 44.9<br>+33.9 +19.6 +21.0 +35.0 +44.5<br>0 / 0 / 5 | **+37.3**, **+51.0** %, left with 36.1<br>+42.7 +34.6 +41.4 +35.5 +32.4<br>0 / 0 / 5 |
| Sign flip 10 % | Fashion-MNIST | HSM FedRolex | **+30.5**, **+74.3** %, left with **10.5**<br>+29.6 +30.9 +22.9 +34.3 +34.6<br>0 / 0 / 5 | **+42.7**, **+64.9** %, left with 23.1<br>+41.3 +48.9 +25.6 +44.2 +53.4<br>0 / 0 / 5 | **+28.3**, **+39.1** %, left with 46.0<br>+25.5 +52.8 +16.6 +9.2 +37.4<br>0 / 1 / 4 |
| Sign flip 10 % | Fashion-MNIST | HSM ClusterFedAvg | +36.6, +49.1 %, left with 33.6<br>+72.6 +12.9 -10.2 +56.9 +50.9<br>1 / 0 / 4 | +6.3, +12.4 %, left with 63.1<br>-3.6 -2.4 +41.0 -3.2 -0.2<br>4 / 0 / 1 | **+55.9**, **+79.3** %, left with **15.0**<br>+62.2 +59.5 +45.0 +64.8 +47.7<br>0 / 0 / 5 |
| Sign flip 10 % | Fashion-MNIST | HSM FedDF | **+48.4**, **+62.0** %, left with 30.1<br>+23.3 +39.8 +49.9 +68.3 +60.9<br>0 / 0 / 5 | **+44.4**, **+55.9** %, left with 35.3<br>+26.4 +33.9 +69.0 +46.8 +45.7<br>0 / 0 / 5 | **+68.0**, **+85.3** %, left with **11.8**<br>+70.6 +74.9 +50.2 +69.5 +74.9<br>0 / 0 / 5 |
| Sign flip 10 % | Fashion-MNIST | HSM DC-FL | +24.8, +30.4 %, left with 56.9<br>+10.1 +2.2 +19.2 +69.1 +23.5<br>1 / 0 / 4 | +20.1, +24.3 %, left with 63.6<br>+6.9 +4.6 +73.5 +4.0 +11.4<br>2 / 1 / 2 | **+43.2**, **+51.4** %, left with 41.0<br>+40.9 +5.9 +28.1 +73.6 +67.4<br>0 / 1 / 4 |

- **One size can hide in the mean.** ClusterFedAvg at 10 % on Fashion-MNIST keeps 32.9 points on average: Large **+55.9** in all five seeds, Small +36.6 in four of five, Medium +6.3, recovered in four of five.
- **Weak clean models (rule 8).** ClusterFedAvg Small and Large are weak on CIFAR-10. Medium alone still keeps clearly more than FedAvg at 20 % (+30.6 [6.7, 54.5], weak, both scales), but not at 10 % (+14.7 [-12.0, 41.5]).

Size models that still lose at least this many points:

| Sign flip 10 to 30 % | Dataset | Finished size models | Of collapsed runs | >= 10 | >= 20 | >= 30 | >= 40 | >= 50 | >= 60 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HOM | CIFAR-10 | 45 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HOM | Fashion-MNIST | 45 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HM | CIFAR-10 | 225 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| HM | Fashion-MNIST | 225 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HS | CIFAR-10 | 45 | 0 | 8 | 6 | 6 | 6 | 6 | 4 |
| HS | Fashion-MNIST | 45 | 0 | 12 | 10 | 9 | 7 | 7 | 4 |
| HSM | CIFAR-10 | 207 | 18 | 165 | 135 | 94 | 54 | 10 | 0 |
| HSM | Fashion-MNIST | 198 | 27 | 185 | 170 | 157 | 129 | 98 | 70 |
| HSM HeteroFL | CIFAR-10 | 45 | 0 | 38 | 33 | 24 | 9 | 1 | 0 |
| HSM HeteroFL | Fashion-MNIST | 42 | 3 | 42 | 38 | 37 | 26 | 12 | 9 |
| HSM FedRolex | CIFAR-10 | 45 | 0 | 31 | 18 | 7 | 5 | 2 | 0 |
| HSM FedRolex | Fashion-MNIST | 45 | 0 | 44 | 42 | 36 | 24 | 18 | 7 |
| HSM ClusterFedAvg | CIFAR-10 | 45 | 0 | 37 | 34 | 26 | 18 | 5 | 0 |
| HSM ClusterFedAvg | Fashion-MNIST | 42 | 3 | 35 | 32 | 32 | 30 | 26 | 20 |
| HSM FedDF | CIFAR-10 | 33 | 12 | 31 | 25 | 17 | 5 | 0 | 0 |
| HSM FedDF | Fashion-MNIST | 33 | 12 | 33 | 33 | 31 | 28 | 22 | 18 |
| HSM DC-FL | CIFAR-10 | 39 | 6 | 28 | 25 | 20 | 17 | 2 | 0 |
| HSM DC-FL | Fashion-MNIST | 36 | 9 | 31 | 25 | 21 | 21 | 20 | 16 |

**Does heterogeneity slow recovery, or did the models fall deeper?** Every size model by its own macro-F1 in rounds 89-96, sign flip 10 to 30 %:

| Macro-F1 of the size model at the stop: below 5 left / 5 to 10 / 10 or more | Dataset | 0 to 5 % | 5 to 10 % | 10 to 20 % | 20 % and more |
|---|---|---:|---:|---:|---:|
| HS FedAvg | CIFAR-10 | 0 / 0 / 5 | 0 / 0 / 1 | 0 / 3 / 2 | 31 / 3 / 0 |
| HS FedAvg | Fashion-MNIST | 0 / 0 / 3 | 0 / 0 / 3 | 0 / 3 / 6 | 27 / 3 / 0 |
| HSM HeteroFL | CIFAR-10 | 0 / 0 / 31 | 0 / 0 / 5 | 3 / 1 / 2 | 2 / 1 / 0 |
| HSM HeteroFL | Fashion-MNIST | 0 / 0 / 19 | 0 / 0 / 19 | 0 / 0 / 3 | 0 / 0 / 1 |
| HSM FedRolex | CIFAR-10 | 0 / 1 / 24 | 0 / 2 / 5 | 4 / 3 / 2 | 3 / 1 / 0 |
| HSM FedRolex | Fashion-MNIST | 0 / 0 / 14 | 0 / 0 / 23 | 0 / 1 / 6 | 0 / 0 / 1 |
| HSM ClusterFedAvg | CIFAR-10 | 0 / 0 / 31 | 0 / 0 / 5 | 1 / 1 / 1 | 5 / 1 / 0 |
| HSM ClusterFedAvg | Fashion-MNIST | 0 / 0 / 16 | 0 / 0 / 18 | 0 / 0 / 1 | 6 / 1 / 0 |
| HSM FedDF | CIFAR-10 | 0 / 0 / 19 | 0 / 0 / 3 | 0 / 0 / 5 | 0 / 2 / 4 |
| HSM FedDF | Fashion-MNIST | 0 / 0 / 9 | 0 / 0 / 13 | 0 / 0 / 4 | 0 / 0 / 7 |
| HSM DC-FL | CIFAR-10 | 0 / 0 / 23 | 1 / 1 / 4 | 0 / 1 / 0 | 7 / 1 / 1 |
| HSM DC-FL | Fashion-MNIST | 0 / 0 / 10 | 0 / 0 / 12 | 0 / 0 / 4 | 3 / 2 / 5 |

- **Below 10 % at the stop, none recovers:** 0 of 12 with FedAvg in HS and 0 of 70 with ClusterFedAvg in HSM. All 82 keep 10 points or more.
- **10 % is no sharp limit (owner).** Between 10 and 20 % at the stop, 0 of 14 models recover with FedAvg and 1 of 4 with ClusterFedAvg.
- **Robustness check (owner):** with other rounds for the score at the stop the result is the same.

| Size models that recover (below 5 points left), of all in the group | Score at the stop from | Below 10 % | 10 to 20 % | 20 % and more |
|---|---|---:|---:|---:|
| HS FedAvg | rounds 89-96 | 0 of 12 | 0 of 14 | 58 of 64 |
| HS FedAvg | rounds 93-96 | 0 of 15 | 2 of 14 | 56 of 61 |
| HS FedAvg | round 96 alone | 0 of 12 | 1 of 17 | 57 of 61 |
| HSM ClusterFedAvg | rounds 89-96 | 0 of 70 | 1 of 4 | 11 of 13 |
| HSM ClusterFedAvg | rounds 93-96 | 0 of 66 | 1 of 9 | 11 of 12 |
| HSM ClusterFedAvg | round 96 alone | 0 of 66 | 1 of 9 | 11 of 12 |

Below 10 % none recovers with any of the three. Between 10 and 20 % one or two models recover with the later rounds, so the border is soft.
- **At 20 % and more at the stop, most recover in both:** 58 of 64 in HS, 11 of 13 with ClusterFedAvg, and none keeps 10 points.
- So between FedAvg in HS and ClusterFedAvg in HSM we see **no difference in recovery at the same depth**. But far more ClusterFedAvg models fall that deep: at 20 % 13 and 12 of 15 (CIFAR-10, Fashion-MNIST), at 10 % 8 and 10 of 15, with FedAvg in HS none.
- **The other four methods are different at the top.** Of their 41 size models with 20 % and more at the stop, 19 still keep 10 points or more (14 of 19 on Fashion-MNIST), mostly FedDF (11 of 13) and DC-FL (6 of 19). There depth alone is not enough. Their sizes share weights or knowledge with sizes that fell deeper. That could be a reason, but it is not tested.
- **At similar damage (the pair used for IDS):**

| Dataset | Measure | HSM ClusterFedAvg, 20 % | HS FedAvg, 30 % | Difference |
|---|---|---|---|---|
| CIFAR-10 | at the stop, points | **+31.3** [28.9, 33.8] strong<br>+30.9 +29.9 +30.7 +34.8 +30.5 | **+42.5** [31.9, 53.1] strong<br>+54.1 +32.2 +42.9 +36.7 +46.7 | -11.2 [-22.5, 0.2]<br>-23.2 -2.4 -12.2 -1.9 -16.2 |
| CIFAR-10 | at the stop, percent | **+85.7** [79.1, 92.3] strong<br>+82.9 +78.1 +86.6 +89.6 +91.3 | **+77.5** [57.6, 97.3] strong<br>+93.5 +56.1 +78.0 +67.6 +92.1 | +8.3 [-9.5, 26.0]<br>-10.6 +22.1 +8.6 +22.0 -0.8 |
| CIFAR-10 | left, points | **+32.6** [27.9, 37.4] strong<br>+34.0 +28.2 +29.1 +36.7 +35.4 | +28.8 [-7.2, 64.7]<br>+62.5 +6.2 +11.2 +5.7 +58.2 | +3.9 [-30.2, 38.0]<br>-28.5 +22.0 +17.8 +31.0 -22.9 |
| CIFAR-10 | left, percent | **+72.7** [58.7, 86.8] strong<br>+67.7 +60.5 +66.7 +80.5 +88.2 | +45.2 [-11.1, 101.5]<br>+95.4 +9.2 +17.8 +9.5 +94.1 | +27.5 [-24.7, 79.8]<br>-27.7 +51.3 +48.9 +71.0 -5.9 |
| Fashion-MNIST | at the stop, points | **+59.6** [54.4, 64.9] strong<br>+66.5 +57.8 +55.2 +60.1 +58.6 | **+70.3** [63.6, 77.1] strong<br>+78.7 +69.5 +70.4 +63.4 +69.8 | **-10.7** [-16.2, -5.2] strong<br>-12.1 -11.7 -15.2 -3.3 -11.2 |
| Fashion-MNIST | at the stop, percent | **+86.7** [81.6, 91.8] strong<br>+90.2 +82.1 +89.0 +82.3 +89.8 | **+87.0** [78.9, 95.0] strong<br>+94.4 +81.2 +86.2 +80.3 +92.9 | -0.3 [-4.2, 3.5]<br>-4.1 +0.9 +2.7 +2.0 -3.1 |
| Fashion-MNIST | left, points | **+45.1** [38.8, 51.3] strong<br>+53.2 +44.4 +39.4 +43.7 +44.8 | **+40.3** [5.7, 74.9] weak<br>+66.1 +15.6 +40.6 +9.4 +69.8 | +4.8 [-27.4, 37.0]<br>-12.9 +28.8 -1.2 +34.3 -25.0 |
| Fashion-MNIST | left, percent | **+64.6** [58.6, 70.5] strong<br>+69.7 +62.3 +62.4 +58.9 +69.6 | **+47.0** [6.7, 87.4] weak<br>+74.6 +18.5 +47.5 +10.9 +83.7 | +17.5 [-17.2, 52.3]<br>-5.0 +43.9 +14.9 +48.0 -14.1 |

- At the stop both had lost about the same part of the clean score on Fashion-MNIST (86.7 and 87.0 %). What is left has no clear direction.

**Differences in what is left:**

| Attack | Dataset | Difference in what is left | Points, seeds, percent |
|---|---|---|---|
| Sign flip 30 % | CIFAR-10 | HS - HOM | +23.9 [-11.9, 59.7]<br>+57.7 +0.7 +7.2 +0.9 +52.8<br>+39.2 in % |
| Sign flip 30 % | CIFAR-10 | HM HeteroFL - HOM | +0.6 [-0.1, 1.2]<br>+1.3 +0.2 -0.0 +0.8 +0.5<br>**+1.0** in % |
| Sign flip 30 % | CIFAR-10 | HM FedRolex - HOM | **+2.9** [1.2, 4.5] strong; 129-192: **+3.6**<br>+4.9 +1.7 +2.7 +3.3 +1.7<br>**+8.0** in %; claim yes |
| Sign flip 30 % | CIFAR-10 | HM ClusterFedAvg - HOM | +0.2 [-0.6, 0.9]<br>+0.5 -0.5 +1.0 -0.3 +0.1<br>+0.4 in % |
| Sign flip 30 % | CIFAR-10 | HSM HeteroFL - HS | +8.6 [-24.6, 41.7]<br>-15.5 +31.8 +22.5 +29.0 -24.9<br>+35.1 in % |
| Sign flip 30 % | CIFAR-10 | HSM FedRolex - HS | +0.4 [-37.4, 38.2]; 129-192: +0.1<br>-32.3 +24.7 +19.4 +23.7 -33.5<br>+39.2 in % |
| Sign flip 30 % | CIFAR-10 | HSM ClusterFedAvg - HS | +15.1 [-22.5, 52.8]<br>-15.2 +41.7 +31.1 +38.3 -20.3<br>+49.0 in % |
| Sign flip 30 % | CIFAR-10 | HM FedDF - ClusterFedAvg | +0.6 [0.0, 1.1]<br>-0.0 +0.9 +0.2 +0.9 +0.8<br>**+0.8** in % |
| Sign flip 30 % | CIFAR-10 | HM DC-FL - ClusterFedAvg | -0.4 [-1.2, 0.3]<br>-1.2 -0.3 -0.6 +0.4 -0.6<br>-0.5 in % |
| Sign flip 30 % | CIFAR-10 | HSM FedDF - ClusterFedAvg | -4.3 (n = 1)<br>- - -4.3 - - |
| Sign flip 30 % | CIFAR-10 | HSM DC-FL - ClusterFedAvg | +3.6 (n = 3)<br>- - +1.0 +3.0 +6.8 |
| Sign flip 30 % | Fashion-MNIST | HS - HOM | **+39.5** [5.0, 74.1] weak<br>+65.5 +14.9 +39.8 +8.6 +68.9<br>**+46.2** in %; claim yes |
| Sign flip 30 % | Fashion-MNIST | HM HeteroFL - HOM | **+0.3** [0.0, 0.6] weak<br>+0.1 +0.7 +0.2 +0.1 +0.3<br>**+0.3** in %; claim yes |
| Sign flip 30 % | Fashion-MNIST | HM FedRolex - HOM | **+3.0** [2.2, 3.7] strong; 129-192: **+4.1**<br>+3.1 +3.5 +3.5 +2.2 +2.5<br>**+3.8** in %; claim yes |
| Sign flip 30 % | Fashion-MNIST | HM ClusterFedAvg - HOM | -0.1 [-0.3, 0.2]<br>-0.1 -0.0 -0.3 +0.2 -0.1<br>-0.1 in % |
| Sign flip 30 % | Fashion-MNIST | HSM HeteroFL - HS | +22.7 (n = 4)<br>- +32.0 +16.8 +52.5 -10.5 |
| Sign flip 30 % | Fashion-MNIST | HSM FedRolex - HS | +12.3 [-24.6, 49.2]; 129-192: +11.0<br>-6.9 +36.0 +5.5 +49.2 -22.3<br>**+40.8** in % |
| Sign flip 30 % | Fashion-MNIST | HSM ClusterFedAvg - HS | +19.7 (n = 4)<br>+2.9 - +20.6 +60.6 -5.4 |
| Sign flip 30 % | Fashion-MNIST | HM FedDF - ClusterFedAvg | **+0.4** [0.2, 0.5] strong<br>+0.5 +0.4 +0.5 +0.2 +0.3<br>**+0.4** in %; claim yes |
| Sign flip 30 % | Fashion-MNIST | HM DC-FL - ClusterFedAvg | -0.1 [-0.6, 0.4]<br>-0.1 -0.1 +0.3 -0.8 +0.1<br>-0.1 in % |
| Sign flip 30 % | Fashion-MNIST | HSM FedDF - ClusterFedAvg | +14.4 (n = 1)<br>- - +14.4 - - |
| Sign flip 30 % | Fashion-MNIST | HSM DC-FL - ClusterFedAvg | +13.3 (n = 2)<br>- - +15.5 +11.2 - |
| Sign flip 20 % | CIFAR-10 | HS - HOM | -0.8 [-2.3, 0.6]<br>-0.3 +0.9 -1.7 -2.0 -1.0<br>-0.4 in % |
| Sign flip 20 % | CIFAR-10 | HM HeteroFL - HOM | +0.1 [-0.3, 0.6]<br>-0.4 +0.4 +0.4 -0.0 +0.3<br>+0.3 in % |
| Sign flip 20 % | CIFAR-10 | HM FedRolex - HOM | **+1.6** [1.1, 2.2] strong; 129-192: **+2.1**<br>+1.2 +1.7 +2.4 +1.5 +1.4<br>**+4.6** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HM ClusterFedAvg - HOM | -0.2 [-0.6, 0.1]<br>-0.0 -0.2 +0.1 -0.5 -0.6<br>-0.2 in % |
| Sign flip 20 % | CIFAR-10 | HSM HeteroFL - HS | **+28.5** [16.3, 40.6] strong<br>+39.1 +30.0 +12.5 +32.1 +28.7<br>**+62.2** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HSM FedRolex - HS | **+18.2** [7.6, 28.7] strong; 129-192: **+18.1**<br>+26.4 +11.7 +6.8 +24.4 +21.5<br>**+58.7** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HSM ClusterFedAvg - HS | **+30.6** [25.3, 36.0] strong<br>+31.3 +24.5 +28.4 +35.6 +33.3<br>**+69.7** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HM FedDF - ClusterFedAvg | **+0.7** [0.0, 1.4] weak<br>+0.1 +1.1 +1.0 +0.1 +1.2<br>**+0.9** in %; claim yes |
| Sign flip 20 % | CIFAR-10 | HM DC-FL - ClusterFedAvg | -0.2 [-0.6, 0.2]<br>-0.5 -0.1 -0.1 -0.6 +0.2<br>-0.3 in % |
| Sign flip 20 % | CIFAR-10 | HSM FedDF - ClusterFedAvg | +2.0 [-1.7, 5.6]<br>+6.4 +1.2 +0.0 -1.1 +3.4<br>+6.5 in % |
| Sign flip 20 % | CIFAR-10 | HSM DC-FL - ClusterFedAvg | -4.3 [-13.0, 4.5]<br>-4.5 -13.6 -8.1 +0.6 +4.2<br>-10.9 in % |
| Sign flip 20 % | Fashion-MNIST | HS - HOM | **+2.3** [1.3, 3.3] strong<br>+1.5 +2.7 +1.3 +2.7 +3.2<br>**+2.7** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HM HeteroFL - HOM | +0.2 [-0.2, 0.5]<br>-0.1 +0.6 +0.0 +0.2 +0.1<br>+0.2 in % |
| Sign flip 20 % | Fashion-MNIST | HM FedRolex - HOM | **+1.7** [1.2, 2.2] strong; 129-192: **+2.4**<br>+1.5 +2.3 +1.9 +1.1 +1.8<br>**+2.2** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HM ClusterFedAvg - HOM | +0.0 [-0.1, 0.1]<br>-0.1 +0.1 -0.1 +0.0 +0.0<br>+0.0 in % |
| Sign flip 20 % | Fashion-MNIST | HSM HeteroFL - HS | **+45.6** [35.6, 55.7] strong<br>+47.5 +45.5 +34.9 +57.3 +42.9<br>**+64.4** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HSM FedRolex - HS | **+41.5** [28.7, 54.2] strong; 129-192: **+41.7**<br>+55.5 +47.0 +29.5 +34.4 +41.0<br>**+72.5** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HSM ClusterFedAvg - HS | **+42.4** [36.1, 48.7] strong<br>+51.1 +41.4 +37.7 +40.7 +41.2<br>**+61.5** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HM FedDF - ClusterFedAvg | **+0.1** [0.1, 0.2] strong<br>+0.1 +0.1 +0.0 +0.2 +0.2<br>**+0.1** in %; claim yes |
| Sign flip 20 % | Fashion-MNIST | HM DC-FL - ClusterFedAvg | -0.2 [-0.4, -0.0]<br>-0.3 -0.2 -0.3 -0.3 +0.1<br>-0.2 in % |
| Sign flip 20 % | Fashion-MNIST | HSM FedDF - ClusterFedAvg | **+16.5** [4.6, 28.3] weak<br>+8.7 +20.4 +4.1 +26.2 +22.9<br>+13.0 in %; claim no: percent |
| Sign flip 20 % | Fashion-MNIST | HSM DC-FL - ClusterFedAvg | +7.7 [-6.1, 21.5]<br>+7.2 -7.6 +22.7 +12.4 +3.9<br>-0.9 in % |
| Sign flip 10 % | CIFAR-10 | HS - HOM | -1.0 [-3.0, 0.9]<br>+0.5 -1.3 +0.3 -1.6 -3.2<br>-1.2 in % |
| Sign flip 10 % | CIFAR-10 | HM HeteroFL - HOM | +0.1 [-0.5, 0.6]<br>-0.3 +0.7 -0.2 +0.3 -0.3<br>+0.2 in % |
| Sign flip 10 % | CIFAR-10 | HM FedRolex - HOM | **+0.5** [0.1, 1.0] weak; 129-192: **+0.6**<br>+0.7 +0.4 +1.0 +0.5 +0.1<br>**+1.7** in %; claim yes |
| Sign flip 10 % | CIFAR-10 | HM ClusterFedAvg - HOM | -0.5 [-1.0, 0.0]<br>-0.9 +0.1 -0.3 -0.9 -0.4<br>-0.6 in % |
| Sign flip 10 % | CIFAR-10 | HSM HeteroFL - HS | **+16.6** [0.9, 32.2] weak<br>+15.1 +4.3 +4.5 +29.8 +29.3<br>**+37.2** in %; claim yes |
| Sign flip 10 % | CIFAR-10 | HSM FedRolex - HS | +8.1 [-2.4, 18.6]; 129-192: +8.4<br>+0.1 +3.2 +2.8 +15.3 +19.0<br>+27.6 in % |
| Sign flip 10 % | CIFAR-10 | HSM ClusterFedAvg - HS | **+17.6** [3.4, 31.8] weak<br>+7.0 +10.7 +15.4 +36.6 +18.2<br>**+40.3** in %; claim yes |
| Sign flip 10 % | CIFAR-10 | HM FedDF - ClusterFedAvg | **+0.3** [0.1, 0.5] moderate<br>+0.2 +0.3 +0.1 +0.5 +0.4<br>**+0.4** in %; claim yes |
| Sign flip 10 % | CIFAR-10 | HM DC-FL - ClusterFedAvg | -0.1 [-0.3, 0.1]<br>-0.3 -0.1 -0.0 -0.1 +0.2<br>-0.1 in % |
| Sign flip 10 % | CIFAR-10 | HSM FedDF - ClusterFedAvg | +5.2 [-2.2, 12.5]<br>+11.4 -0.6 +5.3 -1.1 +10.7<br>+12.1 in % |
| Sign flip 10 % | CIFAR-10 | HSM DC-FL - ClusterFedAvg | -2.9 [-10.8, 5.0]<br>-10.1 -6.1 -5.2 +0.8 +6.1<br>-8.5 in % |
| Sign flip 10 % | Fashion-MNIST | HS - HOM | +0.8 [-0.6, 2.2]<br>+1.2 +1.6 +0.8 +1.6 -1.1<br>+0.9 in % |
| Sign flip 10 % | Fashion-MNIST | HM HeteroFL - HOM | +0.1 [-0.2, 0.3]<br>-0.1 +0.4 +0.1 -0.1 +0.0<br>+0.1 in % |
| Sign flip 10 % | Fashion-MNIST | HM FedRolex - HOM | **+0.7** [0.3, 1.1] strong; 129-192: **+0.9**<br>+0.2 +1.2 +0.7 +0.7 +0.6<br>**+0.9** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HM ClusterFedAvg - HOM | +0.1 [-0.0, 0.2]<br>+0.2 +0.0 +0.1 +0.1 +0.1<br>+0.1 in % |
| Sign flip 10 % | Fashion-MNIST | HSM HeteroFL - HS | **+30.4** [20.1, 40.7] strong<br>+35.7 +20.2 +23.5 +32.9 +39.9<br>**+42.2** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HSM FedRolex - HS | **+32.8** [20.9, 44.7] strong; 129-192: **+33.8**<br>+30.7 +42.5 +20.8 +27.5 +42.6<br>**+58.3** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HSM ClusterFedAvg - HS | **+31.9** [21.1, 42.8] strong<br>+42.3 +21.7 +24.4 +37.7 +33.6<br>**+45.9** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HM FedDF - ClusterFedAvg | -0.0 [-0.3, 0.2]<br>-0.3 +0.3 -0.1 -0.1 +0.1<br>-0.0 in % |
| Sign flip 10 % | Fashion-MNIST | HM DC-FL - ClusterFedAvg | **-0.3** [-0.6, -0.1] weak<br>-0.5 -0.0 -0.2 -0.4 -0.4<br>**-0.3** in %; claim yes |
| Sign flip 10 % | Fashion-MNIST | HSM FedDF - ClusterFedAvg | +20.7 [3.3, 38.0]<br>-3.6 +26.2 +31.1 +22.0 +27.7<br>+20.8 in % |
| Sign flip 10 % | Fashion-MNIST | HSM DC-FL - ClusterFedAvg | -3.6 [-25.2, 18.0]<br>-24.4 -19.1 +15.0 +9.4 +1.3<br>-11.6 in % |

Per size, ClusterFedAvg in HSM minus FedAvg in HS:

| Sign flip | Dataset | Small | Medium | Large |
|---|---|---|---|---|
| 30 % | CIFAR-10 | +11.3 [-16.5, 39.1]<br>-9.6 +32.7 +13.1 +33.6 -13.4<br>+45.2 in % | +19.1 [-18.5, 56.6]<br>-14.2 +46.9 +35.2 +40.7 -13.2<br>+49.1 in % | +15.0 [-34.2, 64.2]<br>-21.9 +45.5 +45.1 +40.7 -34.3<br>+52.9 in % |
| 30 % | Fashion-MNIST | +11.6 (n = 4)<br>-12.8 - +9.8 +59.5 -10.0 | +22.5 (n = 4)<br>+9.4 - +14.6 +59.6 +6.3 | +24.9 (n = 4)<br>+12.1 - +37.3 +62.6 -12.4 |
| 20 % | CIFAR-10 | **+28.7** [10.0, 47.5] strong<br>+5.4 +36.0 +21.8 +39.3 +41.2<br>**+73.0** in %; claim yes | **+30.6** [6.7, 54.5] weak<br>+47.9 +0.2 +45.1 +25.2 +34.6<br>**+61.5** in %; claim yes | **+32.5** [19.3, 45.7] strong<br>+40.5 +37.3 +18.3 +42.2 +24.1<br>**+74.5** in %; claim yes |
| 20 % | Fashion-MNIST | **+45.1** [14.3, 75.9] weak<br>+10.0 +61.9 +27.6 +60.1 +65.6<br>**+65.2** in %; claim yes | +23.3 [-17.6, 64.1]<br>+72.5 +1.1 +40.3 -7.8 +10.4<br>+34.9 in % | **+58.9** [44.0, 73.8] strong<br>+70.8 +61.3 +45.2 +69.6 +47.5<br>**+84.3** in %; claim yes |
| 10 % | CIFAR-10 | +13.8 [-5.9, 33.6]<br>-0.1 +14.8 -3.7 +33.9 +24.3<br>+33.3 in % | +14.7 [-12.0, 41.5]<br>-2.2 +0.6 +45.5 +29.5 +0.3<br>+30.3 in % | **+24.1** [4.8, 43.5] weak<br>+23.3 +16.8 +4.4 +46.3 +30.0<br>**+57.2** in %; claim yes |
| 10 % | Fashion-MNIST | +35.8 [-5.6, 77.2]<br>+71.0 +14.2 -11.0 +52.7 +52.2<br>+48.2 in % | +5.3 [-19.6, 30.3]<br>-5.9 -6.3 +40.8 -3.6 +1.6<br>+11.4 in % | **+54.7** [43.3, 66.0] strong<br>+61.7 +57.2 +43.3 +64.2 +46.9<br>**+78.0** in %; claim yes |

- **Separation leaves clearly more** at 20 % (+30.6 and +42.4, strong) and at 10 % (+17.6 weak, +31.9 strong), all on both scales, as in Block 5. HeteroFL too, FedRolex except at 10 % on CIFAR-10.
- **HM leaves no more than HOM** with ClusterFedAvg under any flip. FedRolex leaves a little more (0.5 to 3.0 with sign flip).
- **Server training in HM (for message 5).** The help of FedDF under random flip 30 % is gone after the attack, and it even leaves a little more than ClusterFedAvg: **+2.1** [1.4, 2.8] strong on CIFAR-10 and +0.3 [0.1, 0.5] weak on Fashion-MNIST. With Gaussian noise +3.6 and +1.5, both strong. Our own method DC-FL leaves the same after random flip, and **less** after Gaussian noise (-3.4 [-4.0, -2.9] and -1.8 [-2.5, -1.0], strong). In HSM no server difference under sign flip carries a claim.

**When does it go back?** Damage at the stop / rounds 97-128 / 129-160 / 161-192:

| Attack | Dataset | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 10.9 / 7.4 / 5.3 / 4.9 | 15.6 / 8.6 / 5.8 / 5.1 | 42.5 / 33.2 / 28.3 / 28.8 | 37.0 / 36.7 / 38.5 / 37.3 | 26.9 / 26.6 / 28.2 / 29.2 | 34.6 / 37.1 / 42.7 / 43.9 | 40.5 / 41.1 / 41.4 / 38.1 (n = 1) | 41.6 / 40.3 / 43.9 / 45.1 (n = 3) |
| Sign flip 30 % | Fashion-MNIST | 2.4 / 1.4 / 0.8 / 0.7 | 4.0 / 1.5 / 0.8 / 0.7 | 70.3 / 52.3 / 42.6 / 40.3 | 66.6 / 60.5 / 58.2 / 56.5 (n = 4) | 49.2 / 50.0 / 52.3 / 52.6 | 65.2 / 65.4 / 67.8 / 66.1 (n = 4) | 75.4 / 72.9 / 76.7 / 75.5 (n = 1) | 73.1 / 73.1 / 76.9 / 78.9 (n = 2) |
| Sign flip 20 % | CIFAR-10 | 5.6 / 4.0 / 3.1 / 2.9 | 7.2 / 4.1 / 2.9 / 2.6 | 18.9 / 7.5 / 2.9 / 2.0 | 35.3 / 33.2 / 32.4 / 30.5 | 23.2 / 21.3 / 21.0 / 20.2 | 31.3 / 30.7 / 32.7 / 32.6 | 38.8 / 37.1 / 36.6 / 34.6 | 36.6 / 31.1 / 29.1 / 28.4 |
| Sign flip 20 % | Fashion-MNIST | 1.2 / 0.7 / 0.4 / 0.4 | 1.8 / 0.8 / 0.5 / 0.4 | 29.7 / 10.9 / 2.9 / 2.7 | 66.5 / 57.0 / 51.0 / 48.3 | 48.6 / 45.2 / 44.8 / 44.1 | 59.6 / 51.6 / 47.2 / 45.1 | 71.5 / 61.0 / 59.9 / 61.6 | 65.5 / 55.3 / 51.9 / 52.8 |
| Sign flip 10 % | CIFAR-10 | 2.2 / 1.7 / 1.5 / 1.4 | 2.8 / 1.6 / 1.1 / 0.9 | 6.5 / 3.1 / 0.9 / 0.3 | 26.6 / 20.9 / 18.6 / 16.9 | 16.2 / 11.4 / 9.6 / 8.4 | 21.6 / 20.0 / 18.9 / 17.9 | 29.8 / 25.1 / 22.9 / 23.1 | 24.7 / 19.0 / 15.0 / 15.0 |
| Sign flip 10 % | Fashion-MNIST | 0.3 / 0.2 / 0.2 / 0.2 | 0.6 / 0.4 / 0.3 / 0.3 | 9.0 / 3.8 / 0.5 / 1.0 | 60.9 / 48.5 / 34.9 / 31.4 | 43.4 / 38.3 / 35.4 / 33.8 | 48.8 / 39.4 / 35.2 / 32.9 | 66.7 / 51.8 / 48.2 / 53.6 | 42.9 / 35.0 / 29.8 / 29.4 |
| Random flip 30 % | CIFAR-10 | 10.1 / 3.3 / 2.3 / 2.0 | 11.2 / 2.8 / 1.7 / 1.4 | 19.2 / 9.3 / 6.3 / 2.7 | 15.4 / 8.0 / 5.0 / 3.2 | 11.4 / 6.1 / 4.4 / 4.0 | 14.1 / 7.3 / 4.9 / 2.5 | 17.6 / 7.7 / 3.8 / 3.0 | 18.0 / 7.9 / 4.1 / 2.8 |
| Random flip 30 % | Fashion-MNIST | 9.9 / 0.9 / 0.5 / 0.4 | 10.1 / 0.8 / 0.4 / 0.3 | 14.8 / 8.0 / 2.7 / 2.2 | 22.1 / 8.7 / 4.7 / 4.7 | 17.2 / 7.6 / 7.3 / 4.9 | 21.5 / 7.5 / 2.5 / 1.3 | 13.7 / 3.3 / 1.9 / 1.2 | 15.3 / 6.7 / 4.2 / 4.3 |
| Gaussian 30 % | CIFAR-10 | 30.1 / 22.1 / 20.8 / 20.6 | 45.4 / 31.5 / 29.0 / 28.3 | 27.6 / 19.2 / 20.4 / 21.3 | 23.2 / 21.8 / 22.4 / 21.2 | 19.1 / 18.0 / 17.4 / 16.7 | 24.3 / 21.1 / 23.2 / 22.3 | 31.2 / 25.2 / 23.8 / 20.5 | 29.6 / 24.1 / 24.2 / 23.7 |
| Gaussian 30 % | Fashion-MNIST | 8.1 / 4.3 / 3.6 / 3.5 | 16.6 / 8.0 / 6.5 / 6.1 | 12.9 / 6.5 / 7.0 / 6.2 | 18.2 / 12.5 / 10.4 / 8.7 | 26.2 / 24.2 / 22.8 / 20.9 | 24.4 / 13.7 / 10.7 / 8.6 | 30.9 / 15.8 / 14.4 / 14.5 | 23.0 / 16.0 / 15.8 / 17.4 |

Rounds after the stop until damage stays below 5 points (0: it never was above; >96: not reached):

| Attack | Dataset | HOM FedAvg | HM ClusterFedAvg | HS FedAvg | HSM HeteroFL | HSM FedRolex | HSM ClusterFedAvg | HSM FedDF | HSM DC-FL |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 48 >96 32 48 >96 | >96 88 80 48 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | coll. coll. >96 coll. coll. | coll. coll. >96 >96 >96 |
| Sign flip 30 % | Fashion-MNIST | 0 0 0 0 0 | 0 0 0 0 0 | >96 >96 >96 >96 >96 | coll. >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 coll. >96 >96 >96 | coll. coll. >96 coll. coll. | coll. coll. >96 >96 coll. |
| Sign flip 20 % | CIFAR-10 | 8 0 0 0 0 | 8 8 0 8 8 | 8 48 32 8 24 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 |
| Sign flip 20 % | Fashion-MNIST | 0 0 0 0 0 | 0 0 0 0 0 | 8 16 32 16 24 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 |
| Sign flip 10 % | CIFAR-10 | 0 0 0 0 0 | 0 0 0 0 0 | 40 0 40 0 0 | >96 64 >96 >96 >96 | 64 40 64 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | 24 88 >96 >96 >96 |
| Sign flip 10 % | Fashion-MNIST | 0 0 0 0 0 | 0 0 0 0 0 | 8 8 24 8 8 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 64 >96 >96 >96 |
| Random flip 30 % | CIFAR-10 | 0 0 0 0 0 | 0 0 0 0 0 | 48 72 56 64 72 | 32 48 >96 56 48 | 64 56 40 >96 >96 | 40 64 56 40 48 | 24 >96 24 8 40 | 64 32 48 >96 >96 |
| Random flip 30 % | Fashion-MNIST | 0 0 0 0 0 | 0 0 0 0 0 | 24 24 24 40 24 | 16 8 >96 32 >96 | 48 >96 88 72 88 | 16 32 24 >96 16 | 0 8 8 0 72 | 0 72 72 >96 >96 |
| Gaussian 30 % | CIFAR-10 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 |
| Gaussian 30 % | Fashion-MNIST | 0 8 0 8 8 | >96 >96 >96 >96 >96 | >96 24 >96 >96 >96 | >96 80 >96 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 72 >96 >96 | >96 >96 >96 >96 >96 | >96 >96 >96 >96 >96 |

- FedAvg in HS needs 8 to 48 rounds at 20 %. ClusterFedAvg does not get there in any of the ten runs at 10 % or at 20 %.
- On CIFAR-10 at 30 % the damage of ClusterFedAvg even **rises** after the attack, by 9.3 [6.5, 12.1] points: the attacked models stay at the bottom while the clean ones go on learning.

**Why the same rounds matter.** Runs that were hit (sign flip) and end below 5 points:

| Runs that were hit (mean of the sizes), sign flip 10 to 30 % | Below 5 points against the clean run in the same rounds | Below 5 points against the clean score of rounds 65-96 |
|---|---:|---:|
| HOM | 8 of 10 | 10 of 10 |
| HM | 37 of 55 | 55 of 55 |
| HS | 15 of 25 | 19 of 25 |
| HSM | 7 of 135 | 15 of 135 |

**Speaks against it:** (1) The learning rate is nearly zero in rounds 161-192, so models may have had too little time. (2) ClusterFedAvg loses more, so more can remain, and the table by depth is not matched for size, seed or attacker share. (3) Both image datasets share the client splits. (4) 15 runs collapsed and are not in the averages, so HSM looks better than it is, mostly FedDF and DC-FL. (5) The limits are choices. The tables give every seed.

**What would test it:** the same runs with more rounds or a constant rate after the stop. This is in no plan.

**Safe (G2):** "With 20 % sign-flipping clients and non-IID data, none of five FedAvg runs on either image dataset still had 10 points of damage 65 to 96 rounds after the attack. With ClusterFedAvg all five did, on both datasets." And: "Models that had fallen below 10 % macro-F1 when the attack stopped did not recover within our 192 rounds, neither with FedAvg (0 of 12 size models) nor with ClusterFedAvg (0 of 70), both with non-IID data." **Do not write:** "The damage is permanent", "mixed sizes slow recovery", or "only sign flipping leaves damage" (Gaussian noise does too).

**Place (owner, 26 December):** the like-with-like counts and one sentence on depth in the main text beside message 4 ("can last"), the falling learning rate in the same paragraph and in the limits (rule 13). `fig_g_images.png` is a candidate for the main text (Block 12). Tables in the appendix.

**Caption of `fig_g_images.png` (owner):** left and middle, damage in blocks of eight rounds at 10 and 20 % sign flip. The shaded area is the 95 % t interval over five seeds. Right, every size model at 10, 20 **and 30 %**; 30 % is only in these panels. One of the 30 ClusterFedAvg runs collapsed (Fashion-MNIST, 30 %) and has no marks.

**IDS (G2): partly the same.** Sign flip with both kinds of heterogeneity leaves damage on all four datasets, more often here. Models that fell deepest rarely came back on ToN-IoT too (12 of 16 below 5 % lost). Different: on the images FedAvg in HS stays damaged at 30 % (3 and 4 of 5 runs), and Gaussian noise leaves damage, which it did in no IDS run.

## Against the first reading (sections 1 to 3)

Row 4b (damage left at 20 %, +30.6 and +42.4) is confirmed, also in percent. Its reading changes: it shows that ClusterFedAvg ends lower, not that it recovers more slowly from the same depth.

# Block 10: which runs break? (H1 to H4)

The number of collapsed runs, their rounds and the low and high values follow the **registered** collapse rule (IMAGE192_POLICY_v1.1). The prediction was written on 24 December as an **exploratory prediction**. The first size, the spread, the growth of the models and the reasons are **exploratory**.

Tool: `tools/ids/image_breaks.py` with `test_image_breaks.py`. The definitions were pushed (4989359) before the run. The 15 runs, their rounds and the first size of each were known from the first reading, so H1 to H3 are no new results. **Added after the first run:** the comparison of the splits of all four datasets, how often Large grows most, the stop lengths against ClusterFedAvg of the same seed, and growth against recovery. Figure: `fig_h_images.png` (`notebooks/image_figure_breaks.ipynb`).

**Growth** of a size model: length of the model that clients receive, divided by its length in the clean run of the same method, seed and round. A size **explodes** from the first round after which its growth stays above 10 until the stop or round 96 (checks 5 and 30). 10 is the limit of the first reading.

## H1. Where and how often?

**Answer.** 15 of 1,440 main runs collapsed, all with sign flip 30 % in HSM (15 of 50), in rounds 75 to 97. But growing models are much more common than collapsed runs.

| Condition | Attack | Runs | Collapsed |
|---|---|---:|---:|
| HOM | no attack | 30 | 0 |
| HOM | sign flip 30 % | 30 | 0 |
| HOM | sign flip 10 and 20 % | 60 | 0 |
| HOM | all other attacks | 150 | 0 |
| HM | no attack | 50 | 0 |
| HM | sign flip 30 % | 50 | 0 |
| HM | sign flip 10 and 20 % | 100 | 0 |
| HM | all other attacks | 250 | 0 |
| HS | no attack | 30 | 0 |
| HS | sign flip 30 % | 30 | 0 |
| HS | sign flip 10 and 20 % | 60 | 0 |
| HS | all other attacks | 150 | 0 |
| HSM | no attack | 50 | 0 |
| HSM | sign flip 30 % | 50 | 15 |
| HSM | sign flip 10 and 20 % | 100 | 0 |
| HSM | all other attacks | 250 | 0 |

Round of the stop (-: finished):

| Sign flip 30 %, HSM: round of the stop | Dataset | Seed 42 | Seed 211 | Seed 307 | Seed 509 | Seed 701 | Collapsed |
|---|---|---:|---:|---:|---:|---:|---:|
| HeteroFL | CIFAR-10 | - | - | - | - | - | 0 of 5 |
| HeteroFL | Fashion-MNIST | 91 | - | - | - | - | 1 of 5 |
| FedRolex | CIFAR-10 | - | - | - | - | - | 0 of 5 |
| FedRolex | Fashion-MNIST | - | - | - | - | - | 0 of 5 |
| ClusterFedAvg | CIFAR-10 | - | - | - | - | - | 0 of 5 |
| ClusterFedAvg | Fashion-MNIST | - | 90 | - | - | - | 1 of 5 |
| FedDF | CIFAR-10 | 86 | 83 | - | 84 | 85 | 4 of 5 |
| FedDF | Fashion-MNIST | 77 | 75 | - | 97 | 85 | 4 of 5 |
| DC-FL | CIFAR-10 | 97 | 75 | - | - | - | 2 of 5 |
| DC-FL | Fashion-MNIST | 90 | 76 | - | - | 93 | 3 of 5 |

Finished runs with a size that had grown more than 10 times at round 96 (in brackets: more than 5, more than 30):

| Finished runs with a size that has grown more than 10 times at round 96 (checks 5, 30) | Condition | CIFAR-10 | Fashion-MNIST |
|---|---|---:|---:|
| Sign flip 30 % | HOM | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Sign flip 30 % | HM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Sign flip 30 % | HS | 2 of 15 (6, 0) | 5 of 15 (9, 4) |
| Sign flip 30 % | HSM | 19 of 19 (19, 17) | 16 of 16 (16, 16) |
| Sign flip 20 % | HOM | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Sign flip 20 % | HM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Sign flip 20 % | HS | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Sign flip 20 % | HSM | 18 of 25 (20, 17) | 23 of 25 (25, 21) |
| Sign flip 10 % | HOM | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Sign flip 10 % | HM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Sign flip 10 % | HS | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Sign flip 10 % | HSM | 9 of 25 (14, 7) | 17 of 25 (22, 15) |
| Random flip 30 % | HOM | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Random flip 30 % | HM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Random flip 30 % | HS | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Random flip 30 % | HSM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Random flip 20 % | HOM | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Random flip 20 % | HM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Random flip 20 % | HS | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Random flip 20 % | HSM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Random flip 10 % | HOM | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Random flip 10 % | HM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Random flip 10 % | HS | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Random flip 10 % | HSM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Targeted flip 30 %, rate | HOM | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Targeted flip 30 %, rate | HM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Targeted flip 30 %, rate | HS | 0 of 15 (0, 0) | 0 of 15 (0, 0) |
| Targeted flip 30 %, rate | HSM | 0 of 25 (0, 0) | 0 of 25 (0, 0) |
| Gaussian 30 % | HOM | 0 of 15 (10, 0) | 0 of 15 (0, 0) |
| Gaussian 30 % | HM | 0 of 25 (25, 0) | 0 of 25 (25, 0) |
| Gaussian 30 % | HS | 0 of 15 (15, 0) | 0 of 15 (0, 0) |
| Gaussian 30 % | HSM | 14 of 25 (25, 0) | 0 of 25 (25, 0) |

- **Every one of the 50 HSM runs at 30 % has a size that explodes**, the 35 finished ones too. At 20 % it is 18 and 23 of 25, at 10 % 9 and 17 of 25. In HS it happens in 2 and 5 of 15 runs at 30 % and never below. In HOM and HM never with a flip.
- So "collapsed" means that the numbers became infinite. It does not separate healthy runs from broken ones: the finished HSM runs at 30 % are at 2.3 to 4.7 % macro-F1 in rounds 65-96.

## H2. Which size first, and does it spread?

**Answer.** The size changes with the seed, not with the method or the dataset: Large in seeds 42, 509 and 701, Small in seed 211. All three sizes grow, but this is no sign of spreading.

| Seed | Dataset | Method | Stop | First (limit 10) | Limit 5 | Limit 30 | All sizes, from round | Growth in the last round: Small / Medium / Large | Macro-F1 in the last round | Stop message |
|---|---|---|---|---|---|---|---|---|---|---|
| 42 | CIFAR-10 | DC-FL | 97 | Small and Large | Small and Large | Large | Small 30, Large 30, Medium 93 | 1.1e4 / 12.1 / 1.7e7 | 1.8 / 1.8 / 1.8 | non-finite model state |
| 42 | Fashion-MNIST | DC-FL | 90 | Large | Large | Large | Large 21, Medium 25, Small 29 | 3.7e4 / 4.2e4 / 2.9e7 | 1.8 / 2.2 / 3.4 | non-finite model state |
| 42 | CIFAR-10 | FedDF | 86 | Large | Large | Large | Large 26, Small 33, Medium 73 | 1.3e5 / 15.9 / 3.7e5 | 1.8 / 4.4 / 1.8 | non-finite model state |
| 42 | Fashion-MNIST | FedDF | 77 | Large | Large | Large | Large 21, Small 25, Medium 30 | 7.9e4 / 6.9e3 / 2.1e7 | 1.8 / 6.2 / 1.8 | non-finite model state |
| 42 | Fashion-MNIST | HeteroFL | 91 | Large | Large | Large | Large 22, Medium 29, Small 31 | 3.4e7 / 5.1e7 / 3.7e11 | 1.8 / 1.8 / 1.8 | Nonfinite predictions |
| 211 | Fashion-MNIST | ClusterFedAvg | 90 | Small | Small | Small | Small 16, Medium 34, Large 48 | 6.6e9 / 3.6e3 / 165.6 | 1.8 / 3.4 / 1.8 | Nonfinite loss |
| 211 | CIFAR-10 | DC-FL | 75 | Small | Small | Small | Small 21, Medium 50, Large 72 | 2.8e6 / 45.9 / 11.6 | 1.8 / 1.8 / 1.8 | non-finite model state |
| 211 | Fashion-MNIST | DC-FL | 76 | Small | Small | Small | Small 18, Medium 45, Large 48 | 1.3e7 / 616.4 / 54.1 | 2.0 / 2.5 / 1.8 | non-finite model state |
| 211 | CIFAR-10 | FedDF | 83 | Small | Small | Small | Small 20, Medium 52, Large 66 | 1.4e7 / 87.5 / 39.7 | 1.8 / 6.0 / 1.8 | non-finite model state |
| 211 | Fashion-MNIST | FedDF | 75 | Small | Small | Small | Small 17, Medium 33, Large 44 | 9.7e6 / 1.3e4 / 55.3 | 1.8 / 8.3 / 6.3 | non-finite model state |
| 509 | CIFAR-10 | FedDF | 84 | Large | Large | Large | Large 42, Medium 47, Small 49 | 109.7 / 1.4e3 / 2.5e3 | 1.8 / 1.8 / 1.8 | non-finite model state |
| 509 | Fashion-MNIST | FedDF | 97 | Large | Large | Large | Large 32, Medium 39, Small 43 | 7.0e3 / 1.4e3 / 6.7e5 | 2.1 / 1.8 / 1.8 | non-finite model state |
| 701 | Fashion-MNIST | DC-FL | 93 | Large | Large | Large | Large 31, Small 36, Medium 38 | 3.5e3 / 2.0e3 / 1.5e6 | 2.1 / 3.8 / 1.8 | non-finite model state |
| 701 | CIFAR-10 | FedDF | 85 | Large | Large | Large | Large 26, Small 30, Medium 59 | 2.0e4 / 37.8 / 1.5e6 | 1.8 / 2.7 / 1.8 | non-finite model state |
| 701 | Fashion-MNIST | FedDF | 85 | Large | Large | Large | Large 25, Small 32, Medium 40 | 2.4e3 / 40.6 / 7.9e6 | 1.8 / 1.8 / 1.8 | non-finite model state |

- With limits 5 and 30 the first size is the same, except for DC-FL in seed 42 on CIFAR-10: Small and Large tie at 5 and 10, Large is first at 30.

| Sign flip 30 %, HSM, separate models | Dataset | One size above 10 | Two | All three | Rounds from the first to the second size, per run |
|---|---|---:|---:|---:|---:|
| ClusterFedAvg | CIFAR-10 | 0 | 0 | 5 | 5 29 34 7 6 |
| ClusterFedAvg | Fashion-MNIST | 0 | 0 | 5 | 5 18 13 3 7 |
| FedDF | CIFAR-10 | 0 | 0 | 5 | 7 32 27 5 4 |
| FedDF | Fashion-MNIST | 0 | 0 | 5 | 4 16 3 7 7 |
| DC-FL | CIFAR-10 | 0 | 1 | 4 | 0 29 42 7 4 |
| DC-FL | Fashion-MNIST | 0 | 0 | 5 | 4 27 3 5 5 |

- **No sign of spreading between separate models.** With ClusterFedAvg the sizes never exchange anything, and all three explode in all ten runs. With FedDF and DC-FL the second size follows after about the same number of rounds. HeteroFL has one collapsed run, where Medium and Small follow Large within 7 and 9 rounds. One run cannot show more.

## H3. The prediction, exactly as written

```json
{
  "id": "IMG-COLLAPSE-PREDICTION-v1",
  "written": "2026-12-24",
  "status": "EXPLORATORY_PREDICTION. Written before any run of image seeds 509 and 701 had started (status of 24 December 10:37: 0 of 288 for both).",
  "origin": "In all eight collapsed ToN-IoT runs where the first exploding size could be identified, that size group had a class almost entirely held by attackers (95 percent or more, at least 4,500 rows). The measure below was formulated after seeing those runs.",
  "measure": "Net push of a class in a group = (rows held by attackers - rows held by honest clients) / all rows of the group, in percent. The value of a group is its largest class.",
  "largest_net_push_at_30_percent": {
    "42": {"small": 12.7, "medium": 5.4, "large": 9.7, "all_30": 5.4},
    "211": {"small": 11.9, "medium": 5.3, "large": 6.7, "all_30": 1.4},
    "307": {"small": 4.3, "medium": 4.6, "large": 3.4, "all_30": 0.5},
    "509": {"small": 5.4, "medium": 6.3, "large": 8.1, "all_30": 0.0},
    "701": {"small": 6.4, "medium": 4.2, "large": 9.5, "all_30": 4.2}
  },
  "same_for_both_datasets": "CIFAR-10 and Fashion-MNIST use the same seeds, class balance and allocation rule, so the values are equal up to rounding.",
  "computation": "The registered allocation rule with balanced labels. A few residual rows (at most 15 per seed) depend on the row order; client-class counts then change by at most 2.",
  "known_before": "Seeds 42 and 211 had collapses under sign flip in HSM. Seed 307 was running; no collapse had been listed for it, so its prediction is not blind.",
  "predictions_sign_flip_30_HSM": {
    "701": "At least one of the ten runs (five methods, two datasets) collapses. Where sizes are separate models, Large explodes first.",
    "307": "No run collapses.",
    "509": "Open. Its largest value (8.1) ranks between seed 701 (9.5) and seed 307 (4.6). If a run collapses, Large explodes first.",
    "HS": "No same-size FedAvg run collapses in any seed."
  },
  "what_would_refute_it": "A collapse in seed 307, no collapse in seed 701, or another size exploding first."
}
```

The file was committed on 24 December at 11:02 (a25588d). One minute later (9f65407) only the sentence for seed 509 was reworded ("lies between the groups that collapsed and those that did not" became "ranks between seed 701 and seed 307"). It has not changed since.

**Net push computed again from the real rows** (CIFAR-10 / Fashion-MNIST) next to the values in the file:

| Seed | Small | Medium | Large | All 30 clients | Written on 24 December | Class of the largest value: CIFAR-10 / Fashion-MNIST, attackers' part |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 12.7 / 12.7 | 5.4 / 5.4 | 9.7 / 9.6 | 5.4 / 5.4 | 12.7, 5.4, 9.7, 5.4 | Small: dog / Sandal, 90 % |
| 211 | 11.9 / 11.9 | 5.3 / 5.3 | 6.7 / 6.7 | 1.4 / 1.4 | 11.9, 5.3, 6.7, 1.4 | Small: deer / Coat, 99 % |
| 307 | 4.3 / 4.3 | 4.6 / 4.6 | 3.3 / 3.4 | 0.5 / 0.5 | 4.3, 4.6, 3.4, 0.5 | Medium: automobile / Trouser, 88 % |
| 509 | 5.4 / 5.4 | 6.3 / 6.3 | 8.1 / 8.1 | -0.0 / -0.0 | 5.4, 6.3, 8.1, 0.0 | Large: deer / Coat, 99 % |
| 701 | 6.4 / 6.4 | 4.2 / 4.2 | 9.5 / 9.5 | 4.2 / 4.2 | 6.4, 4.2, 9.5, 4.2 | Large: horse / Sneaker, 96 % |

All values agree with the file to 0.1.

**What happened:**

| Seed | Largest net push, group | Collapsed of ten runs | First size in the collapsed runs | Largest group explodes first? | "Large always first"? |
|---|---|---:|---:|---:|---:|
| 42 | 12.7, Small | 5 | Small And Large 1, Large 4 | no | no |
| 211 | 11.9, Small | 5 | Small 5 | yes | no |
| 307 | 4.6, Medium | 0 | - | - | - |
| 509 | 8.1, Large | 2 | Large 2 | yes | yes |
| 701 | 9.5, Large | 3 | Large 3 | yes | yes |

**Which statements were a real test?**

| Statement | Known when written? | Result | Real test? |
|---|---|---|---|
| Seeds 42 and 211 | Collapses known. The file predicts nothing for them | 5 of 10 each | **No** |
| Seed 307: none collapses | Was running, no collapse listed | 0 of 10 | **No**, the file says "not blind" |
| Seed 509: open; if any, Large first | Not started | 2 of 10, Large first in both | **Whether: no**, nothing was predicted. **Which size: yes** |
| Seed 701: at least one | Not started | 3 of 10 | **Blind, but easy**, see below |
| Seed 701: Large first | Not started | Large first in all three | **Blind, but not independent**, see below |
| HS: none | 12 of the 30 runs not started (509, 701) | 0 of 30 | **For 12 runs** |

- **Nothing happened that the file names as a refutation.**
- **What does not fit: seed 42.** Small has the largest net push (12.7, Large 9.7), but Large explodes first in four of five runs and ties with Small in one. The measure points to seeds in danger, not always to the size.
- **The order of the seeds fits.** Largest net push 12.7, 11.9, 9.5, 8.1 and 4.6 (seeds 42, 211, 701, 509, 307), collapsed runs 5, 5, 3, 2 and 0. Only the places of 701 and 509 were blind.
- **Seeds, not runs.** The runs of one seed share clients, data and attackers. Three runs of seed 701 are one test, and so are the two of seed 509.
- **A simpler rule did equally well.** "Large always explodes first" is right in seeds 42, 509 and 701 and wrong in 211. The net push is right in 211, 509 and 701 and wrong in 42. In the two blind seeds both rules say Large, so the blind seeds cannot tell them apart. Two hits by luck: 1 in 9.
- **Seed 701 was no independent test (new, see the limits).** On ToN-IoT Large had already exploded first in seed 701, and the images use nearly the same split of the clients. The prediction for 701 says in effect "as on ToN-IoT". Seeds 42 (Large) and 211 (Small) also break in the same size as on ToN-IoT.

**So what is left:** one blind and independent hit on the size (seed 509, luck 1 in 3). That is weak evidence.

**A wider check of the measure.** Net push of all 15 groups against the growth of their ClusterFedAvg model. This uses the runs that did not collapse too:

| Net push of the 15 groups against the growth of their ClusterFedAvg model | Dataset | Round | Rank correlation, 15 groups | Largest push = largest growth, seeds of 5 | Large has the largest growth | Groups above 10 among the three largest pushes | among the other 12 |
|---|---|---:|---:|---:|---:|---:|---:|
| Sign flip 30 % | CIFAR-10 | 96 | +0.80 | 3 | 3 | 3 of 3 | 12 of 12 |
| Sign flip 30 % | Fashion-MNIST | 89 | +0.76 | 3 | 3 | 3 of 3 | 12 of 12 |
| Sign flip 20 % | CIFAR-10 | 96 | +0.96 | 5 | 3 | 3 of 3 | 4 of 12 |
| Sign flip 20 % | Fashion-MNIST | 96 | +0.88 | 5 | 3 | 3 of 3 | 7 of 12 |
| Sign flip 10 % | CIFAR-10 | 96 | +0.84 | 4 | 4 | 2 of 3 | 2 of 12 |
| Sign flip 10 % | Fashion-MNIST | 96 | +0.75 | 4 | 4 | 3 of 3 | 3 of 12 |

- The more the attackers' rows of a class exceed the honest rows in a group, the more its model grows (rank correlation +0.75 to +0.96). At 20 % the largest push names the size that grows most in 5 of 5 seeds on both datasets, "Large always" in 3. At 30 % both are right in 3 of 5.
- The 15 groups are the same on both datasets, measured twice.

| CIFAR-10, sign flip 30 %, round 96: net push, growth | Small | Medium | Large |
|---|---:|---:|---:|
| 42 | 12.7, 4.8e4 | 5.4, 32.8 | 9.7, 2.3e6 |
| 211 | 11.9, 9.2e10 | 5.3, 454.0 | 6.7, 200.2 |
| 307 | 4.3, 1.6e3 | 4.6, 49.3 | 3.3, 24.2 |
| 509 | 5.4, 423.1 | 6.3, 6.8e3 | 8.1, 1.5e4 |
| 701 | 6.4, 3.2e4 | 4.2, 286.5 | 9.5, 5.3e8 |

| Fashion-MNIST, sign flip 30 %, round 89: net push, growth | Small | Medium | Large |
|---|---:|---:|---:|
| 42 | 12.7, 1.1e6 | 5.4, 6.8e4 | 9.6, 5.8e7 |
| 211 | 11.9, 6.6e9 | 5.3, 3.6e3 | 6.7, 165.6 |
| 307 | 4.3, 4.2e3 | 4.6, 2.1e3 | 3.4, 881.1 |
| 509 | 5.4, 1.2e4 | 6.3, 1.9e4 | 8.1, 1.8e6 |
| 701 | 6.4, 4.3e3 | 4.2, 1.5e3 | 9.5, 3.1e8 |

## The splits of all four datasets come from the same draws (new limit)

| Same random draws? Who holds each class, by class position | Clients with the same size and attacker level, of 150 | Seed 42 | Seed 211 | Seed 307 | Seed 509 | Seed 701 | Different seeds (yardstick) |
|---|---:|---:|---:|---:|---:|---:|---:|
| CIFAR-10, Fashion-MNIST | 150 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.02 |
| CIFAR-10, ToN-IoT | 150 | 0.91 | 0.91 | 0.91 | 0.92 | 0.90 | 0.02 |
| CIFAR-10, 5G-NIDD | 150 | 0.53 | 0.58 | 0.67 | 0.50 | 0.60 | 0.00 |
| Fashion-MNIST, ToN-IoT | 150 | 0.91 | 0.91 | 0.91 | 0.92 | 0.90 | 0.02 |
| Fashion-MNIST, 5G-NIDD | 150 | 0.53 | 0.58 | 0.67 | 0.50 | 0.60 | 0.00 |
| ToN-IoT, 5G-NIDD | 150 | 0.59 | 0.65 | 0.68 | 0.50 | 0.65 | 0.00 |

- In every seed all 30 clients have the same model size and the same attacker level on **all four** datasets. Who holds which class (by class position) is nearly the same on ToN-IoT and the images (0.90 to 0.92) and similar on 5G-NIDD (0.50 to 0.68). With different seeds it is 0.
- **Meaning:** a result with non-IID data that appears "on all four datasets" comes from the same five splits, not from four independent sets of splits. The comparisons inside a seed stay valid. No number changes.
- The largest net push of each group (Small / Medium / Large) is similar too:

| Largest net push at 30 % of each group: Small / Medium / Large | CIFAR-10 | Fashion-MNIST | ToN-IoT | 5G-NIDD |
|---|---:|---:|---:|---:|
| 42 | 12.7 / 5.4 / 9.7 | 12.7 / 5.4 / 9.6 | 7.6 / 3.2 / 12.8 | 7.6 / 4.8 / 6.1 |
| 211 | 11.9 / 5.3 / 6.7 | 11.9 / 5.3 / 6.7 | 12.0 / 6.4 / 6.4 | 17.5 / 1.6 / 11.9 |
| 307 | 4.3 / 4.6 / 3.3 | 4.3 / 4.6 / 3.4 | 4.1 / 6.9 / 3.1 | -0.1 / 2.7 / -0.0 |
| 509 | 5.4 / 6.3 / 8.1 | 5.4 / 6.3 / 8.1 | 6.3 / 3.3 / 8.1 | -0.1 / 0.5 / 4.8 |
| 701 | 6.4 / 4.2 / 9.5 | 6.4 / 4.2 / 9.5 | 7.5 / 2.9 / 9.4 | 3.9 / 1.6 / 7.2 |

## H4. Low and high values

**Answer.** They change nothing. All values are near the bottom, so low and high lie at most 2.5 points apart for the mean damage of a method and 3.6 for a single size, and no contrast changes its sign.

Registered: low = the last score carried forward, high = macro-F1 zero. First line of a cell: low to high with interval. Second and third line: the five seeds with low and with high.

| Sign flip 30 %, HSM | Dataset | Rounds | Finished runs only: damage, macro-F1 | Damage, low to high | In % of the clean score, low to high | Macro-F1, low to high |
|---|---|---|---|---|---|---|
| HeteroFL | Fashion-MNIST | 65-96 | +65.2, **3.5** (n = 4) | **+66.3** [60.5, 72.0] strong to **+66.3** [60.5, 72.2] strong<br>+70.4 +66.5 +63.2 +71.1 +60.2<br>+70.7 +66.5 +63.2 +71.1 +60.2 | **+95.3** [92.5, 98.1] strong to **+95.4** [92.5, 98.3] strong | **3.3** to **3.2** |
| HeteroFL | Fashion-MNIST | 161-192 | +56.5, **14.0** (n = 4) | **+60.0** [48.3, 71.8] strong to **+60.4** [47.8, 73.0] strong<br>+73.9 +47.6 +57.4 +61.9 +59.3<br>+75.7 +47.6 +57.4 +61.9 +59.3 | **+83.6** [71.3, 95.8] strong to **+84.1** [70.7, 97.4] strong | **11.6** to **11.2** |
| ClusterFedAvg | Fashion-MNIST | 65-96 | +63.7, **3.3** (n = 4) | **+64.4** [56.2, 72.6] strong to **+64.5** [56.3, 72.8] strong<br>+70.5 +67.5 +55.6 +69.3 +59.3<br>+70.5 +68.0 +55.6 +69.3 +59.3 | **+95.1** [93.1, 97.0] strong to **+95.2** [93.2, 97.2] strong | **3.3** to **3.2** |
| ClusterFedAvg | Fashion-MNIST | 161-192 | +66.1, **4.1** (n = 4) | **+66.4** [61.9, 70.9] strong to **+66.9** [62.0, 71.8] strong<br>+69.1 +67.6 +61.1 +69.9 +64.4<br>+69.1 +69.9 +61.1 +69.9 +64.4 | **+94.8** [92.1, 97.6] strong to **+95.5** [91.5, 99.5] strong | **3.7** to **3.3** |
| FedDF | CIFAR-10 | 65-96 | +38.4, **2.3** (n = 1) | **+40.0** [36.9, 43.0] strong to **+40.7** [37.5, 43.9] strong<br>+44.2 +38.7 +38.4 +38.6 +40.0<br>+45.1 +40.1 +38.4 +39.3 +40.8 | **+94.4** [93.6, 95.2] strong to **+96.2** [94.7, 97.7] strong | **2.3** to **1.6** |
| FedDF | CIFAR-10 | 161-192 | +38.1, **2.4** (n = 1) | **+41.3** [37.5, 45.0] strong to **+43.2** [38.6, 47.9] strong<br>+45.9 +39.2 +38.1 +41.7 +41.4<br>+48.6 +42.4 +38.1 +43.6 +43.6 | **+94.4** [92.9, 95.9] strong to **+98.8** [95.5, 102.1] strong | **2.5** to **0.5** |
| FedDF | Fashion-MNIST | 65-96 | +74.8, **3.7** (n = 2) | **+75.8** [72.6, 79.1] strong to **+77.1** [72.4, 81.9] strong<br>+78.3 +77.6 +72.5 +77.2 +73.5<br>+80.4 +81.4 +72.5 +77.2 +74.2 | **+95.6** [93.3, 97.8] strong to **+97.2** [94.4, 99.9] strong | **3.5** to **2.2** |
| FedDF | Fashion-MNIST | 161-192 | +75.5, **2.3** (n = 1) | **+76.4** [71.3, 81.5] strong to **+78.9** [74.3, 83.5] strong<br>+80.5 +70.4 +75.5 +79.9 +75.5<br>+83.8 +75.9 +75.5 +81.9 +77.3 | **+96.3** [93.7, 98.8] strong to **+99.4** [97.8, 101.0] strong | **3.0** to **0.5** |
| DC-FL | CIFAR-10 | 65-96 | +37.0, **2.3** (n = 4) | **+36.7** [32.7, 40.8] strong to **+37.0** [33.1, 40.9] strong<br>+39.4 +35.7 +34.9 +40.7 +33.0<br>+39.4 +37.0 +34.9 +40.7 +33.0 | **+94.2** [93.6, 94.8] strong to **+94.9** [92.6, 97.2] strong | **2.2** to **2.0** |
| DC-FL | CIFAR-10 | 161-192 | +45.1, **2.2** (n = 3) | **+44.8** [42.1, 47.6] strong to **+45.6** [42.7, 48.4] strong<br>+42.0 +47.0 +43.4 +47.0 +44.7<br>+43.8 +48.8 +43.4 +47.0 +44.7 | **+95.6** [95.1, 96.1] strong to **+97.2** [94.0, 100.4] strong | **2.0** to **1.3** |
| DC-FL | Fashion-MNIST | 65-96 | +71.0, **3.6** (n = 2) | **+71.2** [68.2, 74.2] strong to **+71.6** [68.2, 75.0] strong<br>+73.4 +73.1 +70.4 +71.7 +67.4<br>+73.9 +74.4 +70.4 +71.7 +67.8 | **+95.7** [94.4, 97.1] strong to **+96.3** [94.4, 98.3] strong | **3.2** to **2.7** |
| DC-FL | Fashion-MNIST | 161-192 | +78.9, **3.2** (n = 2) | **+80.5** [77.7, 83.2] strong to **+81.9** [77.9, 85.9] strong<br>+82.3 +81.8 +76.7 +81.1 +80.4<br>+84.7 +83.9 +76.7 +81.1 +83.0 | **+96.7** [95.2, 98.3] strong to **+98.4** [95.5, 101.4] strong | **2.7** to **1.3** |

| Sign flip 30 %, HSM | Dataset | Rounds | Small | Medium | Large |
|---|---|---|---|---|---|
| HeteroFL | Fashion-MNIST | 65-96 | **+59.5** [51.5, 67.5] strong to **+59.5** [51.4, 67.6] strong | **+70.6** [63.6, 77.6] strong to **+70.7** [63.7, 77.7] strong | **+68.8** [59.7, 77.8] strong to **+68.8** [59.7, 78.0] strong |
| HeteroFL | Fashion-MNIST | 161-192 | **+63.9** [58.2, 69.5] strong to **+64.2** [57.9, 70.5] strong | **+63.9** [40.9, 86.9] strong to **+64.3** [40.9, 87.6] strong | **+52.3** [30.2, 74.4] strong to **+52.7** [29.8, 75.6] strong |
| ClusterFedAvg | Fashion-MNIST | 65-96 | **+59.4** [49.1, 69.6] strong to **+59.5** [49.2, 69.7] strong | **+67.8** [56.9, 78.7] strong to **+68.0** [57.0, 79.0] strong | **+66.1** [53.4, 78.8] strong to **+66.2** [53.5, 78.9] strong |
| ClusterFedAvg | Fashion-MNIST | 161-192 | **+67.3** [61.1, 73.5] strong to **+67.7** [61.7, 73.7] strong | **+63.6** [54.6, 72.6] strong to **+64.3** [55.3, 73.3] strong | **+68.3** [57.2, 79.4] strong to **+68.7** [57.1, 80.3] strong |
| FedDF | CIFAR-10 | 65-96 | **+34.6** [31.0, 38.3] strong to **+35.2** [31.3, 39.0] strong | **+40.0** [34.1, 45.9] strong to **+41.2** [34.3, 48.1] strong | **+45.2** [38.1, 52.4] strong to **+45.8** [38.9, 52.8] strong |
| FedDF | CIFAR-10 | 161-192 | **+39.9** [35.6, 44.3] strong to **+41.4** [36.6, 46.1] strong | **+40.5** [37.9, 43.2] strong to **+43.5** [39.0, 48.1] strong | **+43.3** [38.2, 48.5] strong to **+44.8** [39.0, 50.6] strong |
| FedDF | Fashion-MNIST | 65-96 | **+75.3** [71.5, 79.0] strong to **+75.9** [71.6, 80.2] strong | **+75.4** [71.8, 79.1] strong to **+77.5** [72.0, 83.0] strong | **+76.8** [72.9, 80.8] strong to **+78.1** [72.9, 83.2] strong |
| FedDF | Fashion-MNIST | 161-192 | **+76.6** [72.6, 80.7] strong to **+78.2** [73.8, 82.5] strong | **+75.5** [69.7, 81.4] strong to **+79.1** [74.5, 83.8] strong | **+77.0** [70.9, 83.1] strong to **+79.3** [74.4, 84.3] strong |
| DC-FL | CIFAR-10 | 65-96 | **+34.5** [28.6, 40.3] strong to **+34.7** [28.7, 40.7] strong | **+37.0** [29.9, 44.0] strong to **+37.2** [29.7, 44.8] strong | **+38.8** [30.0, 47.6] strong to **+39.1** [30.8, 47.3] strong |
| DC-FL | CIFAR-10 | 161-192 | **+42.8** [41.0, 44.6] strong to **+43.5** [41.3, 45.7] strong | **+46.1** [36.4, 55.7] strong to **+46.8** [36.7, 56.9] strong | **+45.6** [39.9, 51.3] strong to **+46.3** [41.4, 51.3] strong |
| DC-FL | Fashion-MNIST | 65-96 | **+70.8** [65.9, 75.6] strong to **+71.2** [66.0, 76.3] strong | **+71.4** [69.6, 73.3] strong to **+71.9** [69.4, 74.4] strong | **+71.4** [68.4, 74.3] strong to **+71.8** [68.4, 75.1] strong |
| DC-FL | Fashion-MNIST | 161-192 | **+79.7** [76.7, 82.7] strong to **+80.9** [77.0, 84.8] strong | **+80.8** [78.6, 82.9] strong to **+82.5** [79.1, 85.8] strong | **+80.9** [77.1, 84.7] strong to **+82.3** [77.2, 87.4] strong |

| Contrast, sign flip 30 % | Dataset | Rounds | Points, smallest to largest | In % of the clean score, smallest to largest | Claim on both scales, either way? |
|---|---|---|---|---|---|
| HSM HeteroFL - HS (H1) | Fashion-MNIST | 65-96 | -2.0 [-11.2, 7.3] to -1.9 [-11.1, 7.3]<br>-6.8 +1.3 -5.1 +9.6 -8.7<br>-6.4 +1.3 -5.1 +9.6 -8.7 | +9.5 [-0.1, 19.0] to **+9.6** [0.2, 19.0] weak | no |
| HSM HeteroFL - HS (H1) | Fashion-MNIST | 161-192 | +19.7 [-10.0, 49.4] to +20.1 [-9.3, 49.5]<br>+7.8 +32.0 +16.8 +52.5 -10.5<br>+9.6 +32.0 +16.8 +52.5 -10.5 | **+36.5** [2.0, 71.1] weak to **+37.0** [2.8, 71.2] weak | no |
| HSM ClusterFedAvg - HS (H1, separation) | Fashion-MNIST | 65-96 | -3.8 [-14.4, 6.8] to -3.7 [-14.4, 7.0]<br>-6.7 +2.3 -12.7 +7.8 -9.6<br>-6.7 +2.8 -12.7 +7.8 -9.6 | +9.2 [-0.5, 18.9] to +9.4 [-0.5, 19.3] | no |
| HSM ClusterFedAvg - HS (H1, separation) | Fashion-MNIST | 161-192 | +26.1 [-10.1, 62.4] to +26.6 [-10.3, 63.5]<br>+2.9 +52.0 +20.6 +60.6 -5.4<br>+2.9 +54.3 +20.6 +60.6 -5.4 | **+47.8** [6.6, 89.0] weak to **+48.5** [6.3, 90.7] weak | no |
| HSM HeteroFL - ClusterFedAvg | Fashion-MNIST | 65-96 | +1.7 [-2.6, 6.1] to +1.9 [-2.2, 6.0]<br>-0.1 -1.5 +7.6 +1.8 +0.9<br>+0.2 -1.0 +7.6 +1.8 +0.9 | +0.1 [-1.6, 1.8] to +0.4 [-1.0, 1.8] | no |
| HSM HeteroFL - ClusterFedAvg | Fashion-MNIST | 161-192 | -6.9 [-19.1, 5.4] to -6.0 [-17.9, 5.8]<br>+4.9 -22.3 -3.7 -8.1 -5.1<br>+6.7 -19.9 -3.7 -8.1 -5.1 | -11.9 [-28.1, 4.2] to -10.8 [-26.6, 5.1] | no |
| HSM FedRolex - ClusterFedAvg | Fashion-MNIST | 65-96 | **-16.1** [-21.2, -10.9] strong to **-16.0** [-21.0, -11.0] strong<br>-18.1 -19.8 -9.0 -17.0 -16.5<br>-18.1 -19.3 -9.0 -17.0 -16.5 | **-4.4** [-6.4, -2.4] strong to **-4.2** [-6.0, -2.5] strong | yes, less |
| HSM FedRolex - ClusterFedAvg | Fashion-MNIST | 161-192 | **-14.3** [-18.8, -9.8] strong to **-13.8** [-17.6, -10.0] strong<br>-9.9 -18.3 -15.1 -11.4 -16.9<br>-9.9 -16.0 -15.1 -11.4 -16.9 | -7.7 [-19.6, 4.2] to -7.0 [-17.8, 3.8] | no |
| HSM FedDF - ClusterFedAvg (H2) | CIFAR-10 | 65-96 | **+7.0** [2.7, 11.3] strong to **+7.8** [3.6, 12.0] strong<br>+9.7 +3.6 +7.0 +3.6 +11.1<br>+10.6 +5.0 +7.0 +4.3 +11.9 | +1.2 [-0.4, 2.8] to **+3.0** [1.4, 4.5] strong | no |
| HSM FedDF - ClusterFedAvg (H2) | CIFAR-10 | 161-192 | -2.6 [-8.2, 2.9] to -0.7 [-6.2, 4.9]<br>-1.3 -8.8 -4.3 -2.3 +3.5<br>+1.3 -5.5 -4.3 -0.4 +5.7 | +0.2 [-2.6, 2.9] to **+4.6** [2.4, 6.8] strong | no |
| HSM FedDF - ClusterFedAvg (H2) | Fashion-MNIST | 65-96 | **+11.3** [6.2, 16.4] strong to **+12.7** [8.1, 17.3] strong<br>+7.9 +9.6 +16.9 +7.9 +14.2<br>+9.9 +13.9 +16.9 +7.9 +14.9 | +0.4 [-1.6, 2.4] to **+2.1** [0.7, 3.5] strong | no |
| HSM FedDF - ClusterFedAvg (H2) | Fashion-MNIST | 161-192 | **+9.5** [2.9, 16.0] weak to **+12.5** [9.3, 15.6] strong<br>+11.5 +0.5 +14.4 +10.0 +11.0<br>+14.7 +8.3 +14.4 +11.9 +12.9 | +0.7 [-5.1, 6.6] to **+4.6** [0.9, 8.3] weak | no |
| HSM DC-FL - ClusterFedAvg (H2) | CIFAR-10 | 65-96 | **+3.8** [1.4, 6.2] strong to **+4.1** [2.2, 5.9] strong<br>+5.0 +0.6 +3.6 +5.7 +4.1<br>+5.0 +1.9 +3.6 +5.7 +4.1 | **+1.0** [0.3, 1.6] strong to **+1.7** [0.3, 3.0] weak | yes, more |
| HSM DC-FL - ClusterFedAvg (H2) | CIFAR-10 | 161-192 | +0.9 [-4.7, 6.5] to +1.7 [-3.0, 6.3]<br>-5.3 -1.0 +1.0 +3.0 +6.8<br>-3.5 +0.8 +1.0 +3.0 +6.8 | +1.4 [-0.5, 3.2] to **+3.0** [0.8, 5.2] weak | no |
| HSM DC-FL - ClusterFedAvg (H2) | Fashion-MNIST | 65-96 | **+6.6** [0.3, 12.9] weak to **+7.2** [1.1, 13.3] weak<br>+2.9 +5.0 +14.8 +2.4 +8.1<br>+3.4 +6.9 +14.8 +2.4 +8.4 | +0.5 [-0.2, 1.3] to +1.3 [-0.1, 2.7] | no |
| HSM DC-FL - ClusterFedAvg (H2) | Fashion-MNIST | 161-192 | **+13.6** [10.9, 16.2] strong to **+15.5** [12.1, 18.8] strong<br>+13.2 +11.9 +15.5 +11.2 +16.0<br>+15.7 +16.4 +15.5 +11.2 +18.6 | +1.2 [-3.2, 5.6] to +3.6 [-1.0, 8.2] | no |
| both kinds together, HeteroFL (C4) | Fashion-MNIST | 65-96 | -3.7 [-13.1, 5.7] to -3.6 [-12.9, 5.7]<br>-8.6 -0.2 -6.6 +7.9 -10.8<br>-8.3 -0.2 -6.6 +7.9 -10.8 | +7.6 [-2.2, 17.3] to +7.7 [-2.0, 17.3] | no |
| both kinds together, HeteroFL (C4) | Fashion-MNIST | 161-192 | +19.4 [-10.3, 49.1] to +19.8 [-9.6, 49.2]<br>+7.7 +31.4 +16.6 +52.4 -10.8<br>+9.5 +31.4 +16.6 +52.4 -10.8 | **+36.2** [1.7, 70.8] weak to **+36.7** [2.5, 70.9] weak | no |
| both kinds together, ClusterFedAvg (C4) | Fashion-MNIST | 65-96 | -5.3 [-16.0, 5.4] to -5.2 [-16.0, 5.6]<br>-8.0 +0.8 -14.2 +6.3 -11.4<br>-8.0 +1.4 -14.2 +6.3 -11.4 | +7.6 [-2.2, 17.4] to +7.7 [-2.3, 17.7] | no |
| both kinds together, ClusterFedAvg (C4) | Fashion-MNIST | 161-192 | +26.2 [-9.9, 62.3] to +26.7 [-10.1, 63.5]<br>+3.0 +52.0 +20.9 +60.3 -5.2<br>+3.0 +54.4 +20.9 +60.3 -5.2 | **+47.9** [6.8, 88.9] weak to **+48.5** [6.5, 90.6] weak | no |

| Other averages, sign flip 30 % | Dataset | Method in HSM | Finished runs only | Smallest | Largest |
|---|---|---|---|---|---|
| Small minus Large (F1) | Fashion-MNIST | HeteroFL | finished seeds: -9.1, -14.9, -8.4, -5.9 | **-9.4** [-13.5, -5.2] strong<br>-8.6 -9.1 -14.9 -8.4 -5.9 | **-9.2** [-13.4, -5.0] strong<br>-7.9 -9.1 -14.9 -8.4 -5.9 |
| Growth, rounds 65-96 minus 1-32 (G1) | Fashion-MNIST | HeteroFL | finished seeds: +30.2, +32.1, +31.1, +25.3 | **+30.4** [26.6, 34.2] strong<br>+33.3 +30.2 +32.1 +31.1 +25.3 | **+30.4** [26.5, 34.4] strong<br>+33.6 +30.2 +32.1 +31.1 +25.3 |
| Runs with 10 points or more left (G2) | Fashion-MNIST | HeteroFL | 4 of 4 | 5 of 5 | 5 of 5 |
| Small minus Large (F1) | Fashion-MNIST | ClusterFedAvg | finished seeds: -6.0, -20.2, -7.2, +7.4 | -6.8 [-19.0, 5.4]<br>-6.0 -8.1 -20.2 -7.2 +7.4 | -6.7 [-18.8, 5.5]<br>-6.0 -7.3 -20.2 -7.2 +7.4 |
| Growth, rounds 65-96 minus 1-32 (G1) | Fashion-MNIST | ClusterFedAvg | finished seeds: +26.9, +23.8, +31.0, +31.0 | **+28.4** [24.6, 32.2] strong<br>+26.9 +29.4 +23.8 +31.0 +31.0 | **+28.5** [24.7, 32.4] strong<br>+26.9 +29.9 +23.8 +31.0 +31.0 |
| Runs with 10 points or more left (G2) | Fashion-MNIST | ClusterFedAvg | 4 of 4 | 5 of 5 | 5 of 5 |
| Small minus Large (F1) | CIFAR-10 | FedDF | finished seeds: -16.7 | **-11.2** [-18.7, -3.7] strong<br>-17.5 -10.9 -16.7 -7.7 -3.1 | **-10.1** [-18.1, -2.1] weak<br>-16.2 -9.3 -16.7 -6.2 -1.8 |
| Growth, rounds 65-96 minus 1-32 (G1) | CIFAR-10 | FedDF | finished seeds: +24.3 | **+24.5** [22.1, 26.8] strong<br>+24.7 +25.4 +24.3 +21.4 +26.6 | **+25.3** [22.7, 27.8] strong<br>+25.6 +26.8 +24.3 +22.2 +27.4 |
| Runs with 10 points or more left (G2) | CIFAR-10 | FedDF | 1 of 1 | 5 of 5 | 5 of 5 |
| Small minus Large (F1) | Fashion-MNIST | FedDF | finished seeds: +1.1, -4.3 | -2.8 [-5.6, 0.0]<br>-3.0 -4.3 +1.1 -4.3 -3.6 | -1.0 [-3.9, 2.0]<br>-0.7 +1.3 +1.1 -4.3 -2.2 |
| Growth, rounds 65-96 minus 1-32 (G1) | Fashion-MNIST | FedDF | finished seeds: +20.3, +23.2 | **+21.9** [20.1, 23.6] strong<br>+20.5 +22.3 +20.3 +23.2 +23.1 | **+23.2** [20.6, 25.8] strong<br>+22.5 +26.1 +20.3 +23.2 +23.8 |
| Runs with 10 points or more left (G2) | Fashion-MNIST | FedDF | 1 of 1 | 5 of 5 | 5 of 5 |
| Small minus Large (F1) | CIFAR-10 | DC-FL | finished seeds: -2.3, -12.8, -8.2, -5.8 | -4.6 [-13.5, 4.3]<br>-2.3 +6.2 -12.8 -8.2 -5.8 | -4.1 [-14.2, 6.0]<br>-2.3 +8.7 -12.8 -8.2 -5.8 |
| Growth, rounds 65-96 minus 1-32 (G1) | CIFAR-10 | DC-FL | finished seeds: +24.7, +26.9, +26.9, +20.6 | **+24.3** [20.8, 27.8] strong<br>+24.7 +22.4 +26.9 +26.9 +20.6 | **+24.6** [21.3, 27.8] strong<br>+24.7 +23.6 +26.9 +26.9 +20.6 |
| Runs with 10 points or more left (G2) | CIFAR-10 | DC-FL | 3 of 3 | 5 of 5 | 5 of 5 |
| Small minus Large (F1) | Fashion-MNIST | DC-FL | finished seeds: +0.6, -1.0 | -1.0 [-3.2, 1.1]<br>-1.0 +0.2 +0.6 -1.0 -3.8 | -0.2 [-2.9, 2.6]<br>+0.1 +2.7 +0.6 -1.0 -3.3 |
| Growth, rounds 65-96 minus 1-32 (G1) | Fashion-MNIST | DC-FL | finished seeds: +36.1, +30.6 | **+32.5** [28.8, 36.3] strong<br>+32.8 +34.7 +36.1 +30.6 +28.6 | **+33.0** [29.0, 37.0] strong<br>+33.3 +36.1 +36.1 +30.6 +29.0 |
| Runs with 10 points or more left (G2) | Fashion-MNIST | DC-FL | 2 of 2 | 5 of 5 | 5 of 5 |

- **No mean changes its sign.** Two contrasts carry a claim whichever value is used, both in rounds 65-96. DC-FL minus ClusterFedAvg on CIFAR-10 is +3.8 to +4.1: DC-FL starts higher (clean 39.0 against 35.3) and both end at 2 %. FedRolex minus ClusterFedAvg on Fashion-MNIST is -16.1 to -16.0 (rounds 33-96: -17.2): FedRolex starts lower, and both are at the bottom (4.7 and 3.3 %). Neither says anything about protection.
- **FedDF minus ClusterFedAvg** is clear in points (+7.0 to +7.8 and +11.3 to +12.7), but not in percent with the low value. No claim.
- **Block 9 with all runs:** all 15 collapsed runs keep more than 10 points with either value. So in HSM 139 of 150 sign-flip runs keep 10 points or more, and ClusterFedAvg at 30 % has 5 of 5 on both datasets.

## Why do FedDF and DC-FL collapse so much more often?

**Answer.** We found no sign that their models grow faster (five seeds, wide intervals). They **stop earlier**, at shorter models that ClusterFedAvg still lives through. Ending early is still a practical disadvantage of both methods under our registered rule, whatever the cause (owner).

| Same dataset and seed, sign flip 30 % | Both collapsed | Only the server method | Only ClusterFedAvg | Neither |
|---|---:|---:|---:|---:|
| FedDF against ClusterFedAvg | 1 | 7 | 0 | 2 |
| DC-FL against ClusterFedAvg | 1 | 4 | 0 | 5 |

**(a) Growth at the last round that both runs have** (log10; +1 would be ten times more):

| Growth at the last common round, log10 | Dataset | Difference, five seeds | Rounds compared | Round in which the first size passes 10: server method / ClusterFedAvg |
|---|---|---|---|---|
| FedDF minus ClusterFedAvg | CIFAR-10 | -0.53 [-2.01, 0.95], no clear direction<br>-0.23 -0.45 +0.62 -0.05 -2.53 | 85 82 96 83 84 | 26 / 25, 20 / 19, 40 / 37, 42 / 37, 26 / 25 |
| FedDF minus ClusterFedAvg | Fashion-MNIST | -0.14 [-1.44, 1.16], no clear direction<br>+0.14 -0.11 +1.33 -0.46 -1.58 | 76 74 96 96 84 | 21 / 20, 17 / 16, 31 / 25, 32 / 32, 25 / 24 |
| DC-FL minus ClusterFedAvg | CIFAR-10 | -0.62 [-2.51, 1.27], no clear direction<br>+0.87 -1.14 -0.05 +0.25 -3.01 | 96 74 96 96 96 | 30 / 25, 21 / 19, 38 / 37, 40 / 37, 36 / 25 |
| DC-FL minus ClusterFedAvg | Fashion-MNIST | -0.71 [-2.98, 1.56], no clear direction<br>-0.30 -2.70 +1.79 -0.03 -2.32 | 89 75 96 96 92 | 21 / 20, 18 / 16, 37 / 25, 35 / 32, 31 / 24 |

- No clear direction in any of the four comparisons. The intervals are wide (up to 4.5 powers of ten), so a faster growth cannot be ruled out. The first size passes 10 at about the same round, never earlier with a server method.

**(b) Length of the longest received model.** Bold: last round before the stop. Otherwise the largest value in rounds 1-96:

| Sign flip 30 %, HSM: length of the largest received model | Dataset | Seed 42 | Seed 211 | Seed 307 | Seed 509 | Seed 701 |
|---|---|---|---|---|---|---|
| HeteroFL | CIFAR-10 | 5.6e7 | 3.8e3 | 700.9 | 3.4e5 | 8.3e9 |
| HeteroFL | Fashion-MNIST | **stop at 9.7e12** | 6.1e3 | 3.8e4 | 7.1e8 | 1.1e12 |
| FedRolex | CIFAR-10 | 1.9e4 | 308.0 | 972.0 | 1.0e3 | 1.0e5 |
| FedRolex | Fashion-MNIST | 4.2e6 | 865.5 | 2.7e3 | 3.2e3 | 1.2e6 |
| ClusterFedAvg | CIFAR-10 | 6.1e7 | 1.5e12 | 2.7e4 | 4.3e5 | 1.4e10 |
| ClusterFedAvg | Fashion-MNIST | 7.1e9 | **stop at 1.2e11** | 7.8e4 | 4.6e7 | 8.9e10 |
| FedDF | CIFAR-10 | **stop at 1.1e7** | **stop at 2.5e8** | 1.3e5 | **stop at 7.6e4** | **stop at 4.6e7** |
| FedDF | Fashion-MNIST | **stop at 6.0e8** | **stop at 1.9e8** | 1.7e6 | **stop at 1.9e7** | **stop at 2.2e8** |
| DC-FL | CIFAR-10 | **stop at 5.5e8** | **stop at 5.8e7** | 2.9e4 | 8.8e5 | 2.5e7 |
| DC-FL | Fashion-MNIST | **stop at 7.7e8** | **stop at 2.9e8** | 6.4e6 | 5.6e7 | **stop at 6.2e7** |

| Method | Longest model of a finished run, rounds 1-96 | Collapsed runs that stopped with a shorter model than the longest one ClusterFedAvg lived through |
|---|---:|---:|
| HeteroFL | 1.1e12 | 0 of 1 |
| FedRolex | 4.2e6 | - |
| ClusterFedAvg | 1.5e12 | 1 of 1 |
| FedDF | 1.7e6 | 8 of 8 |
| DC-FL | 5.6e7 | 5 of 5 |

| Collapsed run stopped with a shorter model than ClusterFedAvg of the same dataset and seed reached | Runs |
|---|---:|
| FedDF | 8 of 8 |
| DC-FL | 4 of 5 |

- **All 13 collapsed FedDF and DC-FL runs stopped with shorter models than ClusterFedAvg lived through** (7.6e4 to 7.7e8 against up to 1.5e12). In the same dataset and seed this holds in 12 of 13.
- **The stop message is another one.** All 13 say "non-finite model state", which comes from a check in the server step. ClusterFedAvg stopped with "Nonfinite loss" and HeteroFL with "Nonfinite predictions".
- **What the code says.** For FedDF the server first computes the BatchNorm statistics of every submitted model anew from 1,024 images, and then checks weights **and** statistics (`kd192.py`, FedAggHub `core/contracts.py`). ClusterFedAvg checks the weights only. Statistics are squares, so they can become infinite while the weights are still finite. DC-FL shows the same message, but its library version was not available here.
- **Possible, not tested (owner: appendix only, no lab check now).** What does not fit: one FedDF run stopped at 7.6e4, and another one finished with 1.7e6. **What would show it without any new run:** the last saved round of one collapsed run on the lab PC, to see which number becomes infinite.

## Growing models and recovery (exploratory, found on the way)

| Growth at round 96: size models with less than 5 points left / 10 or more left, of all | Dataset | below 5 | 5 to 10 | 10 to 30 | 30 and more |
|---|---|---:|---:|---:|---:|
| HS FedAvg | CIFAR-10 | 31 / 2 of 39 | 0 / 4 of 4 | 0 / 2 of 2 | - |
| HS FedAvg | Fashion-MNIST | 27 / 3 of 36 | 0 / 4 of 4 | 0 / 1 of 1 | 0 / 4 of 4 |
| HSM ClusterFedAvg | CIFAR-10 | 6 / 7 of 15 | 0 / 4 of 4 | 0 / 4 of 4 | 0 / 22 of 22 |
| HSM ClusterFedAvg | Fashion-MNIST | 6 / 4 of 11 | 0 / 3 of 3 | 0 / 2 of 2 | 0 / 26 of 26 |
| HSM, other four methods | CIFAR-10 | 20 / 39 of 73 | 0 / 18 of 18 | 0 / 16 of 16 | 0 / 55 of 55 |
| HSM, other four methods | Fashion-MNIST | 3 / 33 of 39 | 0 / 17 of 17 | 0 / 16 of 16 | 0 / 84 of 84 |

- **No size model that had grown at least 5 times at round 96 recovered: 0 of 282.** All 282 keep 10 points or more, in HS (15), with ClusterFedAvg (61) and with the other methods (206). Below 5 times the picture is mixed.
- This goes with the depth from Block 9 and could be its reason: with BatchNorm a longer model changes less per step. It is not tested, and other models fail without growing. With Gaussian noise growth and recovery do not fit together as well. Nothing for the paper unless the owner wants it.

## Speaks against it

(1) Few seeds: 15 runs come from four groups of clients. (2) Growth compares lengths only. It does not say which layer grows. (3) At 30 % nearly all HSM runs are at the bottom, so collapse and survival hardly differ in the score. (4) The prediction, the measure and the wider check use the same splits as ToN-IoT, where the measure was found.

## Sentences

- **Safe (H1):** "On the images 15 of 1,440 runs collapsed, all with 30 % sign-flipping clients, non-IID data and mixed model sizes. None of the 30 matching FedAvg runs with one common size did. The runs that finished were also at the bottom (2.3 to 4.7 % macro-F1 as means of the methods)."
- **Safe (H3):** "A measure formulated on ToN-IoT ranked the image seeds in the order in which runs collapsed. Two of the five seeds had not started when it was written. It named the size that exploded first in three of four seeds, but not in seed 42, and a rule that always names the largest size did equally well."
- **Safe (why, owner's wording):** "FedDF and our own method DC-FL collapsed more often than ClusterFedAvg (8, 5 and 1 of ten runs). We found no sign that their models grew faster (five seeds, wide intervals). They stopped at shorter models than ClusterFedAvg in the same dataset and seed in 12 of 13 cases."
- **Do not write:** "their models did not grow faster", "the counts show no danger", "Server training makes the models explode", "our measure predicts collapses", "the prediction was confirmed on two independent seeds", or "the finished runs were healthy".

**Place (owner, 26 December):** H1 in the main text, with the sentence that the finished runs were also at the bottom. The two sentences on FedDF and DC-FL beside the counts in message 5 (rule 12). The shared splits in the main text, in the method and in the limits (rule 14). H3 in the appendix with the safe sentence and the full file, as weak evidence. H4, the BatchNorm reason and `fig_h_images.png` in the appendix.

**IDS, one line.** H1: same direction (12 of 1,920, all ToN-IoT, HSM, sign flip). H2: partly the same (the seed decides, but on IDS only one separate model explodes, here all three). Methods: **different** (IDS: FedRolex 4, HeteroFL 3, FedDF 2, ClusterFedAvg 2, DC-FL 1; here FedDF and DC-FL most, FedRolex none).

## Against the first reading (sections 1 to 3)

Section 1 stays correct in its numbers. Three things change. (1) The hit in seed 701 is no independent test. (2) "Large always first" does as well as the net push. (3) Seed 42 has one tie, so Large is first in four of five runs, not in all.

# Block 11 (A5): how many clear results could be luck?

Tool `tools/ids/image_luck.py`, test `tools/ids/test_image_luck.py`. The definitions were pushed before the run. The counting code is the one from IDS (`ids_luck.py`). Two corrections after the first start: one program line had no label and stopped the tool (now "new", all its sets were already counted), and the range in the claims table was computed wrongly (always 0 to 0). No count and no expected number changed. The main row (40 judged, 29 clear) was checked with separate code.

**Answer.** Far more registered main comparisons are clear than luck would give: **29 of 40, luck gives about 2.** In the registered secondary comparisons about one clear result in eight could be luck (86.5 of 659), in the exploratory ones about one in eleven (129.6 of 1,416). **These are expected numbers and only a rough guide, no significance test.**

**Not independent.** Many comparisons share the same runs: every method is compared with the same FedAvg or ClusterFedAvg runs, and points, percent, sizes and rounds come from the same models. All comparisons share the five draws of sizes, attackers and splits (rule 14). So 29 clear results are not 29 separate confirmations.

**What is counted.** One comparison is one difference with five seeds that our rule judged (all five seeds agree and the interval excludes zero). The ten image tools ran again and everything they judge was recorded, also what we did not keep. 9 comparisons made by hand and found in the record of the runs were added. Each comparison counts once, under its highest label. The boosted flip and the placement test are not in.

**What luck means here.** Suppose nothing had an effect and each seed went up or down by chance. Then five seeds agree in 1 of 16 comparisons, so luck can give at most 2.5 of 40. Whole seeds are flipped in all comparisons at once, which keeps their dependence. The range shows the counts over the other 30 sign patterns. The expected number also includes the pattern that we observed and its mirror image, so it can lie above the range.

## Registered and exploratory, apart

| Comparisons | Judged | Not judged (collapsed runs) | Clear | Clear by luck | Range over the sign patterns | Clear and strong | The same by luck |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Main** | 40 | 0 | 29 | 2.3 | 0 to 2 | 24 | 1.6 |
| H1, HM minus HOM | 24 | 0 | 18 | 1.3 | 0 to 1 | 17 | 1.1 |
| H2, HM | 16 | 0 | 11 | 1.0 | 0 to 2 | 7 | 0.4 |
| **Secondary** | 1,852 | 68 | 659 | 86.5 | 20 to 92 | 488 | 44.4 |
| Rounds 161-192 | 216 | 8 | 67 | 9.6 | 1 to 12 | 46 | 4.8 |
| In percent of the clean score | 376 | 16 | 184 | 17.9 | 1 to 12 | 146 | 10.8 |
| Single sizes | 924 | 36 | 294 | 43.1 | 10 to 55 | 215 | 21.6 |
| H1, HM minus HOM | 24 | 0 | 18 | 1.3 | 0 to 1 | 16 | 1.0 |
| Macro-F1 of the targeted flip | 160 | 0 | 17 | 6.8 | 0 to 11 | 9 | 2.0 |
| H1, HSM minus HS | 46 | 2 | 27 | 2.6 | 0 to 4 | 15 | 1.2 |
| H2, HM | 16 | 0 | 9 | 1.0 | 0 to 3 | 7 | 0.5 |
| H2, HSM | 28 | 4 | 6 | 1.1 | 0 to 3 | 5 | 0.4 |
| HS minus HOM | 16 | 0 | 8 | 0.7 | 0 to 1 | 8 | 0.6 |
| Both kinds together | 46 | 2 | 29 | 2.4 | 0 to 2 | 21 | 1.6 |
| **Exploratory** | 2,599 | 43 | 1,416 | 129.6 | 14 to 95 | 1,134 | 85.7 |
| Registered contrasts in other rounds or units, or without some models | 810 | 0 | 455 | 40.2 | 3 to 31 | 319 | 24.0 |
| New comparisons | 1,789 | 43 | 961 | 89.3 | 11 to 65 | 815 | 61.7 |

Counted apart, because they compare no conditions or methods under attack:

| Comparisons | Judged | Not judged (collapsed runs) | Clear | Clear by luck | Range over the sign patterns | Clear and strong | The same by luck |
|---|---:|---:|---:|---:|---:|---:|---:|
| One configuration against its own clean run, or with itself over time | 1,279 | 4 | 1,055 | 71.7 | 1 to 16 | 936 | 59.9 |
| Above zero by construction | 58 | 1 | 58 | 3.6 | 0 to 0 | 56 | 3.5 |
| Without attack | 228 | 0 | 201 | 13.4 | 0 to 3 | 188 | 11.9 |

## Claims and the five messages

A claim is clear in points and in percent of the clean score, for FedRolex also over a whole rotation (rules 1 and 6). For a rate only points count.

| Comparisons | Judged | Not judged | Clear in points | By luck | With a claim | By luck | Range over the sign patterns |
|---|---:|---:|---:|---:|---:|---:|---:|
| Registered main, macro-F1 | 30 | 0 | 25 | 1.8 | 22 | 1.5 | 0 to 1 |
| Registered main, source-to-target rate | 10 | 0 | 4 | 0.5 | 3 | 0.4 | 0 to 2 |
| Registered main, H1 HM | 24 | 0 | 18 | 1.3 | 15 | 1.1 | 0 to 1 |
| Registered main, H2 HM | 16 | 0 | 11 | 1.0 | 10 | 0.9 | 0 to 2 |
| Message 1: HS minus HOM, 30 % | 8 | 0 | 4 | 0.4 | 4 | 0.4 | 0 to 1 |
| Message 2: H1 HM, random and sign flip 30 %, all three methods | 12 | 0 | 10 | - | 8 | - | - |
| Message 2: the same without FedRolex | 8 | 0 | 6 | 0.4 | 6 | 0.4 | 0 to 0 |
| Message 3: H1 HSM minus HS, 30 % | 22 | 2 | 11 | 1.2 | 4 | 0.4 | 0 to 1 |
| Message 3: the same, 10 and 20 % | 24 | 0 | 16 | 1.3 | 13 | 0.8 | 0 to 0 |
| Message 4: gap, ClusterFedAvg HSM minus FedAvg HS, sign flip | 5 | 1 | 3 | 0.2 | 2 | 0.1 | 0 to 0 |
| Message 4: what is left, the same two arms, sign flip | 5 | 1 | 4 | 0.3 | 4 | 0.2 | 0 to 0 |
| Message 5: H2 HM, random flip 30 % | 4 | 0 | 4 | 0.2 | 4 | 0.2 | 0 to 0 |
| Message 5: H2 HM, all attacks and shares | 32 | 0 | 20 | 2.0 | 19 | 1.9 | 0 to 3 |

- **Registered main:** macro-F1 25 of 30 clear, 22 with a claim. The source-to-target rate only 4 of 10 clear, 3 with a claim. The rate is the weak part.
- **Message 1:** 4 of 8 clear, all with a claim (luck 0.4). Registered secondary.
- **Message 2:** all three methods 10 of 12 clear, 8 with a claim. Without FedRolex 6 of 8, all with a claim (luck 0.4). Registered main. The expected number was not computed for the 12.
- **Message 3:** at 30 % 11 of 22 are clear, but only 4 carry a claim. At 10 and 20 % it is 16 and 13 of 24. Luck is no problem here. The problem at 30 % is the second scale, and none of the four claims is about the sign flip: two are Gaussian noise (more damage), two the targeted-flip rate (less).
- **Message 4:** the gap is clear in 3 of 5 and carries a claim in 2 of 5, what is left in 4 of 5. Exploratory, with very few comparisons, and the 10 % share was chosen after seeing the results (rule 11). **The luck count does not correct for that choice.**
- **Message 5:** random flip 4 of 4 (luck 0.2), over all attacks and shares 19 of 32 with a claim (luck 1.9). The four are part of the registered main comparisons. Naming random flip alone is a choice made after seeing the results.

## Speaks against it

(1) The number says nothing about size or cause. (2) It does not cover choices made after seeing the results. (3) It treats only the direction in each seed as chance. Something that all five draws have in common, or that is shared by the datasets, would not be seen. (4) Comparisons by hand that were printed in another form than the tools print are not found. (5) Exploratory comparisons were often made where something had already been seen, so their high share of clear results is no confirmation. (6) The percent scale is registered for the images but was exploratory for IDS, so the secondary rows of the two studies are not the same mix.

## Sentences

- **Safe:** "We judged 40 registered main comparisons on the images, and 29 were clear. If no comparison had an effect, about two would be expected to be clear by chance. The comparisons share runs, seeds and splits and are therefore not independent, so this number is only a rough guide."
- **Do not write:** "significant", "p <", "cannot be luck", "29 independent confirmations", or one count over registered and exploratory comparisons or over all four datasets.

**Place (owner, 26 December):** the safe sentence in the limits, beside the IDS sentence. The tables in the appendix. No figure. The owner checked the registered main count and the message counts independently. His simulation with normal noise gives 1.6 of 40 by luck, so "about two" holds.

**IDS, one line.** Same direction: the registered main comparisons are clear far more often than luck gives on both (IDS 11 of 30, luck 0.9; images 29 of 40, luck 2.3). The shares are not compared, because the attacks and sizes of effect differ.

# Block 12 (I2): the five main messages on all four datasets

Tool `tools/ids/image_messages.py` with `test_image_messages.py`. The definitions were pushed before the run. No new measure, window or limit: the tables put earlier contrasts side by side. Separate code computed 3,360 seed values again from the original files, and none differs. **Accepted by the owner on 26 December, with the corrections written in below.** He checked the five messages independently on all four datasets. The rows without the 5G-NIDD pair were not recomputed this time.

**How to read the tables.** Damage in points, rounds 65-96, positive is more damage. Bold is clear, bold scores are below 15 %. "Claim" means clear in the same direction in points and in percent of the clean score (rule 6). A FedRolex result on the images must also hold in rounds 33-96 (rule 1). In "macro-F1 under attack" the first score belongs to the first arm of the difference. "Without the pair" leaves out UDPFlood and Benign on 5G-NIDD. The percent scale is registered for the images only. On IDS it is exploratory, and new here outside message 3.

**Limits for all five.** (1) All four datasets use the same five draws of client sizes, attackers and splits, so agreement across datasets is not independent confirmation of anything that depends on the split. (2) Five seeds. (3) On 5G-NIDD most UDPFlood rows differ from Benign rows only in `Offset`. (4) Collapsed runs give no interval.

**What was chosen when.** The five messages were written down on 24 December, after the IDS results and before the image results were read (first reading 26 December). That includes stressing 20 % in message 3 and naming random flip in message 5. So for these two the images are a repeat of a choice made on IDS, with the same splits. Three choices were made after the image results: 10 % for the gap in message 4, naming random and sign flips in message 2, and claims on two scales. All stay exploratory choices, and the paper names them.

## Overview

| Message | Proposal | Why | Holds on |
|---|---|---|---|
| 1. Non-IID data and sign flip | **Keep** | Clear on both scales on all four | all four |
| 2. Mixed sizes with IID data | **Reword** | Small, but often clear. "Add" is wrong for HeteroFL on Fashion-MNIST. Gaussian noise is a large exception on the images | all four as "small" |
| 3. One separate model per size, non-IID data | **Reword** | Holds on all four at 20 % only. Name attack and share | all four at 20 %, none at 30 % |
| 4. Unequal, and can last | **Reword, two sentences** | The two halves rest on different attacker shares | gap at 10 %: all four. Left at 20 %: three, not ToN-IoT |
| 5. Server training | **Keep, name attack and condition** | Three datasets one way, 5G-NIDD the other, all on both scales | helps on three, hurts on one |

None should be dropped.

## Message 1: non-IID data make sign flipping far more damaging. Keep

HS minus HOM, FedAvg. Registered secondary at 30 % on all datasets.

| | Dataset | Points, strength | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Claim | Macro-F1 under attack |
|---|---|---|---|---|---|---:|
| Sign flip 30 % | 5G-NIDD | **+27.0** [5.9, 48.1] moderate | +34.1 +21.6 +14.2 +12.0 +53.2 | **+30.7** [6.5, 54.9] moderate | yes | 59.5 and 90.2 |
| Sign flip 30 % | 5G-NIDD, without the pair | **+29.2** [1.8, 56.6] weak | +41.0 +26.2 +4.4 +14.2 +60.1 | **+33.7** [1.7, 65.7] weak | yes | - |
| Sign flip 30 % | ToN-IoT | **+39.3** [30.3, 48.4] strong | +29.2 +36.6 +39.4 +42.4 +49.1 | **+48.2** [35.4, 61.0] strong | yes | 40.1 and 90.1 |
| Sign flip 30 % | CIFAR-10 | **+29.5** [18.0, 41.1] strong | +41.5 +18.4 +29.1 +23.1 +35.6 | **+62.0** [40.8, 83.1] strong | yes | **12.8** and 67.8 |
| Sign flip 30 % | Fashion-MNIST | **+65.8** [58.6, 73.0] strong | +74.8 +62.8 +65.8 +59.1 +66.6 | **+83.2** [73.4, 92.9] strong | yes | **11.4** and 89.7 |

Where it does not hold (points; "no claim": not clear in percent):

| | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| Sign flip 20 % | +3.1 | **+21.3** strong | **+12.8** strong | **+24.2** strong |
| Sign flip 10 % | +1.0 | +7.1 | +3.9 | +7.6 |
| Random flip 30 % | +12.4 | -4.4 | **+7.9** strong | +3.7 |
| Random flip 20 % | +6.8 | -2.8 | **+7.2** strong | +2.9 |
| Random flip 10 % | +4.0 | -0.6 | **+5.6** strong | +2.5 |
| Gaussian 30 % | +2.2 | +0.1 | -2.3 | **+3.6** strong |

- **By share:** not clear at 10 % on any dataset. At 20 % not on 5G-NIDD.
- **By attack:** random flip only on CIFAR-10, Gaussian noise only on Fashion-MNIST. So the message is about sign flip.
- **By dataset:** 5G-NIDD is the weakest case, moderate, and weak without the pair.
- **By method:** only FedAvg is compared here. Clean scores already fall by 10.7 to 25.4 points on three datasets.
- **Selection:** 30 % is registered. Sign flip was singled out after the IDS results.
- **Abstract (owner):** "With 30 % sign-flipping clients, non-IID data made the attack far more damaging to FedAvg on all four datasets."
- **Results:** "With 30 % sign-flipping clients, FedAvg lost 27.0 points (5G-NIDD), 39.3 (ToN-IoT), 29.5 (CIFAR-10) and 65.8 (Fashion-MNIST) more macro-F1 with non-IID data than with IID data. The result on 5G-NIDD is the least stable (29.2 points without UDPFlood and Benign, weak)."

## Message 2: with IID data, mixed sizes change little under label and sign flips. Reword

HM minus HOM, 30 %. Registered main on all datasets.

| Random and sign flip 30 %, HM minus HOM | Judged | Clear | With a claim | Clear and more damage | Smallest and largest mean |
|---|---:|---:|---:|---:|---:|
| 5G-NIDD, all three methods | 6 | 2 | 2 | 2 | -0.0 to +5.5 |
| ToN-IoT, all three methods | 6 | 2 | 2 | 2 | -2.2 to +4.1 |
| CIFAR-10, all three methods | 6 | 5 | 4 | 4 | -1.2 to +4.2 |
| Fashion-MNIST, all three methods | 6 | 5 | 4 | 4 | -6.4 to +6.6 |
| IDS together, all three methods | 12 | 4 | 4 | 4 | -2.2 to +5.5 |
| Images together, all three methods | 12 | 10 | 8 | 8 | -6.4 to +6.6 |
| 5G-NIDD, without FedRolex | 4 | 0 | 0 | 0 | -0.0 to +2.1 |
| ToN-IoT, without FedRolex | 4 | 1 | 1 | 1 | +0.3 to +2.9 |
| CIFAR-10, without FedRolex | 4 | 3 | 3 | 3 | -0.8 to +4.2 |
| Fashion-MNIST, without FedRolex | 4 | 3 | 3 | 2 | -6.4 to +1.7 |
| IDS together, without FedRolex | 8 | 1 | 1 | 1 | -0.0 to +2.9 |
| Images together, without FedRolex | 8 | 6 | 6 | 5 | -6.4 to +4.2 |

| | Dataset | Points, strength | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Claim | Macro-F1 under attack |
|---|---|---|---|---|---|---:|
| Random flip 30 %, HeteroFL | 5G-NIDD | +0.8 [-5.3, 7.0] | +3.4 -6.7 +6.4 -0.8 +1.9 | +1.1 [-5.4, 7.6] | not clear | 84.2 and 87.0 |
| Random flip 30 %, HeteroFL | 5G-NIDD, without the pair | +0.5 [-8.4, 9.4] | +5.4 -8.6 +7.9 -5.6 +3.3 | +0.8 [-8.9, 10.5] | not clear | - |
| Random flip 30 %, HeteroFL | ToN-IoT | +0.3 [-2.2, 2.9] | -0.4 -1.5 +2.5 -1.5 +2.5 | +0.4 [-2.4, 3.1] | not clear | 82.5 and 83.2 |
| Random flip 30 %, HeteroFL | CIFAR-10 | -0.8 [-2.6, 1.0] | +1.5 -1.8 -2.0 -0.3 -1.4 | -0.5 [-2.9, 1.9] | not clear | 65.5 and 68.3 |
| Random flip 30 %, HeteroFL | Fashion-MNIST | **-6.4** [-7.3, -5.4] strong | -5.5 -5.7 -7.2 -6.4 -7.1 | **-6.8** [-7.9, -5.8] strong | yes | 85.2 and 80.2 |
| Random flip 30 %, FedRolex | 5G-NIDD | **+5.5** [1.0, 10.0] weak | +8.9 +0.8 +3.7 +9.4 +4.6 | **+8.5** [3.6, 13.4] strong | yes | 66.7 and 87.0 |
| Random flip 30 %, FedRolex | 5G-NIDD, without the pair | +5.4 [-0.4, 11.3] | +10.9 -2.0 +5.7 +5.4 +7.1 | **+9.0** [2.2, 15.8] weak | not clear | - |
| Random flip 30 %, FedRolex | ToN-IoT | -2.2 [-4.9, 0.6] | -4.1 -2.0 -0.5 -4.7 +0.4 | +0.1 [-4.0, 4.3] | not clear | 62.3 and 83.2 |
| Random flip 30 %, FedRolex | CIFAR-10 | **-1.2** [-2.1, -0.2] moderate; 33-96: **-2.1** | -0.5 -1.3 -1.0 -0.7 -2.3 | **+4.5** [2.9, 6.0] strong | no: percent | 47.3 and 68.3 |
| Random flip 30 %, FedRolex | Fashion-MNIST | **+2.2** [1.7, 2.7] strong, no claim; 33-96: +0.2 | +2.0 +2.9 +2.0 +1.9 +2.2 | **+5.9** [5.2, 6.6] strong | no: rotation | 65.0 and 80.2 |
| Random flip 30 %, ClusterFedAvg | 5G-NIDD | +0.8 [-2.6, 4.1] | +0.3 -2.7 +0.0 +1.6 +4.6 | +0.9 [-2.5, 4.3] | not clear | 85.9 and 87.0 |
| Random flip 30 %, ClusterFedAvg | 5G-NIDD, without the pair | +0.7 [-3.7, 5.2] | -0.1 -4.2 +0.1 +2.0 +5.7 | +1.0 [-3.6, 5.6] | not clear | - |
| Random flip 30 %, ClusterFedAvg | ToN-IoT | +0.3 [-0.5, 1.0] | -0.7 +0.5 +0.9 +0.5 +0.2 | +0.3 [-0.5, 1.1] | not clear | 82.8 and 83.2 |
| Random flip 30 %, ClusterFedAvg | CIFAR-10 | **+1.2** [0.5, 1.9] strong | +1.4 +2.0 +0.6 +1.4 +0.7 | **+1.8** [0.8, 2.7] strong | yes | 65.4 and 68.3 |
| Random flip 30 %, ClusterFedAvg | Fashion-MNIST | +0.8 [-0.5, 2.0] | +2.1 -0.1 +1.5 +0.2 +0.1 | +0.9 [-0.4, 2.2] | not clear | 79.0 and 80.2 |
| Sign flip 30 %, HeteroFL | 5G-NIDD | +2.1 [-1.9, 6.0] | +2.3 +2.6 +6.9 -1.6 +0.1 | +2.3 [-1.8, 6.4] | not clear | 86.1 and 90.2 |
| Sign flip 30 %, HeteroFL | 5G-NIDD, without the pair | +2.3 [-3.0, 7.5] | +2.8 +2.8 +8.5 -3.0 +0.2 | +2.6 [-2.9, 8.1] | not clear | - |
| Sign flip 30 %, HeteroFL | ToN-IoT | **+1.2** [0.1, 2.3] weak | +1.1 +2.1 +0.1 +2.1 +0.5 | **+1.3** [0.1, 2.5] weak | yes | 88.6 and 90.1 |
| Sign flip 30 %, HeteroFL | CIFAR-10 | **+3.3** [1.5, 5.1] strong | +5.3 +2.5 +1.4 +4.0 +3.4 | **+5.0** [2.7, 7.3] strong | yes | 60.9 and 67.8 |
| Sign flip 30 %, HeteroFL | Fashion-MNIST | **+1.7** [1.4, 2.0] strong | +1.9 +1.5 +1.5 +1.7 +2.1 | **+1.9** [1.6, 2.3] strong | yes | 86.6 and 89.7 |
| Sign flip 30 %, FedRolex | 5G-NIDD | **+2.6** [0.9, 4.3] moderate | +3.3 +4.1 +0.6 +3.1 +1.8 | **+4.7** [2.1, 7.3] strong | yes | 72.8 and 90.2 |
| Sign flip 30 %, FedRolex | 5G-NIDD, without the pair | **+1.8** [0.5, 3.1] weak | +2.8 +2.9 +0.7 +1.7 +0.9 | **+3.8** [1.5, 6.2] strong | yes | - |
| Sign flip 30 %, FedRolex | ToN-IoT | **+4.1** [1.6, 6.6] strong | +2.1 +7.2 +4.8 +3.8 +2.6 | **+8.3** [4.6, 12.0] strong | yes | 62.9 and 90.1 |
| Sign flip 30 %, FedRolex | CIFAR-10 | **+3.6** [2.3, 5.0] strong; 33-96: **+2.7** | +5.2 +2.2 +3.3 +3.4 +3.9 | **+14.0** [12.5, 15.5] strong | yes | 42.1 and 67.8 |
| Sign flip 30 %, FedRolex | Fashion-MNIST | **+6.6** [5.5, 7.6] strong; 33-96: **+7.7** | +7.3 +6.3 +7.3 +5.2 +6.7 | **+9.9** [8.3, 11.5] strong | yes | 70.1 and 89.7 |
| Sign flip 30 %, ClusterFedAvg | 5G-NIDD | -0.0 [-1.2, 1.2] | +0.2 -1.6 +0.9 +0.2 +0.3 | -0.0 [-1.3, 1.3] | not clear | 89.8 and 90.2 |
| Sign flip 30 %, ClusterFedAvg | 5G-NIDD, without the pair | -0.1 [-1.7, 1.5] | +0.0 -2.2 +1.4 +0.1 +0.1 | -0.1 [-1.9, 1.6] | not clear | - |
| Sign flip 30 %, ClusterFedAvg | ToN-IoT | +2.9 [-3.1, 8.9] | +0.9 +11.5 +0.9 +0.8 +0.5 | +3.1 [-3.3, 9.5] | not clear | 87.1 and 90.1 |
| Sign flip 30 %, ClusterFedAvg | CIFAR-10 | **+4.2** [3.2, 5.1] strong | +5.4 +4.2 +3.4 +4.2 +3.5 | **+5.6** [4.4, 6.8] strong | yes | 61.9 and 67.8 |
| Sign flip 30 %, ClusterFedAvg | Fashion-MNIST | **+1.5** [1.3, 1.7] strong | +1.4 +1.4 +1.5 +1.4 +1.8 | **+1.7** [1.4, 1.9] strong | yes | 87.7 and 89.7 |

Other shares, and Gaussian noise:

| | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| Sign flip 20 %, HeteroFL | -0.8 | **+0.7** strong | **+1.3** strong | **+0.8** strong |
| Sign flip 20 %, FedRolex | **+0.5** weak | **+2.5** strong | **+2.2** strong | **+3.2** strong |
| Sign flip 20 %, ClusterFedAvg | -0.7 | **+0.2** weak | **+1.3** strong | **+0.5** strong |
| Sign flip 10 %, HeteroFL | -1.1 | **+0.2** weak | +0.7 | **+0.4** strong |
| Sign flip 10 %, FedRolex | -0.2 | +0.7 | **+0.9** strong | **+1.3** strong |
| Sign flip 10 %, ClusterFedAvg | -0.3 | +0.1 | +0.5 | **+0.3** strong |
| Random flip 20 %, HeteroFL | +0.3 | +0.6 | +0.3 | **-1.3** strong |
| Random flip 20 %, FedRolex | +2.9 | +0.7 | **+0.7** moderate, no claim | **+3.3** strong |
| Random flip 20 %, ClusterFedAvg | -0.9 | -0.0 | **+0.8** strong | +0.5 |
| Random flip 10 %, HeteroFL | +0.3 | +0.4 | +0.4 | **+0.4** moderate |
| Random flip 10 %, FedRolex | +2.0 | +1.7 | **+0.9** strong | **+2.7** strong |
| Random flip 10 %, ClusterFedAvg | -0.6 | +0.0 | +0.6 | **+0.4** strong |
| Gaussian 30 %, HeteroFL | +0.9 | +0.2 | **+6.0** strong | **+2.9** strong |
| Gaussian 30 %, FedRolex | +1.0 | **-1.1** weak, no claim | **+5.8** strong | **+25.9** strong |
| Gaussian 30 %, ClusterFedAvg | +1.3 | **+0.2** strong | **+15.0** strong | **+8.2** strong |

- **Why reword.** "Add little" is right in size: the means lie between -6.4 and +6.6 points. But on the images 10 of 12 are clear and 8 carry a claim, so it is not "no effect". HeteroFL loses 6.4 points **less** under random flip on Fashion-MNIST.
- **FedRolex adds damage under sign flip on all four datasets** (+2.6, +4.1, +3.6, +6.6, all with a claim; 5G-NIDD without the pair +1.8 weak). Its clean model is 13 to 23 points below FedAvg.
- **Where it does not hold: Gaussian noise on the images,** a registered main attack there: ClusterFedAvg +15.0 and +8.2, FedRolex +5.8 and +25.9, HeteroFL +6.0 and +2.9. On IDS Gaussian noise hardly hurts anything.
- **Not in the table:** the targeted flips are measured as rates and counted apart (rule 4). FedRolex adds +6.7 points of rate on Fashion-MNIST.
- **Selection:** random and sign flip were named after the image results showed the Gaussian exception. **This is a fourth message with a choice made after seeing the results,** beside messages 3, 4 and 5. The text says so (owner).
- **Abstract:** "With IID data, mixed model sizes changed the damage of random and sign flips by less than 7 points; Gaussian noise on images was an exception."
- **Results:** "Of the 12 image comparisons with random and sign flips at 30 %, 10 were clear and 8 also in percent of the clean score. Without FedRolex it was 6 of 8 in both. On the intrusion data 4 of 12 were clear, and 1 of 8 without FedRolex. All mean differences lie between -6.4 and +6.6 points. With Gaussian noise on the images mixed sizes cost up to 25.9 points more."

## Message 3: with non-IID data, one separate model per size adds damage at 20 % sign flip. Reword

ClusterFedAvg in HSM minus FedAvg in HS. Registered secondary. 30 % is the registered main share.

| | Dataset | Points, strength | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Claim | Macro-F1 under attack |
|---|---|---|---|---|---|---:|
| Sign flip 30 % | 5G-NIDD | +13.8 [-10.7, 38.3] | +2.6 +35.9 +15.7 +28.1 -13.4 | +25.0 [0.5, 49.4] | not clear | 29.2 and 59.5 |
| Sign flip 30 % | 5G-NIDD, without the pair | +11.2 [-16.0, 38.3] | -2.0 +32.2 +21.8 +24.4 -20.5 | +26.6 [3.5, 49.7] | not clear | - |
| Sign flip 30 % | ToN-IoT | no interval; smallest **+13.5** [3.8, 23.2] weak, largest +22.6 [-0.5, 45.7] | - - +15.8 +11.7 +1.3 | finished seeds: +28.8, +18.0, +7.4 | collapsed runs | 18.2 (n = 3) and 40.1 |
| Sign flip 30 % | CIFAR-10 | -7.7 [-20.9, 5.6] | -18.1 +5.0 -8.9 +1.5 -17.8 | +17.1 [-4.6, 38.9] | not clear | **2.3** and **12.8** |
| Sign flip 30 % | Fashion-MNIST | no interval; smallest -3.8 [-14.4, 6.8], largest -3.7 [-14.4, 7.0] | -6.7 - -12.7 +7.8 -9.6 | finished seeds: +3.5, +6.9, +18.2, +0.9 | collapsed runs | **3.3** (n = 4) and **11.4** |
| Sign flip 20 % | 5G-NIDD | **+25.0** [17.5, 32.5] strong | +29.9 +25.6 +16.3 +31.1 +22.1 | **+33.5** [23.8, 43.2] strong | yes | 42.3 and 83.9 |
| Sign flip 20 % | 5G-NIDD, without the pair | **+23.6** [12.5, 34.7] strong | +29.7 +31.7 +10.8 +27.9 +17.9 | **+34.8** [18.7, 50.9] strong | yes | - |
| Sign flip 20 % | ToN-IoT | **+20.6** [5.8, 35.4] moderate | +26.8 +22.9 +7.9 +9.4 +36.0 | **+29.7** [11.0, 48.5] strong | yes | 33.0 and 60.2 |
| Sign flip 20 % | CIFAR-10 | **+10.8** [2.5, 19.0] weak | +18.3 +7.9 +2.7 +16.9 +8.0 | **+49.1** [36.6, 61.7] strong | yes | **5.9** and 34.8 |
| Sign flip 20 % | Fashion-MNIST | **+33.0** [13.5, 52.4] strong | +59.0 +32.2 +22.6 +32.0 +19.0 | **+54.4** [34.4, 74.4] strong | yes | **9.4** and 54.3 |
| Sign flip 10 % | 5G-NIDD | +12.9 [-0.9, 26.7] | +2.8 +7.1 +13.9 +31.5 +9.2 | +16.5 [-1.7, 34.6] | not clear | 57.8 and 87.2 |
| Sign flip 10 % | 5G-NIDD, without the pair | +14.1 [-1.4, 29.6] | +5.8 +9.3 +12.6 +35.9 +6.7 | +19.6 [-0.9, 40.1] | not clear | - |
| Sign flip 10 % | ToN-IoT | +7.8 [-0.6, 16.2] | +0.3 +1.3 +15.2 +13.1 +9.2 | +11.1 [-0.4, 22.7] | not clear | 60.8 and 75.2 |
| Sign flip 10 % | CIFAR-10 | **+13.0** [1.7, 24.2] weak | +8.0 +14.2 +3.2 +27.3 +12.2 | **+44.3** [19.0, 69.5] strong | yes | 16.1 and 47.2 |
| Sign flip 10 % | Fashion-MNIST | **+37.1** [25.7, 48.5] strong | +46.4 +36.0 +27.4 +46.7 +29.1 | **+57.5** [49.3, 65.7] strong | yes | 22.7 and 71.7 |

Other attacks and methods:

| | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| Sign flip 30 %, HeteroFL | **+22.5** moderate | 2 seeds collapsed | -4.9 | 1 seeds collapsed |
| Sign flip 30 %, FedRolex | -4.9 | 2 seeds collapsed | **-15.3** weak, no claim | **-19.8** strong, no claim |
| Sign flip 20 %, HeteroFL | +16.3 | 1 seeds collapsed | **+15.0** weak | **+39.1** strong |
| Sign flip 20 %, FedRolex | +2.3 | 2 seeds collapsed | +2.9 | **+21.5** weak |
| Sign flip 10 %, HeteroFL | +5.2 | +5.3 | **+17.7** weak | **+48.8** strong |
| Sign flip 10 %, FedRolex | +0.1 | +0.2 | +7.5 | **+33.7** strong |
| Random flip 30 %, HeteroFL | +7.9 | **+5.5** weak | **-3.5** weak, no claim | +5.2 |
| Random flip 30 %, FedRolex | -1.2 | **+4.5** weak | **-7.9** strong, no claim | +1.9 |
| Random flip 30 %, ClusterFedAvg | +1.7 | **+6.9** weak | **-5.3** strong, no claim | +5.1 |
| Random flip 20 %, HeteroFL | +7.4 | **+3.8** weak | -2.2 | **+4.9** strong |
| Random flip 20 %, FedRolex | +1.2 | +5.6 | **-5.6** moderate, no claim | +1.1 |
| Random flip 20 %, ClusterFedAvg | +1.1 | +5.2 | -3.2 | **+4.2** weak |
| Random flip 10 %, HeteroFL | +5.7 | +2.8 | **-1.7** weak, no claim | +2.5 |
| Random flip 10 %, FedRolex | +1.4 | +6.4 | **-3.5** strong, no claim | +1.0 |
| Random flip 10 %, ClusterFedAvg | +1.5 | +5.1 | -2.9 | **+2.2** strong |
| Gaussian 30 %, HeteroFL | +0.7 | -0.1 | **-4.7** strong, no claim | +6.7 |
| Gaussian 30 %, FedRolex | +0.2 | +0.6 | **-9.1** strong, no claim | **+13.4** strong |
| Gaussian 30 %, ClusterFedAvg | +0.5 | -0.1 | -4.0 | **+12.8** strong |

- **Why reword.** At 20 % it is clear on all four datasets and on both scales. At 30 % it carries no claim on any: no clear direction on 5G-NIDD and CIFAR-10, collapsed runs on ToN-IoT and Fashion-MNIST (on ToN-IoT even the smallest possible value, +13.5, is clear but weak). On the images both arms are then below 15 %.
- **By share:** at 10 % only on the images.
- **By dataset:** CIFAR-10 is weak in points, rests on models that are weak without attack, and ends at 5.9 % macro-F1. In percent it is strong.
- **By attack:** random flip is not completely empty. There are small claims on ToN-IoT at 30 % (+6.9 weak) and on Fashion-MNIST at 20 and 10 % (+4.2 weak and +2.2 strong), and none elsewhere (CIFAR-10 -5.3 at 30 %, no claim). Gaussian noise: only Fashion-MNIST (+12.8 strong).
- **By method:** HeteroFL points the same way at 20 % (+16.3 not clear, one run collapsed, +15.0 weak, +39.1 strong). So this is not special to separate models, and we do not know the cause.
- **The gap was partly there before:** without attack ClusterFedAvg is already 16.5, 6.6, 18.2 and 11.9 points lower.
- **Selection:** 20 % was stressed after the IDS results, although 30 % is registered. No claim at 30 % is about sign flip.
- **Abstract (owner):** "With non-IID data and 20 % sign-flipping clients, ClusterFedAvg, which trains one separate model per size, lost 11 to 33 points more macro-F1 than FedAvg of the same sizes on all four datasets."
- **Results:** "At the registered 30 % there was no clear direction or runs collapsed. At 20 %, which we stress after seeing the results, ClusterFedAvg lost 25.0, 20.6, 10.8 and 33.0 points more than FedAvg of the same sizes (5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST). It started lower and ended at 42.3, 33.0, 5.9 and 9.4 % macro-F1."

## Message 4: the damage is unequal between the sizes, and it can last. Reword as two sentences

Same two arms, sign flip. Exploratory; what is left per run is registered secondary.

**Unequal:** gap between the worst and the best size, ClusterFedAvg in HSM minus FedAvg in HS.

| | Dataset | Points, strength | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Claim | Macro-F1 under attack |
|---|---|---|---|---|---|---:|
| Sign flip 10 % | 5G-NIDD | **+33.7** [17.4, 50.0] strong | +19.3 +19.3 +43.0 +42.9 +44.0 | **+47.2** [25.6, 68.9] strong | yes | 57.8 and 87.2 |
| Sign flip 10 % | 5G-NIDD, without the pair | **+31.5** [15.9, 47.1] strong | +12.8 +25.0 +43.2 +40.4 +36.0 | **+47.6** [21.8, 73.3] strong | yes | - |
| Sign flip 10 % | ToN-IoT | **+14.1** [6.1, 22.1] strong | +18.0 +19.6 +5.0 +9.5 +18.3 | **+19.1** [8.5, 29.7] strong | yes | 60.8 and 75.2 |
| Sign flip 10 % | CIFAR-10 | **+14.2** [5.6, 22.8] strong | +19.5 +8.7 +23.5 +11.6 +7.9 | **+48.6** [20.0, 77.3] strong | yes | 16.1 and 47.2 |
| Sign flip 10 % | Fashion-MNIST | **+37.8** [25.8, 49.8] strong | +51.0 +34.6 +38.2 +40.9 +24.4 | **+54.7** [43.0, 66.5] strong | yes | 22.7 and 71.7 |
| Sign flip 20 % | 5G-NIDD | **+49.3** [43.4, 55.2] strong | +52.8 +52.9 +41.3 +48.8 +50.6 | **+64.9** [52.6, 77.3] strong | yes | 42.3 and 83.9 |
| Sign flip 20 % | 5G-NIDD, without the pair | **+46.6** [33.9, 59.2] strong | +38.8 +64.2 +45.3 +40.7 +43.8 | **+66.6** [53.6, 79.6] strong | yes | - |
| Sign flip 20 % | ToN-IoT | **+31.3** [7.2, 55.4] weak | +34.2 +53.5 +2.6 +23.9 +42.5 | **+42.3** [10.9, 73.7] weak | yes | 33.0 and 60.2 |
| Sign flip 20 % | CIFAR-10 | **+11.7** [10.6, 12.7] strong | +12.9 +11.7 +10.6 +11.4 +11.8 | +14.1 [-4.7, 32.9] | no: percent | **5.9** and 34.8 |
| Sign flip 20 % | Fashion-MNIST | +9.9 [-0.0, 19.9] | +10.7 +0.8 +18.3 +17.1 +2.8 | +8.4 [-9.0, 25.8] | not clear | **9.4** and 54.3 |
| Sign flip 30 % | 5G-NIDD | **+36.0** [8.7, 63.2] weak | +13.5 +10.9 +48.6 +57.4 +49.5 | **+37.6** [0.8, 74.3] weak | yes | 29.2 and 59.5 |
| Sign flip 30 % | 5G-NIDD, without the pair | +33.0 [0.3, 65.8] | -4.1 +14.4 +48.8 +53.8 +52.3 | +37.4 [-4.2, 78.9] | not clear | - |
| Sign flip 30 % | ToN-IoT | finished seeds: +21.7, +10.6, +23.7 | - - +21.7 +10.6 +23.7 | finished seeds: +31.6, +10.7, +35.7 | collapsed runs | 18.2 (n = 3) and 40.1 |
| Sign flip 30 % | CIFAR-10 | +8.4 [-0.5, 17.3] | +0.1 +12.5 +18.2 +3.8 +7.3 | -0.0 [-3.5, 3.4] | not clear | **2.3** and **12.8** |
| Sign flip 30 % | Fashion-MNIST | finished seeds: +5.1, +18.3, -2.7, +21.1 | +5.1 - +18.3 -2.7 +21.1 | finished seeds: -5.9, +3.6, -5.9, -3.5 | collapsed runs | **3.3** (n = 4) and **11.4** |

**Can last:** difference in the damage left in the late rounds (225-256 on IDS, 161-192 on the images). For the late rounds there are no numbers without the pair.

| | Dataset | Points, strength | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Claim | Macro-F1 in the late rounds |
|---|---|---|---|---|---|---:|
| Sign flip 10 % | 5G-NIDD | +2.5 [-8.6, 13.7] | -1.2 -7.8 +11.7 +12.2 -2.2 | +2.5 [-11.2, 16.2] | not clear | 77.9 and 93.9 |
| Sign flip 10 % | ToN-IoT | +0.3 [-1.5, 2.1] | -1.6 -0.4 +2.1 +0.2 +1.2 | +0.4 [-1.7, 2.5] | not clear | 84.3 and 89.8 |
| Sign flip 10 % | CIFAR-10 | **+17.6** [3.4, 31.8] weak | +7.0 +10.7 +15.4 +36.6 +18.2 | **+40.3** [8.5, 72.0] moderate | yes | 28.5 and 63.6 |
| Sign flip 10 % | Fashion-MNIST | **+31.9** [21.1, 42.8] strong | +42.3 +21.7 +24.4 +37.7 +33.6 | **+45.9** [31.4, 60.4] strong | yes | 37.2 and 84.9 |
| Sign flip 20 % | 5G-NIDD | **+9.8** [3.4, 16.2] strong | +2.4 +13.1 +14.9 +12.1 +6.7 | **+12.2** [4.5, 19.8] strong | yes | 70.0 and 93.3 |
| Sign flip 20 % | ToN-IoT | +16.4 [-1.3, 34.0] | +26.5 +27.5 +0.4 +1.3 +26.2 | +19.4 [-1.4, 40.3] | not clear | 68.0 and 89.5 |
| Sign flip 20 % | CIFAR-10 | **+30.6** [25.3, 36.0] strong | +31.3 +24.5 +28.4 +35.6 +33.3 | **+69.7** [54.6, 84.7] strong | yes | **13.8** and 61.9 |
| Sign flip 20 % | Fashion-MNIST | **+42.4** [36.1, 48.7] strong | +51.1 +41.4 +37.7 +40.7 +41.2 | **+61.5** [55.5, 67.5] strong | yes | 25.1 and 83.2 |
| Sign flip 30 % | 5G-NIDD | **+16.2** [9.8, 22.5] strong | +16.0 +22.4 +9.0 +14.2 +19.2 | **+20.6** [12.2, 29.0] strong | yes | 61.9 and 91.5 |
| Sign flip 30 % | ToN-IoT | finished seeds: +43.2, +3.5, +25.3 | - - +43.2 +3.5 +25.3 | finished seeds: +52.5, +4.0, +31.6 | collapsed runs | 60.0 (n = 3) and 89.9 |
| Sign flip 30 % | CIFAR-10 | +15.1 [-22.5, 52.8] | -15.2 +41.7 +31.1 +38.3 -20.3 | +49.0 [-7.4, 105.4] | not clear | **2.5** and 35.2 |
| Sign flip 30 % | Fashion-MNIST | finished seeds: +2.9, +20.6, +60.6, -5.4 | +2.9 - +20.6 +60.6 -5.4 | finished seeds: +16.6, +48.8, +83.1, +12.3 | collapsed runs | **4.1** (n = 4) and 45.6 |

| Runs with 10 points or more left, of the finished runs | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---:|---:|---:|---:|
| Sign flip 10 %, HOM FedAvg | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 10 %, HM ClusterFedAvg | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 10 %, HS FedAvg | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 10 %, HSM ClusterFedAvg | 2 of 5 | 0 of 5 | 4 of 5 | 5 of 5 |
| Sign flip 20 %, HOM FedAvg | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 20 %, HM ClusterFedAvg | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 20 %, HS FedAvg | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 20 %, HSM ClusterFedAvg | 3 of 5 | 3 of 5 | 5 of 5 | 5 of 5 |
| Sign flip 30 %, HOM FedAvg | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 30 %, HM ClusterFedAvg | 0 of 5 | 1 of 5 | 0 of 5 | 0 of 5 |
| Sign flip 30 %, HS FedAvg | 1 of 5 | 0 of 5 | 3 of 5 | 4 of 5 |
| Sign flip 30 %, HSM ClusterFedAvg | 5 of 5 | 2 of 3 | 5 of 5 | 4 of 4 |

Other attacks:

| | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| Gap, Random flip 30 % | +15.3 | +7.1 | **+4.9** strong, no claim | +6.0 |
| Gap, Random flip 20 % | -0.4 | +2.4 | +7.1 | +4.6 |
| Gap, Random flip 10 % | +1.1 | **+6.7** weak | +3.2 | +2.5 |
| Gap, Gaussian 30 % | +5.1 | +1.9 | +3.9 | +5.2 |
| Left, Random flip 30 % | -1.4 | +0.3 | -0.2 | -0.8 |
| Left, Random flip 20 % | -2.1 | +0.3 | -1.4 | -0.5 |
| Left, Random flip 10 % | -1.8 | +0.6 | -0.3 | +0.5 |
| Left, Gaussian 30 % | -1.8 | -0.1 | +1.1 | +2.4 |

- **Why two sentences.** The gap holds at 10 % on all four, strong on both scales, and without the pair. At 20 % it carries a claim on IDS only, because on the images all sizes are near the bottom. What is left holds at 20 % on three datasets, at 10 % on the images only.
- **By dataset:** ToN-IoT is not clear in what is left at 20 % (three seeds keep about 26 points more, two about 1).
- **By attack:** with random flip or Gaussian noise neither half carries a claim, except the gap on ToN-IoT at 10 % random flip (+6.7 weak).
- **By method:** only ClusterFedAvg is used. On 5G-NIDD distillation narrows the gap by 49 points at 20 %. On the images it does not at 20 %.
- **FedAvg at 30 %** also stays damaged in 3 and 4 of 5 image runs, on IDS in 1 and 0 of 5.
- **The image learning rate falls,** so recovery times are not general (rule 13).
- **Selection:** 10 % for the gap was chosen after the image results. The frozen IDS number is the one at 20 %.
- **Abstract (owner):** "The damage was very unequal between the model sizes, and in 16 of 20 runs with 20 % attackers at least 10 points remained long after the attack, against none with FedAvg." The 16 are 3, 3, 5 and 5 of five, and the results give these four counts. It is a count, not a mean, and the only place where the four datasets are added up (owner). The late rounds differ between IDS (225-256) and images (161-192).
- **Results:** "At 10 %, chosen after seeing the results because the gap can be read there on all four datasets, the damage of the worst and the best size lay 33.7, 14.1, 14.2 and 37.8 points further apart than with FedAvg. At 20 %, 3 of 5 runs on each intrusion dataset and 5 of 5 on each image dataset still had at least 10 points of damage long after the attack, against none of 5 with FedAvg on every dataset."

## Message 5: what server training does depends on the dataset. Keep, name attack and condition

FedDF or DC-FL (our own method) minus ClusterFedAvg, HM, random flip 30 %. Registered main.

| | Dataset | Points, strength | Seeds 42, 211, 307, 509, 701 | In % of the clean score | Claim | Macro-F1 under attack |
|---|---|---|---|---|---|---:|
| Random flip 30 %, FedDF | 5G-NIDD | **+6.4** [1.8, 11.1] weak | +4.7 +9.4 +7.5 +9.9 +0.8 | **+6.7** [2.0, 11.4] weak | yes | 81.1 and 85.9 |
| Random flip 30 %, FedDF | 5G-NIDD, without the pair | **+9.0** [3.4, 14.7] strong | +7.7 +14.4 +11.6 +9.4 +2.2 | **+9.4** [3.7, 15.1] strong | yes | - |
| Random flip 30 %, FedDF | ToN-IoT | **-8.5** [-11.8, -5.1] strong | -7.5 -6.9 -13.1 -8.3 -6.6 | **-9.1** [-12.6, -5.5] strong | yes | 91.5 and 82.8 |
| Random flip 30 %, FedDF | CIFAR-10 | **-3.5** [-4.3, -2.8] strong | -3.0 -4.3 -3.0 -4.1 -3.3 | **-4.4** [-5.4, -3.4] strong | yes | 67.7 and 65.4 |
| Random flip 30 %, FedDF | Fashion-MNIST | **-8.5** [-9.9, -7.2] strong | -9.5 -7.9 -9.8 -7.1 -8.3 | **-9.3** [-10.8, -7.8] strong | yes | 87.1 and 79.0 |
| Random flip 30 %, DC-FL | 5G-NIDD | **+9.8** [4.4, 15.1] strong | +9.7 +8.5 +8.6 +16.9 +5.1 | **+9.9** [4.3, 15.5] strong | yes | 79.8 and 85.9 |
| Random flip 30 %, DC-FL | 5G-NIDD, without the pair | **+11.7** [7.7, 15.6] strong | +11.7 +11.0 +11.9 +16.3 +7.3 | **+11.8** [7.8, 15.8] strong | yes | - |
| Random flip 30 %, DC-FL | ToN-IoT | **-4.1** [-6.4, -1.9] strong | -3.7 -3.7 -4.2 -7.0 -2.0 | **-4.5** [-6.9, -2.0] strong | yes | 87.2 and 82.8 |
| Random flip 30 %, DC-FL | CIFAR-10 | **-2.2** [-2.5, -1.8] strong | -1.9 -2.5 -2.1 -1.8 -2.5 | **-2.9** [-3.3, -2.4] strong | yes | 67.1 and 65.4 |
| Random flip 30 %, DC-FL | Fashion-MNIST | **-5.5** [-7.4, -3.7] strong | -6.0 -5.6 -6.8 -3.0 -6.3 | **-6.1** [-8.1, -4.0] strong | yes | 84.7 and 79.0 |

Other attacks and conditions:

| | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| HM, Sign flip 30 %, FedDF | +0.3 | +3.2 | **-1.2** weak, no claim | -0.1 |
| HM, Sign flip 30 %, DC-FL | **+3.7** weak | -3.6 | **-2.1** moderate | **-1.3** strong |
| HM, Sign flip 20 %, FedDF | +1.2 | -0.0 | -0.1 | +0.0 |
| HM, Sign flip 20 %, DC-FL | **+3.2** weak | **-0.5** weak | **-0.7** weak | **-0.3** strong |
| HM, Sign flip 10 %, FedDF | -0.2 | -0.1 | -0.0 | +0.0 |
| HM, Sign flip 10 %, DC-FL | +0.8 | **-0.3** weak | -0.3 | **-0.1** weak |
| HM, Random flip 20 %, FedDF | **+10.2** strong | **-4.3** strong | -1.5 | **-3.1** strong |
| HM, Random flip 20 %, DC-FL | **+10.3** strong | -2.6 | **-1.2** strong | **-2.4** strong |
| HM, Random flip 10 %, FedDF | **+8.0** moderate | -0.6 | -0.4 | **-0.4** strong |
| HM, Random flip 10 %, DC-FL | **+8.1** moderate | -0.3 | **-0.6** strong | **-0.4** strong |
| HM, Gaussian 30 %, FedDF | +0.4 | -0.1 | -0.3 | -0.8 |
| HM, Gaussian 30 %, DC-FL | +1.9 | -0.1 | **-5.8** strong | **-5.5** strong |
| HSM, Sign flip 30 %, FedDF | -1.8 | 2 seeds collapsed | 4 seeds collapsed | 3 seeds collapsed |
| HSM, Sign flip 30 %, DC-FL | -7.1 | 2 seeds collapsed | 1 seeds collapsed | 3 seeds collapsed |
| HSM, Sign flip 20 %, FedDF | -3.4 | 1 seeds collapsed | **+7.2** strong, no claim | **+12.6** strong, no claim |
| HSM, Sign flip 20 %, DC-FL | -10.2 | **-23.5** strong | +2.6 | +3.5 |
| HSM, Sign flip 10 %, FedDF | -12.8 | **+12.1** moderate | +8.4 | **+19.6** strong |
| HSM, Sign flip 10 %, DC-FL | -0.8 | **-8.5** weak | +1.7 | -5.5 |
| HSM, Random flip 30 %, FedDF | +5.7 | -2.5 | +3.8 | -6.4 |
| HSM, Random flip 30 %, DC-FL | +10.4 | -3.2 | +1.8 | -4.6 |
| HSM, Random flip 20 %, FedDF | +6.7 | -2.3 | +2.7 | -2.4 |
| HSM, Random flip 20 %, DC-FL | +12.3 | -4.4 | +4.3 | -1.1 |
| HSM, Random flip 10 %, FedDF | +6.1 | -2.8 | +0.1 | -0.6 |
| HSM, Random flip 10 %, DC-FL | +11.4 | **-5.4** strong | +1.0 | -2.1 |
| HSM, Gaussian 30 %, FedDF | +5.3 | -0.3 | **+6.1** strong, no claim | +6.3 |
| HSM, Gaussian 30 %, DC-FL | -1.9 | -1.1 | **+2.8** weak, no claim | -2.9 |

| | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| Left, HM, random flip 30 %, FedDF | +1.9 | +0.1 | **+2.1** strong | **+0.3** weak |
| Left, HM, random flip 30 %, DC-FL | **+2.4** weak | -0.1 | +0.1 | -0.0 |

**Collapses, beside the message:**

| Collapsed runs of five, HSM | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---:|---:|---:|---:|
| Sign flip 30 %, ClusterFedAvg | 0 | 2 | 0 | 1 |
| Sign flip 30 %, FedDF | 0 | 1 | 4 | 4 |
| Sign flip 30 %, DC-FL | 0 | 1 | 2 | 3 |
| Sign flip 30 %, HeteroFL | 0 | 2 | 0 | 1 |
| Sign flip 30 %, FedRolex | 0 | 2 | 0 | 0 |
| Sign flip 20 %, ClusterFedAvg | 0 | 0 | 0 | 0 |
| Sign flip 20 %, FedDF | 0 | 1 | 0 | 0 |
| Sign flip 20 %, DC-FL | 0 | 0 | 0 | 0 |
| Sign flip 20 %, HeteroFL | 0 | 1 | 0 | 0 |
| Sign flip 20 %, FedRolex | 0 | 2 | 0 | 0 |

- **Why keep.** All eight results carry a claim. Three datasets point one way and 5G-NIDD the other. Without the pair 5G-NIDD becomes stronger, not weaker (FedDF +9.0, DC-FL +11.7, both strong).
- **By attack:** for sign flip in HM the differences are at most 3.7 points. At 30 % DC-FL loses clearly less on the images and more on 5G-NIDD (weak). With Gaussian noise only DC-FL helps, on the images (-5.8 and -5.5).
- **By condition:** with non-IID data no random-flip result at 30 % is clear. FedDF even loses more at 10 % sign flip on ToN-IoT (+12.1) and Fashion-MNIST (+19.6). DC-FL loses less at 20 % on ToN-IoT (-23.5 strong).
- **After the attack** the help is gone. FedDF leaves 2.1 (CIFAR-10) and 0.3 points (Fashion-MNIST) more than ClusterFedAvg. On 5G-NIDD DC-FL still leaves 2.4 points more (weak).
- **Collapses on the images at 30 % sign flip in HSM, of ten runs:** FedDF 8, DC-FL 5, ClusterFedAvg 1. On ToN-IoT it is 1, 1 and 2 of five, on 5G-NIDD none. We found no sign that their models grew faster (five seeds, wide intervals). They stopped at shorter models than ClusterFedAvg in the same dataset and seed in 12 of 13 cases. Ending early more often is a practical disadvantage.
- **Not a like-for-like comparison:** both server methods use trusted data that ClusterFedAvg does not have.
- **Selection:** random flip was named after the IDS results. It is one of the registered main attacks.
- **Abstract (owner):** "With IID data and random label flips, server-side training with FedDF and with our own method DC-FL reduced the damage on three datasets and increased it on 5G-NIDD."
- **Results:** "Against ClusterFedAvg, FedDF changed the damage by +6.4, -8.5, -3.5 and -8.5 points, and our own method DC-FL by +9.8, -4.1, -2.2 and -5.5 (5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST). With non-IID data and 30 % sign flip on the images, 8 of 10 FedDF runs and 5 of 10 DC-FL runs collapsed, against 1 of 10 with ClusterFedAvg."

## I2: what holds where

Clear results in the direction named. "Holds" for macro-F1 differences means a claim on both scales unless the line says otherwise.

| | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| Damage itself, HOM FedAvg, Sign flip 30 % | **+2.8** strong | **+3.4** strong | **+11.1** strong | **+2.4** strong |
| Damage itself, HOM FedAvg, Random flip 30 % | **+5.9** strong | **+10.3** strong | **+10.6** strong | **+12.0** strong |
| Damage itself, HOM FedAvg, Gaussian 30 % | -0.4 | -0.0 | **+28.9** strong | **+7.7** strong |
| Both kinds minus their sum, Sign flip 30 %, ClusterFedAvg | +13.8 | 2 seeds collapsed | -11.8 | 1 seeds collapsed |
| Both kinds minus their sum, Sign flip 20 %, ClusterFedAvg | **+25.7** strong | **+20.4** moderate | **+9.5** weak | **+32.5** strong |
| Both kinds minus their sum, Sign flip 10 %, ClusterFedAvg | +13.2 | +7.8 | **+12.4** weak | **+36.8** strong |
| Growth of the extra damage of ClusterFedAvg, Sign flip 30 % | +15.3 | 2 seeds collapsed | -1.6 | 1 seeds collapsed |
| Growth of the extra damage of ClusterFedAvg, Sign flip 20 % | **+21.9** strong | **+20.0** strong | **+14.1** strong | **+16.0** strong, no claim |
| Growth of the extra damage of ClusterFedAvg, Sign flip 10 % | +10.2 | **+6.3** weak | **+14.6** strong | **+23.4** strong |
| Gap in HSM, Sign flip 20 %, HeteroFL minus ClusterFedAvg | **-23.2** strong | 1 seeds collapsed | +1.4 | -2.0 |
| Gap in HSM, Sign flip 20 %, FedDF minus ClusterFedAvg | **-49.0** strong | 1 seeds collapsed | -0.5 | -7.8 |
| Gap in HSM, Sign flip 20 %, DC-FL minus ClusterFedAvg | **-49.3** strong | **-25.0** weak | -3.5 | -0.2 |
| Gap in HSM, Sign flip 10 %, HeteroFL minus ClusterFedAvg | **-27.2** strong | -2.0 | +0.3 | -17.2 |
| Gap in HSM, Sign flip 10 %, FedDF minus ClusterFedAvg | **-33.8** strong | **-13.2** weak | +3.5 | **-21.7** strong |
| Gap in HSM, Sign flip 10 %, DC-FL minus ClusterFedAvg | -24.6 | -9.5 | +2.5 | -9.7 |

| Clean macro-F1, no attack | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| HS minus HOM, FedAvg | -3.6 | **-10.7** strong | **-25.4** strong | **-12.5** strong |
| HM HeteroFL minus HOM | -2.0 | -0.3 | **-3.6** strong | **-1.4** strong |
| HM FedRolex minus HOM | **-14.8** strong | **-23.1** strong | **-22.1** strong | **-13.1** strong |
| HM ClusterFedAvg minus HOM | -0.4 | -0.1 | **-1.7** strong | **-0.5** strong |
| HSM HeteroFL minus HS | **-11.8** strong | **-6.9** strong | **-15.1** strong | **-10.1** strong |
| HSM FedRolex minus HS | **-24.8** strong | **-27.2** strong | **-24.8** strong | **-26.5** strong |
| HSM ClusterFedAvg minus HS | **-16.5** strong | **-6.6** strong | **-18.2** strong | **-11.9** strong |
| HM FedDF minus ClusterFedAvg | +1.6 | +0.2 | **-1.3** strong | **-0.4** strong |
| HM DC-FL minus ClusterFedAvg | **+3.7** weak | +0.3 | **-0.5** strong | **+0.2** strong |

| Finding | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| **On all four** | | | | |
| Non-IID data add damage, sign flip 30 % (message 1) | yes, moderate | yes | yes | yes |
| ClusterFedAvg adds damage in HSM, sign flip 20 % (message 3) | yes | yes, moderate | yes, weak | yes |
| Wider gap between the sizes, sign flip 10 % (message 4) | yes | yes | yes | yes |
| Both kinds cost more than their sum, ClusterFedAvg, sign flip 20 % | yes | yes, moderate | yes, weak | yes |
| That extra damage grows during the attack, sign flip 20 % | yes | yes | yes | points only |
| FedRolex adds damage with IID data, sign flip 30 % | yes, moderate | yes | yes | yes |
| Clean score of HeteroFL, FedRolex and ClusterFedAvg is lower than FedAvg in HSM; FedRolex also in HM | yes | yes | yes | yes |
| FedAvg in HS at 20 % sign flip: no run keeps 10 points | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| **On three** | | | | |
| Server training helps, HM, random flip 30 % (message 5) | **opposite** | yes | yes | yes |
| ClusterFedAvg leaves more damage, sign flip 20 % (message 4) | yes | not clear | yes | yes |
| Non-IID data add damage, sign flip 20 % | not clear | yes | yes | yes |
| Runs collapse, only HSM with sign flip | none | 12 | 6 | 9 |
| **Only on IDS** | | | | |
| Wider gap between the sizes at 20 % | yes | yes, weak | points only | not clear |
| Gaussian noise does no clear damage to FedAvg with IID data | yes | yes | no, +28.9 | no, +7.7 |
| **Only on the images** | | | | |
| Mixed sizes add damage with IID data under Gaussian noise, all three methods | no | ClusterFedAvg +0.2, clear but without practical meaning | yes | yes |
| ClusterFedAvg adds damage in HSM already at 10 % sign flip | not clear | not clear | yes, weak | yes |
| It leaves more damage already at 10 % | not clear | not clear | yes, weak | yes |
| FedAvg in HS keeps damage after 30 % sign flip in most runs | 1 of 5 | 0 of 5 | 3 of 5 | 4 of 5 |
| DC-FL loses less under Gaussian noise, HM | no | no | yes | yes |
| **On one dataset** | | | | |
| Server training adds damage, random flip, HM | **yes** | no | no | no |
| Distillation narrows the gap strongly at 20 % sign flip, both methods | **yes, -49** | DC-FL weak | no | no |
| HeteroFL adds damage in HSM at the registered 30 % sign flip | **yes, moderate** | collapsed | not clear | collapsed |
| Non-IID data add damage under random flip 30 % | not clear | not clear | **yes** | not clear |
| Non-IID data add damage under Gaussian noise | no | no | no | **yes, +3.6** |
| ClusterFedAvg adds damage in HSM under Gaussian noise | no | no | no | **yes, +12.8** |
| **On none** | | | | |
| ClusterFedAvg adds damage in HSM at the registered 30 % sign flip | not clear | collapsed | not clear | collapsed |
| Non-IID data add damage at 10 % sign flip | not clear | not clear | not clear | not clear |

"Not clear" never means "no effect". "Only on IDS" and "only on the images" describe these two datasets each, not the whole domain: classes, models, learning rate and number of rounds differ at the same time.

## Main figures: four (accepted by the owner, 26 December)

| No. | Shows | Message | State |
|---|---|---|---|
| 1 | Extra damage of non-IID data (HS minus HOM) and of mixed sizes (HM minus HOM, three methods) under sign and random flip at 30 %, four datasets, with intervals and single seeds. Gaussian noise as a third row | 1 and 2 | New drawing from existing numbers. Replaces `fig_main_heterogeneity.png` (IDS only) and `fig_core_images.png` (images only) |
| 2 | Macro-F1 without and under sign flip, FedAvg in HS beside ClusterFedAvg in HSM, 30 % (registered) next to 20 %, four datasets, extra damage in points and percent | 3 | **Ready:** `fig_message3.png` |
| 3 | Left: gap between the sizes at 10 %, four datasets, single seeds. Right: damage over the rounds at 20 % for both arms, four datasets, with the end of the attack marked | 4 | New drawing from the parts of `fig_f_images.png` (a), `fig_g_images.png` and `fig_g2_recovery.png` |
| 4 | FedDF and DC-FL minus ClusterFedAvg, HM, random flip 30 %, four datasets, 5G-NIDD with and without the pair. Beside it the collapsed runs at 30 % sign flip in HSM | 5 | New drawing. Replaces `fig_h2_images.png` in the main text |

If only three fit, leave out figure 4: its eight numbers and the collapses fit in a small table. All other figures go to the appendix. `fig_c5_images.png` was planned for the main text beside message 3 (Block 4). With these four it would move to the appendix, because figure 3 already shows the sizes. **The owner agreed: `fig_c5_images.png` goes to the appendix, and figure 4 stays a figure.** The three new ones are drawn after Block 13, in one style, readable at the journal's column width.

## Speaks against it

(1) The four datasets share their draws, so "on all four" is one test of the splits, not four. (2) Three of the five messages concern sign flip in HS and HSM and share many runs. (3) Messages 3 and 4 compare the same two arms and are not independent of each other. (4) Percent on IDS was never registered. (5) "Little" in message 2 and "far more" in message 1 are words for sizes we saw. No limit was fixed before.

**Do not write:** "confirmed on four independent datasets", "mixed sizes have no effect with IID data", "server training protects", "mixed sizes lower the threshold for poisoning", or any mean over the four datasets.

**IDS, one line.** Messages 1 and 3 (20 %): same direction. Message 2: same size, but clearer on the images, and Gaussian noise is different. Message 4: same at 10 % for the gap; what is left is the same at 20 %, except that ToN-IoT is not clear. Message 5: ToN-IoT the same, 5G-NIDD the opposite.

# Block 13: what it means (J1, J3, J4) and the closing tables

No new number was computed from our runs. IDS and images are covered together. **Accepted by the owner on 26 December.**

## J1. Published work

**How it was read.** Twelve papers. Passages and tables of eight were checked in the paper's own text (arXiv PDF): Fang, Tolpegin, Zawad, Sturluson, Park, Ferrag, Zhang 2025 (benchmark), Assumpcao. Four were read through an automatic summary of their full text: Roux, Yu, Cheng, Zhang 2025b. **Check a number of those four in the paper before it goes into ours.** "Not found" means: not in our searches of 26 December (web and a machine-learning paper index). It does not mean that it does not exist.

| Message | Agrees | Disagrees | New, as far as we found |
|---|---|---|---|
| 1. Non-IID data, sign flip | [Fang et al. 2020](https://doi.org/10.48550/arXiv.1911.11815), [Ferrag et al. 2023](https://doi.org/10.48550/arXiv.2303.11745) | [Zhang et al. 2025](https://doi.org/10.48550/arXiv.2502.03801) in its text, not in its table. [Zawad et al. 2021](https://doi.org/10.48550/arXiv.2102.00655) for backdoors, in part | The same comparison on two domains, against a clean run of the same seed |
| 2. Mixed sizes, IID data | **Not found** | [Park and Joe-Wong 2024](https://doi.org/10.48550/arXiv.2406.09877) argue the other way, with another comparison | The comparison with FedAvg of the same sizes |
| 3. One model per size, non-IID | **Not found** | **Not found** | The result |
| 4a. Unequal between sizes | **Not found** | **Not found** | The result |
| 4b. Can last | [Assumpcao and Villas 2024](https://doi.org/10.48550/arXiv.2511.02797), in one sentence. [Tolpegin et al. 2020](https://doi.org/10.48550/arXiv.2007.08432) fit our IID result | **Not found** | That it goes with separate models and non-IID data |
| 5. Server training | [Roux et al. 2025](https://doi.org/10.48550/arXiv.2402.12265), [Yu et al. 2024](https://doi.org/10.48550/arXiv.2401.17746) (it helps) | [Sturluson et al. 2021](https://doi.org/10.48550/arXiv.2112.01405) (it does not help) | Both directions in one study |

**Message 1.**
- [Fang et al. 2020](https://doi.org/10.48550/arXiv.1911.11815): on MNIST, with 100 clients and 20 attackers, the error of all attacks rises with the degree of non-IID data, except their own attacks on Krum. The error without attack rises too. They use robust aggregation rules, not plain averaging, and no sign flip.
- [Ferrag et al. 2023](https://doi.org/10.48550/arXiv.2303.11745): intrusion detection, label poisoning. Accuracy falls from 94.93 to 85.98 % with IID data and from 94.18 to 30.04 % with non-IID data. This is the closest result to ours in the IDS domain, but 7 of 10 clients attack.
- [Zhang et al. 2025](https://doi.org/10.48550/arXiv.2502.03801) write that sign flipping is **more** effective with IID data. Their own Table 4 does not show that. Taking the column without attack minus the sign-flip column, the loss is 45.4 (IID) and 51.4 (non-IID), 17.1 and 34.8 on MNIST, 16.9 and 18.1, 17.5 and 15.4 on CIFAR-10. So it is larger with non-IID data in three of four rows. The subtraction is ours. The values are means over many defences with a milder split (Dirichlet 0.5), so they do not measure an undefended system. **Cite both the sentence and the table.**
- [Zawad et al. 2021](https://doi.org/10.48550/arXiv.2102.00655): a backdoor succeeds less often as heterogeneity grows, but the authors call heterogeneity more a curse than a help, because timing and disguise get easier. Another attack with another goal, so no contradiction.

**Message 2.** [Park and Joe-Wong 2024](https://doi.org/10.48550/arXiv.2406.09877) say that mixed architectures are vulnerable because some weights are updated by few clients, and that an attacker can choose the largest model. They shuffle labels at 0, 1 and 20 % of the clients and compare mixed methods with each other. We found no FedAvg with one common size under attack in the paper, so it does not show that mixed sizes are worse than equal ones. In our study attackers are spread equally over the sizes, so every part of the model has the same share. That could be why we see little. We did not test it.

**Message 3.** Nothing comparable found. [Cheng et al. 2021](https://doi.org/10.48550/arXiv.2110.11027) attack clients with different ResNets and find large losses for FedMD and FedGKT and small ones for their own method. They have no FedAvg of the same sizes and other attacks. [Zhang et al. 2025b](https://doi.org/10.48550/arXiv.2508.03579) name mixed architectures as a security problem, propose a defence, and do not report attack damage for equal against mixed models.

**Message 4.** Nothing found on damage per model size. On recovery, [Tolpegin et al. 2020](https://doi.org/10.48550/arXiv.2007.08432) stop label flipping after round 75 on CIFAR-10 and Fashion-MNIST with IID data: the source recall returns quickly and the end result is about the same. This fits our 0 of 360 random-flip runs with 10 points left. [Assumpcao and Villas 2024](https://doi.org/10.48550/arXiv.2511.02797) write that training may fail to recover after a severe attack even after several rounds without one. Their system has 12 clients and one attacker, on synthetic data. They give no number for it.

**Message 5. The published results point both ways, like ours.**
- For: [Roux et al. 2025](https://doi.org/10.48550/arXiv.2402.12265) find distillation on shared predictions much more resilient than FedAvg, with IID data. Their clients send predictions and not models, so it is not FedDF. [Yu et al. 2024](https://doi.org/10.48550/arXiv.2401.17746) find FedDF the most resistant of three distillation methods on MNIST, also to label flipping. They have no FedAvg.
- Against: [Sturluson et al. 2021](https://doi.org/10.48550/arXiv.2112.01405), MNIST, 30 clients, 10 of them flip labels: test error 17.3 % with FedAvg and 65.2 % with FedDF (IID data). The spread over seeds is very large (28.7 for FedDF). FedDF averages logits, and they find that a median works far better. All their attackers use the same wrong label, ours use random ones.

**Safe sentence:** "Earlier work found stronger poisoning with non-IID data, and mixed results for server-side distillation. We found no study that compares poisoning damage between mixed model sizes and FedAvg of the same sizes, or that reports the damage for each model size." **Do not write:** "We are the first", or "contrary to the literature".

**Still to read before citing (not used here):** "Practical Poisoning Attacks with Limited Byzantine Clients in Clustered Federated Learning" (Vo et al. 2025). Only the abstract was open. It is about clusters of clients and could matter for message 3.

## J3. Practical advice

Only what follows directly from a clear result. No defence was tested, so none of it is advice on how to protect a system.

| Advice | Follows from | Limit |
|---|---|---|
| **Test poisoning with non-IID data, not only with IID data.** An IID test would miss most of the sign-flip damage | Message 1: +27.0 to +65.8 points, clear on all four | One non-IID level, 30 % attackers |
| **Report the damage of every model size, not only the mean** | Message 4: wider gap by 14.1 to 37.8 points, strong on all four | ClusterFedAvg, sign flip 10 %, chosen after seeing the results |
| **Before using one separate model per size on non-IID data, compare it under attack with FedAvg of the same sizes** | Message 3: +10.8 to +33.0 points at 20 %, clear on all four | Exploratory emphasis. HeteroFL points the same way, so we name no better method |
| **Do not assume that the model recovers once the attackers are gone. Measure it** | Message 4: 10 points or more left in 3, 3, 5 and 5 of five runs, 0 of 5 with FedAvg everywhere | Late rounds only. The falling image learning rate slows recovery |
| **Do not count on server training as protection. Test it on your own data** | Message 5: it helps on three datasets and hurts on 5G-NIDD, all eight on both scales | Random flip, IID data. FedDF and DC-FL only |
| **Show the clean score, the damage and the score under attack together** | On IDS FedRolex loses clearly less in 11 comparisons, but its score under attack is clearly higher in only 2 and lower in 7 | A count, exploratory |

**No advice follows on:** which method to choose, how many attackers are tolerable, which size to protect, or watching the length of the models (growth is exploratory, and no detector was tested).

## J4. Limits, both domains

| Limit | IDS | Images | What it means |
|---|---|---|---|
| **Same five draws** | yes | yes | Agreement across datasets is not independent confirmation of anything that depends on the split |
| **Five seeds** | yes | yes | Wide intervals. "Not clear" is not "no effect" |
| **Comparisons share runs** | yes | yes | Clear results cannot be counted as separate confirmations |
| Model family | small networks with two hidden layers (ToN-IoT) or one (5G-NIDD) | ResNet-20 only | Nothing on other or mixed architectures. Sizes differ in width only |
| Clients | 30, all take part in every round, ten per size | the same | No client sampling, no large federation |
| Attackers | 10, 20, 30 %, equally many in each size | the same | Attackers gathered in one size were not tested. Three shares show no threshold |
| Non-IID data | one level (Dirichlet 0.1), quite strong | the same | No statement on milder splits |
| Attack time | rounds 1 to 96, from an untrained model | the same | No statement on late or repeated attacks |
| Defence | none | none | Damage without protection. "Stealthy" cannot be claimed |
| Server data | clean, trusted, unlabelled data for distillation, and validation data for DC-FL | the same | H2 compares methods with and without this help. DC-FL is our own method |
| Evaluation | development data, reserved test set closed | development data | Final numbers may differ on unseen data |
| Training | constant learning rate, 256 rounds; one local epoch on 5G-NIDD, five on ToN-IoT | falling learning rate, 192 rounds, two local epochs | Sizes of damage and recovery times cannot be compared between domains |
| HSM and ClusterFedAvg | clients per model, their data and the size change together | the same | The cause of messages 3 and 4 is open |
| Low scores | not at 20 % | under sign flip in HSM below 15 % at 20 and 30 % on average (ClusterFedAvg) | Points understate the damage there. Percent stands beside them |
| **Weak part of the main results** | flips to Benign on 5G-NIDD rest mostly on one traffic pattern | the targeted-flip rate is clear in only 4 of 10 | Targeted attacks carry no main message |
| Collapsed runs | 12 of 1,920 | 15 of 1,440 | They give no interval, so averages of finished runs look better than the method is |
| Luck | 11 of 30 clear, about one by chance | 29 of 40, about two by chance | A rough guide only, because the comparisons are not independent |
| 5G-NIDD | UDPFlood and Benign differ almost only in `Offset` | - | Macro-F1 is also given without the pair. There is no such value for the late rounds |
| Not finished | HeteroFL and FedRolex low and high values on ToN-IoT | boosted flip, placement test | Not used in any message |

**Five sentences for the paper (main text):** (1) the shared draws, (2) one non-IID level, 30 clients and one model family per domain, (3) attackers equally spread and no defence, (4) in HSM clients, data and size change together, so the cause is open, (5) the targeted-flip rate is the weak part of the registered results. The rest goes in a table in the appendix.

## Claims table

Order of datasets: 5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST. Points of macro-F1.

| No. | Claim | Evidence | Label | Holds on | Strength |
|---|---|---|---|---|---|
| **1** | With 30 % sign-flipping clients, non-IID data make the attack far more damaging to FedAvg | +27.0, +39.3, +29.5, +65.8 | registered secondary | all four | moderate (weak without the pair), strong, strong, strong |
| **2** | With IID data, mixed sizes change the damage of random and sign flips by less than 7 points. Exception: Gaussian noise on the images | means -6.4 to +6.6; clear 4 of 12 on IDS, 10 of 12 on images (8 with a claim) | registered main; naming the attacks exploratory | all four as "small" | mixed, see Block 12 |
| **3** | With non-IID data and 20 % sign flip, one separate model per size loses more than FedAvg of the same sizes | +25.0, +20.6, +10.8, +33.0 | registered secondary; stressing 20 % exploratory. No claim at the registered 30 % | all four | strong, moderate, weak, strong |
| **4a** | That damage is very unequal between the sizes (10 %) | gap +33.7, +14.1, +14.2, +37.8 | exploratory, 10 % chosen after the results | all four | strong on all |
| **4b** | It can last (20 %) | 10 points or more left in 3, 3, 5, 5 of five, FedAvg 0 of 5 each. Difference +9.8, +16.4, +30.6, +42.4 | what is left: registered secondary; count exploratory | difference clear on three, not ToN-IoT | strong, not clear, strong, strong |
| **5** | With IID data and random flip 30 %, server training helps on three datasets and hurts on 5G-NIDD | FedDF +6.4, -8.5, -3.5, -8.5. DC-FL (own method) +9.8, -4.1, -2.2, -5.5 | registered main; naming random flip exploratory | three one way, one the other | FedDF weak, then strong on three. DC-FL strong on all |
| 6 | The two kinds cost more together than their sum, ClusterFedAvg, sign flip 20 % | +25.7, +20.4, +9.5, +32.5 | registered secondary; stressing 20 % exploratory | all four | strong, moderate, weak, strong |
| 7 | FedRolex adds a little sign-flip damage with IID data, 30 % | +2.6, +4.1, +3.6, +6.6 | registered main | all four | moderate (weak without the pair), strong, strong, strong |
| 8 | Runs collapse only with non-IID data, mixed sizes and sign flip | 0, 12, 6, 9 runs | registered rule, count | three, none on 5G-NIDD | count |

Main claims use strong and moderate results. **CIFAR-10 in claim 3 is weak in points** (strong in percent), so "on all four datasets" always stands with the strengths. The same holds for the version of claim 1 without the pair.

## The five claims that carry the paper, with their figure

| Claim | Figure | State |
|---|---|---|
| 1 and 2, side by side: non-IID data change the damage much, mixed sizes alone little | Figure 1 | to be drawn |
| 3: one separate model per size, 30 % beside 20 % | Figure 2, `fig_message3.png` | ready, to be matched in style |
| 4: unequal, and it can last | Figure 3 | to be drawn |
| 5: server training depends on the dataset, with the collapses | Figure 4 | to be drawn |

**In one sentence:** model sizes alone changed the damage of flips little, but together with non-IID data they made it larger, unequal and longer lasting, and server training was no reliable help.

## Results against our expectations

Written expectations: `IDS-ANALYSIS-v1.json` (before the IDS results), the central question, and the collapse prediction.

| Expected | Found |
|---|---|
| HeteroFL and FedRolex lose more, above all from the poisoned Large model (owner, H1) | **Partly.** FedRolex loses a little more under sign flip on all four. HeteroFL hardly, and under random flip on Fashion-MNIST it loses 6.4 points **less** |
| The Small model pays, because more attackers reach its part (owner) | **Not in general.** With flips and IID data the differences are small and go both ways. With non-IID data the worst size changes with seed, method and dataset |
| FedDF and DC-FL reduce the damage a little, because the server has clean data (owner, H2) | **Three datasets yes, opposite on 5G-NIDD.** And on the images both collapse more often than ClusterFedAvg in HSM (8 and 5 against 1 of ten) |
| Validation protects DC-FL | **Not shown.** Random flip, HM, 5G-NIDD: 8.7 points more damage with it (one ablation, IDS only). No written prediction, it is what the method is built for |
| Little change for label flips, more for sign flip (Claude) | Holds for data heterogeneity, mixed for sizes |
| 30 % shows the effects best (registered share) | **Not in HSM.** On the images both arms are at the bottom, on ToN-IoT runs collapse. The clear results are at 10 and 20 % |
| Gaussian noise does no harm (IDS pilot, one cell at 30 %) | True on IDS. **On the images it is one of the strongest attacks** (28.9 and 7.7 points with FedAvg and IID data) |
| The size that explodes first can be predicted | Three of four seeds. Seed 42 was wrong, and "always Large" does as well |

## What our data cannot answer

1. **Why** separate models lose more: fewer clients per model, their data, or the size. They change together.
2. Whether it matters **where the attackers sit**. They are always spread equally. (The placement test is not finished.)
3. Whether there is a **threshold** in the attacker share.
4. Whether the results hold for **other splits**, milder non-IID data, more clients or client sampling.
5. Whether they hold for other or truly different **architectures**.
6. Whether a **defence or a detector** would change them, or whether an attack would be noticed.
7. Whether damage is **permanent**. We see 96 to 160 rounds after the attack.
8. **Why** server training hurts on 5G-NIDD. We know in which classes (ICMPFlood, TCPConnectScan), not why.
9. Why FedDF and DC-FL **stop earlier**. The BatchNorm reason is possible, not tested.
10. What **targeted attacks** do in general. The rate is the weak part, and the boosted flip on the images is not complete.
11. How the numbers look on the **reserved test set**. It is closed.

**IDS, one line.** Published work: message 1 has a close IDS result ([Ferrag et al. 2023](https://doi.org/10.48550/arXiv.2303.11745)), the others have none that we found. The limits are the same in both domains, except the learning rate, the local epochs and the 5G-NIDD pair.

# Main figures of the paper

Tool `tools/ids/paper_figures.py` with `test_paper_figures.py`. It draws all four figures from the numbers of `image_messages.py` in one style: 3.5 inches wide (one journal column), smallest text 7 pt, one colour and one mark per method in every figure. No new measure. Every number was printed and compared with the tables of Block 12. The order follows rule 18. **Figure 5 is kept free for the targeted attacks.** The earlier figures stay for the appendix.

| Figure | File | Messages | Replaces in the main text |
|---|---|---|---|
| 1 | `fig1_heterogeneity_alone.png` | 2 and 1 | `fig_main_heterogeneity.png`, `fig_core_images.png` |
| 2 | `fig2_sizes_with_noniid.png` | 3 | `fig_message3.png` (same numbers) |
| 3 | `fig3_unequal_and_lasting.png` | 4 | `fig_main_share_time.png`, `fig_g_images.png`, `fig_c5_images.png` |
| 4 | `fig4_server_training.png` | 5 | `fig_h2_images.png` |
| 5 | free | targeted attacks | - |

**Captions (proposed)**

- **Figure 1.** "Model heterogeneity alone changes the damage little, data heterogeneity alone changes it much under sign flip. Extra damage at 30 % attackers, rounds 65 to 96. (a) Mixed minus one common size, both with IID data, three methods. (b) Non-IID minus IID data, FedAvg. Marks are means over five seeds, lines 95 % t intervals, small dots single seeds. Filled: all five seeds agree and the interval excludes zero, in points and in percent of the clean score; for FedRolex on the images also over rounds 33 to 96. Gaussian noise is the exception in (a): up to 25.9 points on the images. Without UDPFlood and Benign the sign-flip value of 5G-NIDD in (b) is 29.2 (weak). Random and sign flips were singled out after seeing the results."
- **Figure 2.** "Going from one common size to mixed sizes, with the same non-IID data in both arms, sign flip. Hollow: no attack. Filled: under attack. Small dots: single seeds. Numbers: extra damage of ClusterFedAvg, bold if all five seeds agree and the interval excludes zero. With collapsed runs the marks show the finished seeds (n); the extra damage then lies between 13.5 and 22.6 points on ToN-IoT and between -3.8 and -3.7 on Fashion-MNIST. Dashed line: 15 % macro-F1. The number of clients per model changes too (30 against ten). 20 % was stressed after the IDS results and before the image results were read. FedAvg is the mean of three federations, one per size."
- **Figure 3.** "The extra damage is unequal between the sizes and can last. Both arms have the same non-IID data, sign flip. (a) Damage of the worst minus the best size of a run at 10 % attackers, means and five seeds; 10 % was chosen after seeing the results. (b) Damage over the rounds at 20 % attackers against the clean run in the same rounds, blocks of eight rounds, 95 % t interval. Grey: attack. The learning rate is constant on 5G-NIDD and ToN-IoT and falls on the images, so recovery times cannot be compared between them."
- **Figure 4.** "What server training does depends on the dataset. (a) Damage of FedDF and of our own method DC-FL minus that of ClusterFedAvg, IID data, mixed sizes, random flip 30 %. All results are clear in points and in percent. "Without the pair": 5G-NIDD without UDPFlood and Benign. (b) Collapsed runs of five with non-IID data and sign flip 30 %. Both server methods use trusted data that ClusterFedAvg does not have. Random flip was singled out after seeing the IDS results."
