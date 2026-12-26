# Images: first reading, 26 December 2026

All 1,440 main runs are read (CIFAR-10 and Fashion-MNIST, five seeds). The boosted flip (65 of 160 read) and the placement test (0 of 120) are still running and are not judged here. Full registered output: `IMAGE_REGISTERED_2026-12-26.txt`, written by `tools/ids/image_analysis.py`, which was pushed before any image damage was read. Main numbers were computed a second time from the round-by-round file with separate code and agree.

Damage in points of macro-F1 (source-to-target rate for the targeted flip), rounds 65-96, positive is more damage. Clear, strong, moderate and weak as for IDS. **The wording of the five messages is the owner's decision and still open.**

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
