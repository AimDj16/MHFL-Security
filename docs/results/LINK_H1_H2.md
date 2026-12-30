# ClusterFedAvg as the link between H1 and H2 (30 December 2026)

Exploratory, made after all results were seen, from existing runs. Non-IID data, five main seeds, rounds 65-96, pp.
Question: H1 shows that separate aggregation widens the gap between capacities. Does server-side training close it again?
Values: `docs/manuscript/results_section.tex`, table `tab:h1_h2_link`. * = clear.

Gap, server training minus ClusterFedAvg (5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST):

- Sign flip 10 %: FedDF -33.8*, -13.2*, +3.5, -21.7*; DC-FL -24.6, -9.5, +2.5, -9.7
- Sign flip 20 %: FedDF -49.0*, 4 seeds, -0.5, -7.8; DC-FL -49.3*, -25.0*, -3.5, -0.2
- Boosted flip 30 %: FedDF -63.8*, -40.6*, +3.5, -9.3; DC-FL -66.8*, -43.9*, -8.7, -12.1

A narrower gap is not less damage: FedDF at 10 % sign flip raises the mean loss on ToN-IoT (+12.1*) and Fashion-MNIST (+19.6*).
