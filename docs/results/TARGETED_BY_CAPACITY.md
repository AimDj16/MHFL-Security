# Targeted poisoning by capacity and with server training (30 December 2026)

Exploratory, made after the main results were seen. No new runs. Attack success = rise of source-to-target
misclassification against the benign run of the same seed (HTTPFlood to Benign, DDoS to normal, Automobile to
Truck, Pullover to Coat), 30 % malicious clients, rounds 65-96, five seeds. No value is missing.

- Coverage: plain and boosted flips exist for all four datasets, HOM, HS, HM, HSM, all six methods, three sizes.
- Gap between sizes, ClusterFedAvg (HSM) minus FedAvg (HS), boosted: +65.7, +40.1, +31.8, +24.5, all clear.
  With the raw attacked rate instead of the rise: +64.9, +41.3, +32.6, +40.1, all clear.
  Raw rates still contain the errors made without attack (gap in ClusterFedAvg without attack: 2.2, 2.5, 31.3, 41.3), so
  they are a sensitivity check only and cannot rule those errors out. Only the rise removes them.
- Same, plain: +46.3, +36.1, +17.9, +20.8, clear on CIFAR-10 only. The most affected size changes between seeds.
- Tables: docs/manuscript/results_section.tex (tab:targeted_gap, tab:targeted_server).
- Not covered: 10 and 20 % on the images with random attackers (10 % exists with attackers chosen by class ownership),
  new seeds, boosted flips with placed attackers.

## The gap opens in a different way than under sign flip (added later the same day)

ClusterFedAvg (HSM) minus FedAvg (HS), most and least affected size of each run, pp, * = clear.

| | Most affected | Least affected |
|---|---|---|
| Sign flip 10 %, macro-F1 loss | +32.3*, +13.5*, +18.9*, +52.2* | -1.4, -0.6, +4.7, +14.3* |
| Boosted flip 30 %, attack success | +5.0, +7.9, +1.5, +1.2 | -60.7*, -32.2*, -30.3*, -23.3* |
| Plain flip 30 %, attack success | +34.1, +25.0, +2.1, +5.9 | -12.1, -11.1, -15.8*, -14.9* |

- Datasets in the order 5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST. So it is not "the same redistribution as under sign flip".
- Different shares and measures: do not say that the kind of attack is the cause.
- FedAvg on 5G-NIDD is already near the top (most affected 90.2), so little room to rise.
- 5G-NIDD with UDPFlood instead of HTTPFlood, boosted: gap +30.2 [-1.9, 62.4], not clear.
- Share of the source class held by the malicious clients of a group against attack success, 15 groups per dataset, rank
  correlation: boosted 0.77, 0.90, 0.71, 0.76; plain 0.92, 0.95, 0.89, 0.90. A pattern, not a proven cause.
