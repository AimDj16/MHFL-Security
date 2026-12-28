# REPEAT-v1: do the messages hold with five new seeds?

28 December 2026. Rules and predictions: `configs/studies/REPEAT-v1.json`, written before the first run.
575 of 580 new runs have a result. The other five collapsed (`REPEAT_COLLAPSES.md`).
All values were recalculated from `repeat-values.csv` with separate code and agree.

**To be said openly:** the results were first opened on 28 December with 514 of 580 runs, before the image runs were
finished. No run, rule or prediction was changed after that.

Macro-F1 points, rounds 65-96. New seeds alone, then all ten. "Clear" with ten seeds: the 95 % interval excludes zero and
at least nine of ten agree. The ten contain the five seeds that suggested the messages, so the new seeds are the honest test.

| Message | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| M1 non-IID adds damage, sign flip 30 % | +35.5 CONFIRMED | +44.7 CONFIRMED | +31.8 CONFIRMED | +64.8 CONFIRMED |
| ten seeds | +31.2 clear | +42.0 clear | +30.7 clear | +65.3 clear |
| M2 IID: ClusterFedAvg within 7 points of FedAvg | -0.4 CONFIRMED | NOT CONFIRMED (3 of 5 collapsed) | +3.8 CONFIRMED | +1.2 CONFIRMED |
| M3 ClusterFedAvg adds damage, sign flip 20 % | +5.8 same direction (3 of 5) | +15.5 CONFIRMED | +4.8 same direction (3 of 5) | +25.2 same direction (4 of 5) |
| ten seeds | +15.4, 8 of 10, not clear | +18.1 clear | +7.8, 8 of 10, not clear | +29.1 clear |
| M4a wider gap between sizes, sign flip 10 % | +35.7 CONFIRMED | +6.9 same direction | +7.6 same direction | +17.5 same direction |
| ten seeds | +34.7 clear | +10.5 clear | +10.9 clear | +27.6 clear |
| M4b runs that keep 10 points or more, sign flip 20 % | 2 against 1 CONFIRMED | 2 against 0 CONFIRMED | 5 against 1 CONFIRMED | 5 against 2 CONFIRMED |
| ten seeds | 5 against 1 | 5 against 0 | 10 against 1 | 10 against 2 |
| M5 FedDF minus ClusterFedAvg, random flip 30 % | +5.5 same direction (4 of 5) | -7.1 CONFIRMED | -3.7 CONFIRMED | -9.3 CONFIRMED |
| ten seeds | +6.0 clear | -7.8 clear | -3.6 clear | -8.9 clear |
| M5 DC-FL minus ClusterFedAvg | +5.9 same direction (4 of 5) | -5.1 CONFIRMED | -2.2 CONFIRMED | -6.5 CONFIRMED |
| ten seeds | +7.8 clear | -4.6 clear | -2.2 clear | -6.0 clear |

By the registered consequence only one entry is weakened as NOT CONFIRMED: M2 on ToN-IoT. "Same direction" is written as such.

## Where message 3 became weaker (exploratory)

ClusterFedAvg hardly changed: mean damage 25.6, 42.2, 29.9 and 62.3 with the new seeds, 30.5, 43.2, 29.3 and 58.4 with the
old ones (5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST). FedAvg changed: 19.8, 26.7, 25.1 and 37.1 against 5.5, 22.6, 18.6 and
25.4. So the size of the difference depends on how lucky FedAvg is with a seed.

- In all 40 runs ClusterFedAvg loses at least 14.1 points. FedAvg loses less than 10 points in 7 of 40, and up to 63.2.
- The worst size loses more with ClusterFedAvg (sign flip 20 %): +40.4, +29.9, +12.1 and +32.9 with ten seeds, 10, 10, 9 and
  9 of 10. New seeds alone: +30.8, +20.7, +7.3 and +27.9; the last two are not clear.

This was looked at after the results were known. It may describe message 3 and may not replace the registered measure.

## Sign flip 30 % with non-IID data (no prediction)

ClusterFedAvg minus FedAvg, new seeds: +1.6, too few, -7.3, +1.6. None is clear. The main text must not claim extra damage at 30 %.

## The reason for messages 2, 3 and 4

See `SPLIT_NOT_SIZE.md`: the damage comes from splitting the clients into groups, not from the sizes themselves.
On ToN-IoT with IID data 5 of 10 seeds lost at least one ClusterFedAvg model (`REPEAT_COLLAPSES.md`).
