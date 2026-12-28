# Does the damage of ClusterFedAvg come from the mix of sizes or from splitting the clients?

28 December 2026. Exploratory, from existing runs, ten seeds. No new run was needed.

**Answer: from splitting the clients into three groups.** In ClusterFedAvg the three groups never exchange anything. Each model is FedAvg with
10 clients of one size. Our FedAvg reference trains the same size with 30 clients. Every comparison of messages 2 and 3 is therefore already made
at equal size: 10 against 30 clients.

**Check in the code:** when only the Large clients flip the sign, the Small and Medium models stay identical to the clean run, bit by bit, in
every round (real training on made-up data, 3 rounds).

A same-size run (three groups, Medium everywhere) was planned on 28 December and dropped before any code or run, because it would test what
already holds by construction. A third of it would also have been a copy: the Medium group trains the same clients with the same model as before.

## Same size, 10 clients minus 30 clients (non-IID, damage in points, rounds 65-96)

| Sign flip 20 % | Small | Medium | Large |
|---|---|---|---|
| 5G-NIDD | +19.2, 8 of 10 | +16.6, 6 of 10 | +10.5, 6 of 10 |
| ToN-IoT | +15.0, 8 of 10 | **+14.8, 10 of 10** | **+24.3, 10 of 10** |
| CIFAR-10 | +3.8, 6 of 10 | +7.9, 9 of 10, interval includes zero | +11.7, 8 of 10 |
| Fashion-MNIST | **+29.5, 9 of 10** | **+28.9, 9 of 10** | **+28.9, 9 of 10** |

Bold: the 95 % interval excludes zero and at least 9 of 10 seeds agree.

## The gap between the sizes (message 4), sign flip 10 %

| | FedAvg: mean gap between sizes | ClusterFedAvg: mean gap | Worst size in ClusterFedAvg (Small / Medium / Large, of 10 seeds) |
|---|---|---|---|
| 5G-NIDD | 4.7 | 39.5 | 3 / 5 / 2 |
| ToN-IoT | 3.6 | 14.1 | 4 / 1 / 5 |
| CIFAR-10 | 4.9 | 15.9 | 3 / 2 / 5 |
| Fashion-MNIST | 4.5 | 32.1 | 3 / 2 / 5 |

With the same 30 clients the three sizes lose almost the same. In ClusterFedAvg the worst size changes from seed to seed. So the gap comes mainly
from which clients share a model, not from the size of that model.

## What the paper may say

- The usual way to serve mixed sizes, one separate model per size, leaves fewer clients behind each model. With non-IID data that is what makes the attack stronger.
- It may not say that different sizes as such make the attack stronger.

## Limits

- Fewer clients also means less data and fewer classes behind each model. These runs cannot separate the two.
- Whether a small or a large model reacts more strongly to the split is not tested.
- This holds for ClusterFedAvg only. In HeteroFL, FedRolex, FedDF and DC-FL the sizes do exchange something.
