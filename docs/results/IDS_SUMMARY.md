# IDS findings on one page

*Numbers frozen on 25 December 2026. The messages stay provisional until the images are read.* Two intrusion detection datasets, 30 clients, five seeds, no defence, development data only. Damage is the loss of macro-F1 in points, attacked against clean run, rounds 65 to 96. **Clear** means that all five seeds agree and the 95 % interval excludes zero. Strong, moderate and weak say how well a clear result survives leaving one seed out.

| Message | The number (points, + is more damage) | Label |
|:-------------------|:---------------------------------------|:-----------|
| **1. Non-IID data make sign flipping far more damaging.** | Sign flip, 30 % attackers, FedAvg: **+39.3** [30.3, 48.4] on ToN-IoT (strong), **+27.0** [5.9, 48.1] on 5G-NIDD (moderate; +29.2 and weak without UDPFlood and Benign) | Registered secondary |
| **2. With IID data, mixed model sizes add little.** | Three attacks, 30 % attackers: **5 of 18** comparisons are clear, all more damage, by 1.2 to 5.5 points. Four of the five are FedRolex, one HeteroFL, none ClusterFedAvg | Registered main |
| **3. With non-IID data, one separate model per size can add much damage.** | Sign flip, extra damage of ClusterFedAvg over FedAvg. Registered 30 %: +13.8 [-10.7, 38.3] on 5G-NIDD, **no clear direction**; on ToN-IoT two of five runs collapsed. At 20 %: **+25.0** on 5G-NIDD (strong), **+20.6** on ToN-IoT (moderate) | Registered secondary; stressing 20 % is exploratory |
| **4. That damage is very unequal between the sizes, and it can last.** | Sign flip 20 %, how much wider the gap between best and worst size is than with FedAvg: **+49.3** on 5G-NIDD (strong), **+31.3** on ToN-IoT (weak) | Exploratory |
| **5. What server training does depends on the dataset.** With random flips it helps on ToN-IoT and hurts on 5G-NIDD. | Random flip 30 %, IID data, our own method DC-FL: **+9.8** on 5G-NIDD, **-4.1** on ToN-IoT (both strong). FedDF: +6.4 (weak), -8.5 (strong) | Registered main |

**Behind message 3.** At 30 %, HeteroFL adds 22.5 points on 5G-NIDD (moderate). At 20 %, ClusterFedAvg costs 25.7 and 20.4 points more than the two kinds of heterogeneity cost separately. It loses at least 20 points in 10 of 10 runs, FedAvg with non-IID data in 3 of 10.

**Behind message 4.** A mean over the sizes can describe no real model. Long after a 30 % attack, 7 of 8 finished ClusterFedAvg runs still lose 10 points or more (two more collapsed), against 1 of 10 for FedAvg.

**Behind message 5.** Distillation makes the sizes alike (gap 49 points smaller on 5G-NIDD), but it can also spread a loss to all of them (exploratory).

**A limit of 5G-NIDD (26 December).** 98 % of its UDPFlood evaluation rows equal Benign rows in every feature except `Offset`, a position in the recording file. So the flip to Benign on 5G-NIDD supports no main message. Without the two classes, the numbers of messages 3 and 5 above keep their direction and are clear in the same places. The gap of message 4 at 20 % stays strong (+46.6). At 30 % it is no longer clear. Both versions: `5G_PAIR_CHECK.md`.

**How much could be luck?** Of 30 registered main comparisons 11 are clear; luck alone would give about 1. Registered secondary: 221 of 2,670, luck 80. Exploratory: 1,498 of 6,331, luck 222. HM and HSM share seeds, data and attackers, so the comparisons are not independent. These are expected numbers, not significance tests.

**We must not claim**

- that model sizes make no difference, or that "no clear direction" means "no effect";
- that heterogeneity lowers the poisoning threshold to 20 %;
- that any method is robust. FedRolex sometimes loses little, but its clean model is weak and its macro-F1 under attack is usually lower;
- that server training, or DC-FL's validation, protects in general;
- why mixed sizes add damage: the number of clients per model and their data change together;
- that an attack is stealthy (no detector was tested), or that any of this holds for images yet.

Every registered H1 and H2 result, also the weak and unclear ones: `REGISTERED_H1_H2.md`. Details: `FINDINGS.md`.
