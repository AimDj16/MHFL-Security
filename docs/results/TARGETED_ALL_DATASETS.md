# Targeted flips on all four datasets (RQ5)

29 December 2026. Main-study and supplementary runs, 30 % attackers, rounds 65-96, five seeds, FedAvg = mean of its three sizes.
"Success" is the rise of source rows called the target class against the clean run. "Loss" is the macro-F1 loss. Points, mean [95 % t interval].
Sources: `ids-http.txt` (5G-NIDD, HTTPFlood), `ids-classes.csv` and `ids-values.csv` (ToN-IoT), `img-rounds.csv` (images, all 160 boosted runs, first read today).

| | Attack | HOM success | HOM loss | HS success | HS loss |
|---|---|---:|---:|---:|---:|
| 5G-NIDD, HTTPFlood to Benign | plain | +1.9 [1.5, 2.4] | -0.6 [-3.4, 2.1] | +25.6 [6.4, 44.7] | +2.3 [-0.8, 5.4] |
| | boosted | +94.4 [93.2, 95.6] | +8.9 [5.9, 11.9] | +88.9 [74.3, 103.6] | +8.9 [1.9, 15.9] |
| ToN-IoT, ddos to normal | plain | +2.4 [2.0, 2.7] | +0.3 [-0.0, 0.7] | +17.4 [-0.2, 35.1] | +2.7 [-0.7, 6.0] |
| | boosted | +93.7 [93.2, 94.2] | +10.8 [10.4, 11.3] | +61.9 [17.9, 105.9] | +6.8 [0.8, 12.8] |
| CIFAR-10, automobile to truck | plain | +30.4 [27.6, 33.1] | +2.7 [2.3, 3.1] | +22.5 [7.5, 37.6] | +2.6 [1.2, 4.1] |
| | boosted | +69.6 [65.7, 73.6] | +6.9 [6.2, 7.6] | +35.1 [22.5, 47.8] | +21.1 [17.9, 24.3] |
| Fashion-MNIST, Pullover to Coat | plain | +21.8 [20.0, 23.7] | +2.3 [2.0, 2.5] | +28.9 [11.3, 46.4] | +4.2 [2.0, 6.3] |
| | boosted | +58.6 [56.1, 61.1] | +7.4 [6.9, 7.8] | +52.6 [32.3, 72.8] | +16.2 [12.8, 19.5] |

**Mixed sizes, boosted, HM minus HOM FedAvg (success):** HeteroFL -1.5, -1.3, -0.4, +1.4. ClusterFedAvg -0.5, -2.9, +1.4, +3.3 (only the last
is clearly more). FedRolex -30.4, -36.2, -6.4, -2.1 (5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST).
**After the attack:** with FedAvg the success left is at most 2.2 points (Fashion-MNIST, HS, not clear); in HOM at most 0.3.
**Update size, images only, all three FedAvg sizes, 60 runs each:** the update of an attacker is 0.89 to 1.09 times as long as an honest one with the plain flip and
2.32 to 3.26 times with the boosted flip. Not computed for IDS. No defence was tested.

**Status.** HTTPFlood: three predictions written before the runs, all hold. The boosted flip on the other datasets was planned on 20 December and
activated on 23 December before attacked grid damage was read; it has no written direction, so its results are descriptive.
**Reading note.** In the IDS files the method name `FedAvg` means the Large model only.
