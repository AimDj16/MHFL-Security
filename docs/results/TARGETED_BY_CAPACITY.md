# Targeted poisoning by capacity and with server training (30 December 2026)

Exploratory, made after the main results were seen. No new runs. Attack success = rise of source-to-target
misclassification against the benign run of the same seed (HTTPFlood to Benign, DDoS to normal, Automobile to
Truck, Pullover to Coat), 30 % malicious clients, rounds 65-96, five seeds. No value is missing.

- Coverage: plain and boosted flips exist for all four datasets, HOM, HS, HM, HSM, all six methods, three sizes.
- Gap between sizes, ClusterFedAvg (HSM) minus FedAvg (HS), boosted: +65.7, +40.1, +31.8, +24.5, all clear.
  With the raw attacked rate instead of the rise: +64.9, +41.3, +32.6, +40.1, all clear.
- Same, plain: +46.3, +36.1, +17.9, +20.8, clear on CIFAR-10 only. The most affected size changes between seeds.
- Tables: docs/manuscript/results_section.tex (tab:targeted_gap, tab:targeted_server).
- Not covered: 10 and 20 % on the images, new seeds, boosted flips with placed attackers.
