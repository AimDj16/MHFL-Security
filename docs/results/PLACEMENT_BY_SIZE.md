# Three attackers in one size group, or spread over the sizes

28 December 2026. Exploratory: no prediction for this comparison was found in the registrations. The runs were part of the image grid from
22 December. HM (IID, mixed sizes), CIFAR-10 and Fashion-MNIST, five seeds, macro-F1 damage in points, rounds 65-96. Always 3 of 30 attackers.
"Spread" is one attacker per size. "Placed" is three of the ten clients of one size. Source: `img-rounds.csv`.

## ClusterFedAvg: damage of the attacked group

| Attack | Dataset | Large: spread, placed, difference [95 %] | Small: spread, placed, difference [95 %] |
|---|---|---|---|
| Sign flip | CIFAR-10 | 2.8, 17.2, +14.4 [12.1, 16.7] | 2.8, 13.4, +10.7 [10.0, 11.4] |
| Sign flip | Fashion-MNIST | 0.7, 4.1, +3.4 [3.2, 3.7] | 0.6, 3.8, +3.2 [3.0, 3.5] |
| Random flip | CIFAR-10 | 2.1, 11.4, +9.3 [8.3, 10.2] | 2.3, 11.7, +9.4 [7.9, 10.9] |
| Random flip | Fashion-MNIST | 1.0, 10.7, +9.7 [8.0, 11.4] | 1.5, 15.6, +14.0 [11.6, 16.5] |

All five seeds agree in all eight cases. The other two size models do not change at all: the groups exchange nothing.

HeteroFL: the attacked size also loses the most (3.5 to 12.1 points), the others at most 1.6 on average. FedRolex: attackers in Large also hurt
Medium (2.2 to 6.0 on average). FedDF and DC-FL were not run with this placement.

**Limits.** Images and IID data only, 10 % attackers. The Medium group was never the target. Placed attackers are 30 % of their group and spread
ones 10 %, so for ClusterFedAvg this is the attacker share behind each model, not a property of the size.
