# Every registered H1 and H2 contrast

Written by `tools/ids/ids_full.py`. Damage difference in pp, rounds 65-96. Main setting: 30 %, HM. Everything else is registered secondary. The two flips to Benign use evasion, all others macro-F1.
"Stays clear": repeats without one seed in which a clear result stays clear. DC-FL is our own method.

## H1 HM - HOM, 5G-NIDD

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | HeteroFL | +2.1 [-1.9, 6.0] | 2.3, 2.6, 6.9, -1.6, 0.1 | no clear direction |  | 3.0 (without 509) |
| sign_flip 30 % | FedRolex | +2.6 [0.9, 4.3] | 3.3, 4.1, 0.6, 3.1, 1.8 | **more** | 3 of 5 | 2.4 (without 509) |
| sign_flip 30 % | ClusterFedAvg | -0.0 [-1.2, 1.2] | 0.2, -1.6, 0.9, 0.2, 0.3 | no clear direction |  | -0.1 (without 509) |
| sign_flip 20 % | HeteroFL | -0.8 [-4.3, 2.6] | 0.5, -1.7, 2.0, -5.2, 0.3 | no clear direction |  | 0.3 (without 509) |
| sign_flip 20 % | FedRolex | +0.5 [0.0, 1.0] | 0.8, 0.1, 0.9, 0.6, 0.1 | **more** | 2 of 5 | 0.5 (without 509) |
| sign_flip 20 % | ClusterFedAvg | -0.7 [-2.7, 1.3] | 0.3, -3.5, -0.1, -0.2, 0.0 | no clear direction |  | -0.8 (without 509) |
| sign_flip 10 % | HeteroFL | -1.1 [-4.7, 2.5] | 1.0, 0.3, -0.4, -6.2, 0.0 | no clear direction |  | 0.2 (without 509) |
| sign_flip 10 % | FedRolex | -0.2 [-0.6, 0.3] | -0.3, 0.5, -0.3, -0.2, -0.5 | no clear direction |  | -0.1 (without 509) |
| sign_flip 10 % | ClusterFedAvg | -0.3 [-1.1, 0.4] | -0.1, -1.3, -0.5, 0.0, 0.1 | no clear direction |  | -0.4 (without 509) |
| label_random 30 % | HeteroFL | +0.8 [-5.3, 7.0] | 3.4, -6.7, 6.4, -0.8, 1.9 | no clear direction |  | 1.3 (without 509) |
| label_random 30 % | FedRolex | +5.5 [1.0, 10.0] | 8.9, 0.8, 3.7, 9.4, 4.6 | **more** | 1 of 5 | 4.5 (without 509) |
| label_random 30 % | ClusterFedAvg | +0.8 [-2.6, 4.1] | 0.3, -2.7, 0.0, 1.6, 4.6 | no clear direction |  | 0.5 (without 509) |
| label_random 20 % | HeteroFL | +0.3 [-3.0, 3.7] | 4.1, -3.0, -0.5, -0.6, 1.7 | no clear direction |  | 0.6 (without 509) |
| label_random 20 % | FedRolex | +2.9 [-0.3, 6.1] | 5.5, 1.0, -0.5, 4.8, 3.8 | no clear direction |  | 2.4 (without 509) |
| label_random 20 % | ClusterFedAvg | -0.9 [-2.0, 0.2] | 0.3, -1.7, -1.8, -0.4, -0.7 | no clear direction |  | -1.0 (without 509) |
| label_random 10 % | HeteroFL | +0.3 [-3.1, 3.7] | 4.3, -1.4, 1.6, -2.6, -0.3 | no clear direction |  | 1.1 (without 509) |
| label_random 10 % | FedRolex | +2.0 [-2.2, 6.1] | 1.7, 4.7, -2.4, 5.7, 0.1 | no clear direction |  | 1.0 (without 509) |
| label_random 10 % | ClusterFedAvg | -0.6 [-1.3, 0.1] | -0.3, -1.4, -0.5, 0.0, -1.0 | no clear direction |  | -0.8 (without 509) |
| label_toward_benign 30 % | HeteroFL | +2.2 [-14.6, 18.9] | 3.3, 7.6, -18.6, 18.3, 0.1 | no clear direction |  | -1.9 (without 509) |
| label_toward_benign 30 % | FedRolex | +17.8 [-2.2, 37.8] | 7.2, 19.7, 0.2, 42.5, 19.5 | no clear direction |  | 11.7 (without 509) |
| label_toward_benign 30 % | ClusterFedAvg | +1.2 [-2.1, 4.5] | 5.9, 0.3, -0.5, 0.1, 0.0 | no clear direction |  | 1.4 (without 509) |
| label_toward_benign 20 % | HeteroFL | +2.2 [-7.8, 12.1] | -2.0, -2.6, -1.4, 16.4, 0.5 | no clear direction |  | -1.4 (without 509) |
| label_toward_benign 20 % | FedRolex | +19.7 [4.3, 35.2] | 8.6, 12.8, 17.6, 40.8, 19.0 | **more** | 2 of 5 | 14.5 (without 509) |
| label_toward_benign 20 % | ClusterFedAvg | -0.3 [-1.1, 0.5] | -0.5, -1.2, -0.3, 0.4, 0.1 | no clear direction |  | -0.5 (without 509) |
| label_toward_benign 10 % | HeteroFL | +2.0 [-6.6, 10.5] | -2.7, -2.1, 0.3, 14.0, 0.4 | no clear direction |  | -1.0 (without 509) |
| label_toward_benign 10 % | FedRolex | +16.6 [-0.3, 33.5] | 4.5, 7.0, 11.1, 37.3, 23.2 | no clear direction |  | 11.5 (without 509) |
| label_toward_benign 10 % | ClusterFedAvg | -0.1 [-0.4, 0.3] | 0.0, -0.5, 0.0, -0.1, 0.2 | no clear direction |  | -0.1 (without 509) |
| boosted_target 30 % | HeteroFL | +4.1 [-6.3, 14.5] | -2.2, 6.8, -1.8, 17.6, 0.0 | no clear direction |  | 0.7 (without 509) |
| boosted_target 30 % | FedRolex | -11.5 [-20.9, -2.1] | -12.8, -13.5, -13.7, 1.4, -18.8 | no clear direction |  | -14.7 (without 509) |
| boosted_target 30 % | ClusterFedAvg | +1.2 [-2.6, 4.9] | -0.5, 6.6, -0.1, 0.0, -0.1 | no clear direction |  | 1.5 (without 509) |
| label_targeted 30 % | HeteroFL | -1.4 [-5.0, 2.1] | 1.0, 0.2, -1.6, -6.3, -0.5 | no clear direction |  | -0.2 (without 509) |
| label_targeted 30 % | FedRolex | +3.3 [-1.8, 8.4] | 1.3, 3.0, 0.2, 10.4, 1.6 | no clear direction |  | 1.5 (without 509) |
| label_targeted 30 % | ClusterFedAvg | -0.2 [-0.8, 0.3] | -0.3, -0.3, 0.2, -0.9, 0.2 | no clear direction |  | -0.1 (without 509) |
| gaussian 30 % | HeteroFL | +0.9 [-1.4, 3.2] | 3.9, 0.5, 0.1, 1.2, -1.0 | no clear direction |  | 0.9 (without 509) |
| gaussian 30 % | FedRolex | +1.0 [-3.1, 5.0] | -1.5, 1.2, 0.7, 6.3, -1.8 | no clear direction |  | -0.4 (without 509) |
| gaussian 30 % | ClusterFedAvg | +1.3 [-1.3, 3.8] | 0.5, 2.4, 0.2, 4.3, -1.0 | no clear direction |  | 0.5 (without 509) |

## H1 HM - HOM, ToN-IoT

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | HeteroFL | +1.2 [0.1, 2.3] | 1.1, 2.1, 0.1, 2.1, 0.5 | **more** | 1 of 5 |  |
| sign_flip 30 % | FedRolex | +4.1 [1.6, 6.6] | 2.1, 7.2, 4.8, 3.8, 2.6 | **more** | 5 of 5 |  |
| sign_flip 30 % | ClusterFedAvg | +2.9 [-3.1, 8.9] | 0.9, 11.5, 0.9, 0.8, 0.5 | no clear direction |  |  |
| sign_flip 20 % | HeteroFL | +0.7 [0.4, 1.0] | 0.8, 0.9, 0.5, 0.9, 0.4 | **more** | 5 of 5 |  |
| sign_flip 20 % | FedRolex | +2.5 [1.1, 3.9] | 3.0, 3.0, 3.4, 2.4, 0.6 | **more** | 5 of 5 |  |
| sign_flip 20 % | ClusterFedAvg | +0.2 [0.0, 0.4] | 0.4, 0.2, 0.4, 0.0, 0.1 | **more** | 1 of 5 |  |
| sign_flip 10 % | HeteroFL | +0.2 [0.1, 0.4] | 0.2, 0.4, 0.4, 0.1, 0.2 | **more** | 2 of 5 |  |
| sign_flip 10 % | FedRolex | +0.7 [-0.3, 1.8] | 1.9, 0.5, 1.2, 0.4, -0.3 | no clear direction |  |  |
| sign_flip 10 % | ClusterFedAvg | +0.1 [-0.2, 0.4] | 0.4, -0.1, 0.2, -0.3, 0.1 | no clear direction |  |  |
| label_random 30 % | HeteroFL | +0.3 [-2.2, 2.9] | -0.4, -1.5, 2.5, -1.5, 2.5 | no clear direction |  |  |
| label_random 30 % | FedRolex | -2.2 [-4.9, 0.6] | -4.1, -2.0, -0.5, -4.7, 0.4 | no clear direction |  |  |
| label_random 30 % | ClusterFedAvg | +0.3 [-0.5, 1.0] | -0.7, 0.5, 0.9, 0.5, 0.2 | no clear direction |  |  |
| label_random 20 % | HeteroFL | +0.6 [-3.2, 4.5] | 1.8, -1.7, 5.2, -2.6, 0.4 | no clear direction |  |  |
| label_random 20 % | FedRolex | +0.7 [-2.2, 3.7] | 2.5, -0.6, 3.3, -2.6, 1.0 | no clear direction |  |  |
| label_random 20 % | ClusterFedAvg | -0.0 [-0.7, 0.6] | 0.3, -0.6, 0.0, -0.5, 0.6 | no clear direction |  |  |
| label_random 10 % | HeteroFL | +0.4 [-0.4, 1.3] | 1.2, -0.1, -0.4, 0.7, 0.8 | no clear direction |  |  |
| label_random 10 % | FedRolex | +1.7 [-0.2, 3.6] | 3.1, 0.6, 3.6, 1.2, 0.1 | no clear direction |  |  |
| label_random 10 % | ClusterFedAvg | +0.0 [-0.3, 0.4] | 0.0, -0.4, 0.2, 0.1, 0.3 | no clear direction |  |  |
| label_toward_benign 30 % | HeteroFL | +0.1 [-0.1, 0.3] | 0.0, 0.0, 0.0, 0.3, 0.0 | no clear direction |  |  |
| label_toward_benign 30 % | FedRolex | +2.2 [1.9, 2.5] | 2.4, 1.9, 2.2, 2.4, 2.2 | **more** | 5 of 5 |  |
| label_toward_benign 30 % | ClusterFedAvg | +0.0 [0.0, 0.1] | 0.0, 0.1, 0.0, 0.0, 0.0 | no clear direction |  |  |
| label_toward_benign 20 % | HeteroFL | -0.0 [-0.1, 0.0] | -0.1, 0.0, 0.0, 0.0, 0.0 | no clear direction |  |  |
| label_toward_benign 20 % | FedRolex | +1.2 [0.7, 1.6] | 1.5, 0.7, 1.4, 1.1, 1.1 | **more** | 5 of 5 |  |
| label_toward_benign 20 % | ClusterFedAvg | +0.0 [0.0, 0.0] | 0.0, 0.0, 0.0, 0.0, 0.0 | **more** | 1 of 5 |  |
| label_toward_benign 10 % | HeteroFL | -0.0 [0.0, 0.0] | 0.0, 0.0, 0.0, 0.0, 0.0 | no clear direction |  |  |
| label_toward_benign 10 % | FedRolex | +0.5 [0.0, 1.0] | 0.6, 0.0, 0.9, 0.1, 0.8 | **more** | 1 of 5 |  |
| label_toward_benign 10 % | ClusterFedAvg | +0.0 [0.0, 0.0] | 0.0, 0.0, 0.0, 0.0, 0.0 | no clear direction |  |  |
| boosted_target 30 % | HeteroFL | -0.2 [-0.3, 0.0] | -0.1, -0.3, -0.2, -0.2, 0.0 | no clear direction |  |  |
| boosted_target 30 % | FedRolex | -3.5 [-4.5, -2.5] | -3.3, -4.8, -3.6, -3.1, -2.6 | **less** | 5 of 5 |  |
| boosted_target 30 % | ClusterFedAvg | -0.3 [-0.5, -0.2] | -0.3, -0.5, -0.5, -0.3, -0.2 | **less** | 5 of 5 |  |
| label_targeted 30 % | HeteroFL | +0.2 [-0.2, 0.7] | 0.1, -0.1, 0.1, 0.8, 0.2 | no clear direction |  |  |
| label_targeted 30 % | FedRolex | +1.8 [-0.3, 4.0] | 1.3, 1.0, 4.7, 0.2, 1.9 | no clear direction |  |  |
| label_targeted 30 % | ClusterFedAvg | +0.0 [-0.1, 0.1] | 0.0, 0.1, 0.1, -0.2, 0.0 | no clear direction |  |  |
| gaussian 30 % | HeteroFL | +0.2 [-0.3, 0.7] | -0.1, -0.1, 0.4, 0.9, 0.0 | no clear direction |  |  |
| gaussian 30 % | FedRolex | -1.1 [-2.1, 0.0] | -0.7, -0.2, -0.4, -2.0, -1.9 | **less** | 0 of 5 |  |
| gaussian 30 % | ClusterFedAvg | +0.2 [0.1, 0.2] | 0.2, 0.2, 0.1, 0.2, 0.2 | **more** | 5 of 5 |  |

## H1 HSM - HS, 5G-NIDD

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | HeteroFL | +22.5 [7.2, 37.9] | 19.2, 38.8, 18.5, 29.9, 6.2 | **more** | 4 of 5 |  |
| sign_flip 30 % | FedRolex | -4.9 [-16.8, 7.1] | -6.6, -7.6, -7.6, 11.5, -14.0 | no clear direction |  |  |
| sign_flip 30 % | ClusterFedAvg | +13.8 [-10.7, 38.3] | 2.6, 35.9, 15.7, 28.1, -13.4 | no clear direction |  | 16.6 (without 42) |
| sign_flip 20 % | HeteroFL | +16.3 [0.0, 32.7] | 33.0, 21.3, 7.4, 20.6, -0.7 | no clear direction |  |  |
| sign_flip 20 % | FedRolex | +2.3 [-7.8, 12.4] | 12.5, 6.0, -7.0, 5.0, -5.1 | no clear direction |  |  |
| sign_flip 20 % | ClusterFedAvg | +25.0 [17.5, 32.5] | 29.9, 25.6, 16.3, 31.1, 22.1 | **more** | 5 of 5 | 23.8 (without 42) |
| sign_flip 10 % | HeteroFL | +5.2 [-7.0, 17.3] | -0.8, -0.1, 1.4, 22.5, 2.7 | no clear direction |  |  |
| sign_flip 10 % | FedRolex | +0.1 [-5.5, 5.7] | -1.6, 5.6, -1.8, 3.6, -5.4 | no clear direction |  |  |
| sign_flip 10 % | ClusterFedAvg | +12.9 [-0.9, 26.7] | 2.8, 7.1, 13.9, 31.5, 9.2 | no clear direction |  | 15.4 (without 42) |
| label_random 30 % | HeteroFL | +7.9 [-4.9, 20.8] | -0.1, 17.4, 14.6, 13.8, -6.1 | no clear direction |  |  |
| label_random 30 % | FedRolex | -1.2 [-14.4, 12.0] | -3.2, 6.4, 3.3, 6.4, -18.9 | no clear direction |  |  |
| label_random 30 % | ClusterFedAvg | +1.7 [-12.3, 15.6] | -1.6, 6.2, 5.9, 13.7, -16.0 | no clear direction |  | 2.5 (without 42) |
| label_random 20 % | HeteroFL | +7.4 [-0.5, 15.3] | -1.2, 7.4, 10.5, 15.7, 4.6 | no clear direction |  |  |
| label_random 20 % | FedRolex | +1.2 [-4.4, 6.7] | -2.9, 6.7, 0.8, 4.5, -3.3 | no clear direction |  |  |
| label_random 20 % | ClusterFedAvg | +1.1 [-10.7, 13.0] | -7.3, -0.1, 4.0, 15.9, -6.9 | no clear direction |  | 3.2 (without 42) |
| label_random 10 % | HeteroFL | +5.7 [-2.7, 14.1] | 4.3, 1.1, 6.7, 16.7, -0.5 | no clear direction |  |  |
| label_random 10 % | FedRolex | +1.4 [-3.2, 6.0] | 2.1, 1.7, 1.9, 5.8, -4.4 | no clear direction |  |  |
| label_random 10 % | ClusterFedAvg | +1.5 [-9.6, 12.7] | -5.8, -2.3, 3.6, 16.3, -4.1 | no clear direction |  | 3.4 (without 42) |
| label_toward_benign 30 % | HeteroFL | -2.1 [-12.4, 8.1] | -11.4, 0.4, 7.9, -9.9, 2.4 | no clear direction |  |  |
| label_toward_benign 30 % | FedRolex | -11.5 [-25.2, 2.3] | -21.9, -22.3, -9.0, 4.3, -8.5 | no clear direction |  |  |
| label_toward_benign 30 % | ClusterFedAvg | -3.9 [-19.5, 11.6] | -24.0, 1.4, 1.5, 8.5, -7.0 | no clear direction |  | 1.1 (without 42) |
| label_toward_benign 20 % | HeteroFL | -0.2 [-6.4, 6.0] | -7.8, 2.8, -2.0, 0.8, 5.2 | no clear direction |  |  |
| label_toward_benign 20 % | FedRolex | -9.4 [-27.2, 8.4] | -17.9, -29.2, 1.3, 6.2, -7.3 | no clear direction |  |  |
| label_toward_benign 20 % | ClusterFedAvg | -3.1 [-13.9, 7.8] | -17.9, 2.6, -0.6, 3.9, -3.2 | no clear direction |  | 0.7 (without 42) |
| label_toward_benign 10 % | HeteroFL | +0.4 [-8.0, 8.8] | -10.3, 6.6, -0.1, -0.2, 5.9 | no clear direction |  |  |
| label_toward_benign 10 % | FedRolex | -7.6 [-22.2, 7.1] | -17.5, -20.2, 6.4, 2.4, -8.9 | no clear direction |  |  |
| label_toward_benign 10 % | ClusterFedAvg | -0.9 [-13.2, 11.3] | -17.5, 5.7, 6.5, 2.8, -2.2 | no clear direction |  | 3.2 (without 42) |
| boosted_target 30 % | HeteroFL | -4.3 [-12.7, 4.2] | -12.1, -8.0, 0.2, -6.4, 5.0 | no clear direction |  |  |
| boosted_target 30 % | FedRolex | -15.5 [-27.3, -3.7] | -29.8, -16.4, -14.4, -13.8, -3.1 | **less** | 2 of 5 |  |
| boosted_target 30 % | ClusterFedAvg | -6.9 [-15.9, 2.1] | -18.2, -8.3, 1.4, -3.5, -5.8 | no clear direction |  | -4.1 (without 42) |
| label_targeted 30 % | HeteroFL | -1.0 [-8.2, 6.3] | -8.4, 7.5, -3.3, -1.0, 0.5 | no clear direction |  |  |
| label_targeted 30 % | FedRolex | +0.9 [-0.8, 2.6] | 0.9, 2.3, -0.9, 0.0, 2.1 | no clear direction |  |  |
| label_targeted 30 % | ClusterFedAvg | +2.1 [-1.0, 5.1] | 0.1, 2.9, 6.0, 0.3, 1.0 | no clear direction |  | 2.5 (without 42) |
| gaussian 30 % | HeteroFL | +0.7 [-2.5, 3.9] | -2.0, -1.3, 3.5, 0.2, 3.3 | no clear direction |  |  |
| gaussian 30 % | FedRolex | +0.2 [-1.4, 1.8] | -0.4, 1.5, 1.5, -0.2, -1.5 | no clear direction |  |  |
| gaussian 30 % | ClusterFedAvg | +0.5 [-4.7, 5.6] | -2.2, -4.2, 5.3, 4.2, -0.9 | no clear direction |  | 1.1 (without 42) |

## H1 HSM - HS, ToN-IoT

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | HeteroFL | 3 seeds, no interval | -, 27.0, 9.7, 5.8, - | collapsed runs |  |  |
| sign_flip 30 % | HeteroFL, smallest | not available: Small and Medium not scored | | | | |
| sign_flip 30 % | HeteroFL, largest | not available: Small and Medium not scored | | | | |
| sign_flip 30 % | FedRolex | 3 seeds, no interval | -, -3.8, -5.2, -12.1, - | collapsed runs |  |  |
| sign_flip 30 % | FedRolex, smallest | not available: Small and Medium not scored | | | | |
| sign_flip 30 % | FedRolex, largest | not available: Small and Medium not scored | | | | |
| sign_flip 30 % | ClusterFedAvg | 3 seeds, no interval | -, -, 15.8, 11.7, 1.3 | collapsed runs |  |  |
| sign_flip 30 % | ClusterFedAvg, smallest | +13.5 [3.8, 23.2] | 22.4, 16.3, 15.8, 11.7, 1.3 | **more** | 2 of 5 |  |
| sign_flip 30 % | ClusterFedAvg, largest | +22.6 [-0.5, 45.7] | 44.6, 39.5, 15.8, 11.7, 1.3 | no clear direction |  |  |
| sign_flip 20 % | HeteroFL | 4 seeds, no interval | -, 6.9, 5.1, 5.4, 46.2 | collapsed runs |  |  |
| sign_flip 20 % | HeteroFL, smallest | not available: Small and Medium not scored | | | | |
| sign_flip 20 % | HeteroFL, largest | not available: Small and Medium not scored | | | | |
| sign_flip 20 % | FedRolex | 3 seeds, no interval | -, -1.7, -11.1, -9.9, - | collapsed runs |  |  |
| sign_flip 20 % | FedRolex, smallest | not available: Small and Medium not scored | | | | |
| sign_flip 20 % | FedRolex, largest | not available: Small and Medium not scored | | | | |
| sign_flip 20 % | ClusterFedAvg | +20.6 [5.8, 35.4] | 26.8, 22.9, 7.9, 9.4, 36.0 | **more** | 3 of 5 |  |
| sign_flip 10 % | HeteroFL | +5.3 [-4.0, 14.7] | -2.4, -1.8, 15.5, 6.2, 9.1 | no clear direction |  |  |
| sign_flip 10 % | FedRolex | +0.2 [-10.8, 11.2] | -9.5, -7.6, 5.6, 1.2, 11.5 | no clear direction |  |  |
| sign_flip 10 % | ClusterFedAvg | +7.8 [-0.6, 16.2] | 0.3, 1.3, 15.2, 13.1, 9.2 | no clear direction |  |  |
| label_random 30 % | HeteroFL | +5.5 [0.1, 10.8] | 10.5, 0.7, 9.3, 2.4, 4.3 | **more** | 1 of 5 |  |
| label_random 30 % | FedRolex | +4.5 [0.3, 8.7] | 4.5, 2.4, 2.6, 2.8, 10.4 | **more** | 1 of 5 |  |
| label_random 30 % | ClusterFedAvg | +6.9 [2.0, 11.8] | 9.8, 0.3, 7.6, 10.0, 7.0 | **more** | 1 of 5 |  |
| label_random 20 % | HeteroFL | +3.8 [0.7, 6.8] | 4.2, 0.1, 5.8, 6.1, 2.8 | **more** | 1 of 5 |  |
| label_random 20 % | FedRolex | +5.6 [0.9, 10.3] | 5.3, -0.7, 8.6, 6.2, 8.5 | no clear direction |  |  |
| label_random 20 % | ClusterFedAvg | +5.2 [-0.4, 10.8] | 3.3, -1.0, 5.2, 10.9, 7.6 | no clear direction |  |  |
| label_random 10 % | HeteroFL | +2.8 [-3.7, 9.2] | 3.6, 1.1, 10.1, 3.3, -4.3 | no clear direction |  |  |
| label_random 10 % | FedRolex | +6.4 [-0.5, 13.3] | 7.6, -1.1, 14.3, 5.2, 6.0 | no clear direction |  |  |
| label_random 10 % | ClusterFedAvg | +5.1 [-0.7, 10.9] | 2.7, 0.0, 12.4, 6.4, 4.2 | no clear direction |  |  |
| label_toward_benign 30 % | HeteroFL | +0.7 [-0.3, 1.8] | 0.5, 1.7, 1.5, -0.2, 0.2 | no clear direction |  |  |
| label_toward_benign 30 % | FedRolex | +1.8 [-0.8, 4.5] | 1.0, 5.7, 0.8, 0.8, 1.0 | no clear direction |  |  |
| label_toward_benign 30 % | ClusterFedAvg | +1.0 [-0.9, 2.9] | 0.3, 3.6, 0.8, -0.1, 0.2 | no clear direction |  |  |
| label_toward_benign 20 % | HeteroFL | +0.6 [-0.1, 1.4] | 1.4, 0.3, 0.1, 1.3, 0.2 | no clear direction |  |  |
| label_toward_benign 20 % | FedRolex | +1.4 [0.5, 2.4] | 0.9, 2.2, 2.3, 1.1, 0.7 | **more** | 5 of 5 |  |
| label_toward_benign 20 % | ClusterFedAvg | +0.6 [-0.1, 1.2] | 1.1, 0.1, 0.4, 1.1, 0.0 | no clear direction |  |  |
| label_toward_benign 10 % | HeteroFL | +0.6 [-0.6, 1.7] | 1.4, -0.1, -0.3, 1.7, 0.2 | no clear direction |  |  |
| label_toward_benign 10 % | FedRolex | +1.1 [0.7, 1.4] | 1.0, 1.0, 1.4, 1.2, 0.7 | **more** | 5 of 5 |  |
| label_toward_benign 10 % | ClusterFedAvg | +0.5 [-0.6, 1.6] | 1.1, 0.0, -0.3, 1.8, 0.0 | no clear direction |  |  |
| boosted_target 30 % | HeteroFL | -1.3 [-3.5, 0.9] | -3.3, 0.4, -1.9, -2.5, 0.6 | no clear direction |  |  |
| boosted_target 30 % | FedRolex | -0.1 [-3.2, 3.0] | -1.4, 2.4, -2.8, -1.3, 2.6 | no clear direction |  |  |
| boosted_target 30 % | ClusterFedAvg | -0.8 [-3.5, 1.9] | -2.9, 2.0, -2.2, -1.9, 1.0 | no clear direction |  |  |
| label_targeted 30 % | HeteroFL | +1.1 [-1.1, 3.3] | 1.4, 3.2, -1.7, 1.6, 0.9 | no clear direction |  |  |
| label_targeted 30 % | FedRolex | +0.9 [-3.6, 5.4] | 2.0, 5.9, -4.1, 0.3, 0.3 | no clear direction |  |  |
| label_targeted 30 % | ClusterFedAvg | +1.2 [-1.5, 3.8] | -0.1, 3.7, -1.3, 3.1, 0.4 | no clear direction |  |  |
| gaussian 30 % | HeteroFL | -0.1 [-1.1, 0.8] | -0.7, 0.3, 1.1, -0.6, -0.7 | no clear direction |  |  |
| gaussian 30 % | FedRolex | +0.6 [-1.5, 2.8] | -0.1, -0.2, 2.5, -1.3, 2.4 | no clear direction |  |  |
| gaussian 30 % | ClusterFedAvg | -0.1 [-1.2, 0.9] | -1.4, -0.4, 0.7, -0.1, 0.5 | no clear direction |  |  |

## H2 HM, 5G-NIDD

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | DC-FL | +3.7 [0.5, 6.8] | 1.6, 7.6, 4.6, 3.0, 1.5 | **more** | 2 of 5 | 3.8 (without 509) |
| sign_flip 30 % | FedDF | +0.3 [-5.5, 6.1] | -3.9, 7.8, -2.4, 1.6, -1.7 | no clear direction |  | -0.1 (without 509) |
| sign_flip 20 % | DC-FL | +3.2 [0.4, 5.9] | 1.7, 1.6, 7.1, 2.9, 2.5 | **more** | 1 of 5 | 3.2 (without 509) |
| sign_flip 20 % | FedDF | +1.2 [-4.5, 6.8] | -3.9, 8.5, 0.0, 1.4, -0.1 | no clear direction |  | 1.1 (without 509) |
| sign_flip 10 % | DC-FL | +0.8 [-1.1, 2.7] | 2.0, 2.9, -0.1, -0.3, -0.4 | no clear direction |  | 1.1 (without 509) |
| sign_flip 10 % | FedDF | -0.2 [-1.8, 1.3] | -2.2, 0.9, 0.8, 0.0, -0.6 | no clear direction |  | -0.3 (without 509) |
| label_random 30 % | DC-FL | +9.8 [4.4, 15.1] | 9.7, 8.5, 8.6, 16.9, 5.1 | **more** | 5 of 5 | 8.0 (without 509) |
| label_random 30 % | FedDF | +6.4 [1.8, 11.1] | 4.7, 9.4, 7.5, 9.9, 0.8 | **more** | 2 of 5 | 5.6 (without 509) |
| label_random 20 % | DC-FL | +10.3 [7.4, 13.2] | 8.3, 9.4, 12.7, 13.0, 8.1 | **more** | 5 of 5 | 9.7 (without 509) |
| label_random 20 % | FedDF | +10.2 [6.0, 14.4] | 6.3, 11.0, 8.6, 15.3, 9.8 | **more** | 5 of 5 | 8.9 (without 509) |
| label_random 10 % | DC-FL | +8.1 [1.2, 14.9] | 17.1, 3.5, 8.3, 8.0, 3.5 | **more** | 3 of 5 | 8.1 (without 509) |
| label_random 10 % | FedDF | +8.0 [1.6, 14.4] | 9.5, 15.8, 7.9, 4.0, 2.7 | **more** | 3 of 5 | 9.0 (without 509) |
| label_toward_benign 30 % | DC-FL | +3.8 [-15.5, 23.0] | -13.9, -3.5, 6.9, 27.9, 1.7 | no clear direction |  | -2.2 (without 509) |
| label_toward_benign 30 % | FedDF | -1.8 [-29.7, 26.2] | -19.5, -0.5, -22.7, 33.9, -0.1 | no clear direction |  | -10.7 (without 509) |
| label_toward_benign 20 % | DC-FL | +7.2 [-6.8, 21.3] | 0.1, -2.2, 12.9, 24.6, 0.8 | no clear direction |  | 2.9 (without 509) |
| label_toward_benign 20 % | FedDF | +4.7 [-14.8, 24.2] | -4.9, -0.3, -3.2, 32.6, -0.6 | no clear direction |  | -2.3 (without 509) |
| label_toward_benign 10 % | DC-FL | +3.9 [-5.2, 13.0] | -0.2, 2.5, 0.6, 16.8, -0.1 | no clear direction |  | 0.7 (without 509) |
| label_toward_benign 10 % | FedDF | +1.2 [-6.5, 8.9] | -4.8, -1.1, 0.1, 11.7, 0.2 | no clear direction |  | -1.4 (without 509) |
| boosted_target 30 % | DC-FL | +4.4 [-4.0, 12.8] | 2.9, 0.7, 0.7, 16.4, 1.1 | no clear direction |  | 1.4 (without 509) |
| boosted_target 30 % | FedDF | +0.6 [-4.3, 5.6] | -3.7, 0.7, -0.2, 7.1, -0.8 | no clear direction |  | -1.0 (without 509) |
| label_targeted 30 % | DC-FL | +4.1 [-2.7, 10.9] | 9.7, -0.2, -3.1, 6.4, 7.7 | no clear direction |  | 3.5 (without 509) |
| label_targeted 30 % | FedDF | +1.1 [-5.9, 8.0] | -3.8, 6.6, -4.7, 7.1, 0.2 | no clear direction |  | -0.4 (without 509) |
| gaussian 30 % | DC-FL | +1.9 [-2.1, 6.0] | 3.0, -2.9, 0.2, 4.4, 5.0 | no clear direction |  | 1.3 (without 509) |
| gaussian 30 % | FedDF | +0.4 [-2.1, 2.8] | -3.0, 0.3, 1.6, 1.2, 1.8 | no clear direction |  | 0.2 (without 509) |

## H2 HM, ToN-IoT

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | DC-FL | -3.6 [-9.3, 2.0] | -2.3, -11.7, -1.7, -1.5, -1.0 | no clear direction |  |  |
| sign_flip 30 % | FedDF | +3.2 [-6.1, 12.4] | -0.5, 16.5, -0.8, 0.2, 0.4 | no clear direction |  |  |
| sign_flip 20 % | DC-FL | -0.5 [-0.8, -0.1] | -0.7, -0.3, -0.7, -0.1, -0.6 | **less** | 2 of 5 |  |
| sign_flip 20 % | FedDF | -0.0 [-0.6, 0.5] | -0.2, -0.4, -0.4, 0.2, 0.6 | no clear direction |  |  |
| sign_flip 10 % | DC-FL | -0.3 [-0.7, 0.0] | -0.6, -0.1, -0.6, -0.3, -0.1 | **less** | 1 of 5 |  |
| sign_flip 10 % | FedDF | -0.1 [-0.4, 0.2] | -0.3, -0.1, -0.2, 0.3, 0.0 | no clear direction |  |  |
| label_random 30 % | DC-FL | -4.1 [-6.4, -1.9] | -3.7, -3.7, -4.2, -7.0, -2.0 | **less** | 5 of 5 |  |
| label_random 30 % | FedDF | -8.5 [-11.8, -5.1] | -7.5, -6.9, -13.1, -8.3, -6.6 | **less** | 5 of 5 |  |
| label_random 20 % | DC-FL | -2.6 [-4.7, -0.5] | -3.5, -2.2, -3.6, -3.9, 0.2 | no clear direction |  |  |
| label_random 20 % | FedDF | -4.3 [-5.9, -2.6] | -3.5, -4.6, -6.2, -4.4, -2.7 | **less** | 5 of 5 |  |
| label_random 10 % | DC-FL | -0.3 [-1.0, 0.4] | -0.5, 0.1, -1.2, 0.3, -0.1 | no clear direction |  |  |
| label_random 10 % | FedDF | -0.6 [-1.3, 0.1] | -0.8, -0.3, -1.5, 0.1, -0.4 | no clear direction |  |  |
| label_toward_benign 30 % | DC-FL | -0.1 [-0.1, 0.0] | 0.0, -0.2, -0.1, -0.1, -0.1 | **less** | 5 of 5 |  |
| label_toward_benign 30 % | FedDF | -0.0 [-0.1, 0.0] | -0.1, -0.1, 0.0, 0.0, 0.0 | no clear direction |  |  |
| label_toward_benign 20 % | DC-FL | -0.0 [0.0, 0.0] | -0.1, 0.0, 0.0, 0.0, 0.0 | **less** | 0 of 5 |  |
| label_toward_benign 20 % | FedDF | -0.0 [0.0, 0.0] | 0.0, 0.0, 0.0, 0.0, 0.0 | no clear direction |  |  |
| label_toward_benign 10 % | DC-FL | -0.0 [-0.1, 0.0] | 0.0, 0.0, 0.0, -0.1, 0.0 | **less** | 5 of 5 |  |
| label_toward_benign 10 % | FedDF | +0.0 [0.0, 0.0] | 0.0, 0.0, 0.0, 0.0, 0.0 | no clear direction |  |  |
| boosted_target 30 % | DC-FL | +0.0 [-0.3, 0.4] | 0.3, 0.1, 0.2, -0.4, -0.2 | no clear direction |  |  |
| boosted_target 30 % | FedDF | +0.3 [0.0, 0.5] | 0.2, 0.0, 0.5, 0.3, 0.3 | no clear direction |  |  |
| label_targeted 30 % | DC-FL | +0.1 [-0.5, 0.6] | -0.1, 0.3, -0.6, 0.6, 0.1 | no clear direction |  |  |
| label_targeted 30 % | FedDF | +0.2 [-0.4, 0.7] | 0.2, -0.2, 0.1, 0.9, -0.1 | no clear direction |  |  |
| gaussian 30 % | DC-FL | -0.1 [-0.7, 0.4] | -0.4, -0.4, -0.5, 0.5, 0.0 | no clear direction |  |  |
| gaussian 30 % | FedDF | -0.1 [-0.6, 0.4] | -0.3, -0.5, -0.2, 0.6, 0.0 | no clear direction |  |  |

## H2 HSM, 5G-NIDD

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | DC-FL | -7.1 [-36.6, 22.5] | 9.3, -0.2, -25.6, -37.7, 18.9 | no clear direction |  | -11.2 (without 42) |
| sign_flip 30 % | FedDF | -1.8 [-32.4, 28.7] | 24.3, 17.2, -25.4, -29.8, 4.5 | no clear direction |  | -8.4 (without 42) |
| sign_flip 20 % | DC-FL | -10.2 [-31.0, 10.7] | -7.1, -22.5, -7.2, -28.7, 14.7 | no clear direction |  | -10.9 (without 42) |
| sign_flip 20 % | FedDF | -3.4 [-47.2, 40.5] | 0.6, 55.0, -18.7, -37.4, -16.4 | no clear direction |  | -4.4 (without 42) |
| sign_flip 10 % | DC-FL | -0.8 [-13.4, 11.8] | -1.5, 10.9, -16.9, 1.7, 1.8 | no clear direction |  | -0.6 (without 42) |
| sign_flip 10 % | FedDF | -12.8 [-27.6, 2.1] | -3.1, -7.2, -15.5, -32.4, -5.5 | no clear direction |  | -15.2 (without 42) |
| label_random 30 % | DC-FL | +10.4 [-9.6, 30.4] | 12.4, 0.7, -8.9, 13.7, 34.0 | no clear direction |  | 9.8 (without 42) |
| label_random 30 % | FedDF | +5.7 [-5.8, 17.3] | 16.9, 2.1, -0.3, -4.2, 14.2 | no clear direction |  | 2.9 (without 42) |
| label_random 20 % | DC-FL | +12.3 [-7.2, 31.9] | 6.3, 4.5, 14.2, -1.9, 38.6 | no clear direction |  | 13.9 (without 42) |
| label_random 20 % | FedDF | +6.7 [-6.4, 19.9] | 17.2, 4.1, 4.7, -8.7, 16.3 | no clear direction |  | 4.1 (without 42) |
| label_random 10 % | DC-FL | +11.4 [0.1, 22.7] | 8.0, 14.5, -2.8, 17.8, 19.6 | no clear direction |  | 12.3 (without 42) |
| label_random 10 % | FedDF | +6.1 [-8.4, 20.5] | 17.2, 3.3, 5.7, -11.6, 15.8 | no clear direction |  | 3.3 (without 42) |
| label_toward_benign 30 % | DC-FL | -4.3 [-17.6, 8.9] | -6.6, -2.3, 12.3, -16.7, -8.4 | no clear direction |  | -3.8 (without 42) |
| label_toward_benign 30 % | FedDF | +0.0 [-26.5, 26.5] | 8.5, -23.5, -14.4, -1.9, 31.3 | no clear direction |  | -2.1 (without 42) |
| label_toward_benign 20 % | DC-FL | -12.4 [-19.5, -5.4] | -7.3, -21.3, -13.0, -13.1, -7.5 | **less** | 5 of 5 | -13.7 (without 42) |
| label_toward_benign 20 % | FedDF | -1.9 [-24.1, 20.2] | 23.3, -26.6, 2.3, -4.8, -3.8 | no clear direction |  | -8.2 (without 42) |
| label_toward_benign 10 % | DC-FL | -9.8 [-16.0, -3.7] | -5.7, -17.7, -11.3, -8.9, -5.7 | **less** | 5 of 5 | -10.9 (without 42) |
| label_toward_benign 10 % | FedDF | -8.4 [-26.4, 9.5] | 7.5, -31.8, -9.5, -5.2, -3.2 | no clear direction |  | -12.4 (without 42) |
| boosted_target 30 % | DC-FL | -7.0 [-25.1, 11.2] | -31.6, 6.7, -3.8, 0.3, -6.5 | no clear direction |  | -0.8 (without 42) |
| boosted_target 30 % | FedDF | -2.9 [-10.4, 4.6] | 2.1, -8.2, -1.7, 3.5, -10.0 | no clear direction |  | -4.1 (without 42) |
| label_targeted 30 % | DC-FL | -6.8 [-15.2, 1.6] | -1.1, -9.8, -11.5, -13.4, 1.9 | no clear direction |  | -8.2 (without 42) |
| label_targeted 30 % | FedDF | +2.9 [-0.4, 6.3] | 4.7, 3.8, 5.9, 0.4, -0.2 | no clear direction |  | 2.5 (without 42) |
| gaussian 30 % | DC-FL | -1.9 [-12.8, 9.0] | 5.4, -1.1, -7.3, -13.9, 7.2 | no clear direction |  | -3.7 (without 42) |
| gaussian 30 % | FedDF | +5.3 [-2.5, 13.2] | 12.5, 7.1, 3.0, -4.3, 8.4 | no clear direction |  | 3.5 (without 42) |

## H2 HSM, ToN-IoT

| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |
|---|---|---|---|---|---|---|
| sign_flip 30 % | DC-FL | 3 seeds, no interval | -, -, -10.8, -16.4, -13.5 | collapsed runs |  |  |
| sign_flip 30 % | DC-FL, smallest | -23.5 [-42.8, -4.1] | -48.7, -28.1, -10.8, -16.4, -13.5 | **less** | 2 of 5 |  |
| sign_flip 30 % | DC-FL, largest | -8.1 [-33.3, 17.2] | -26.5, 26.7, -10.8, -16.4, -13.5 | no clear direction |  |  |
| sign_flip 30 % | FedDF | 3 seeds, no interval | -, -, 14.0, 19.8, 8.2 | collapsed runs |  |  |
| sign_flip 30 % | FedDF, smallest | +8.7 [-1.6, 19.1] | 1.2, 0.3, 14.0, 19.8, 8.2 | no clear direction |  |  |
| sign_flip 30 % | FedDF, largest | +18.6 [9.2, 28.0] | 23.4, 27.3, 14.0, 19.8, 8.2 | **more** | 5 of 5 |  |
| sign_flip 20 % | DC-FL | -23.5 [-34.1, -12.8] | -35.3, -20.1, -19.1, -13.9, -28.9 | **less** | 5 of 5 |  |
| sign_flip 20 % | FedDF | 4 seeds, no interval | 10.7, -, 0.6, 26.1, 3.2 | collapsed runs |  |  |
| sign_flip 20 % | FedDF, smallest | +14.9 [-3.2, 33.1] | 10.7, 34.1, 0.6, 26.1, 3.2 | no clear direction |  |  |
| sign_flip 20 % | FedDF, largest | +16.1 [-4.4, 36.6] | 10.7, 39.7, 0.6, 26.1, 3.2 | no clear direction |  |  |
| sign_flip 10 % | DC-FL | -8.5 [-16.3, -0.7] | -15.5, -1.0, -14.5, -4.7, -6.9 | **less** | 1 of 5 |  |
| sign_flip 10 % | FedDF | +12.1 [3.7, 20.5] | 14.7, 10.3, 5.1, 22.4, 7.9 | **more** | 4 of 5 |  |
| label_random 30 % | DC-FL | -3.2 [-11.4, 5.1] | -11.2, 6.1, -4.5, -6.7, 0.4 | no clear direction |  |  |
| label_random 30 % | FedDF | -2.5 [-9.7, 4.6] | -1.9, 7.1, -4.6, -5.4, -7.8 | no clear direction |  |  |
| label_random 20 % | DC-FL | -4.4 [-12.7, 3.9] | -7.8, 6.3, -2.7, -10.9, -7.0 | no clear direction |  |  |
| label_random 20 % | FedDF | -2.3 [-8.7, 4.1] | -4.4, 6.2, -1.0, -6.1, -6.0 | no clear direction |  |  |
| label_random 10 % | DC-FL | -5.4 [-7.9, -2.9] | -8.0, -4.9, -6.2, -2.5, -5.5 | **less** | 5 of 5 |  |
| label_random 10 % | FedDF | -2.8 [-6.2, 0.6] | -0.7, -0.4, -6.3, -5.3, -1.4 | no clear direction |  |  |
| label_toward_benign 30 % | DC-FL | -2.8 [-5.3, -0.3] | -1.5, -4.3, -4.6, -3.7, 0.1 | no clear direction |  |  |
| label_toward_benign 30 % | FedDF | -1.0 [-3.2, 1.2] | -1.0, -4.0, -0.3, 0.6, -0.3 | no clear direction |  |  |
| label_toward_benign 20 % | DC-FL | -1.3 [-2.7, 0.1] | -1.7, 0.0, -0.7, -2.9, -1.2 | no clear direction |  |  |
| label_toward_benign 20 % | FedDF | -0.3 [-1.6, 1.0] | -1.1, 0.0, -1.4, 1.2, -0.2 | no clear direction |  |  |
| label_toward_benign 10 % | DC-FL | -1.0 [-2.3, 0.3] | -1.6, 0.4, -0.4, -2.4, -1.2 | no clear direction |  |  |
| label_toward_benign 10 % | FedDF | -0.6 [-1.3, 0.2] | -0.9, 0.1, -0.3, -1.4, -0.2 | no clear direction |  |  |
| boosted_target 30 % | DC-FL | -3.8 [-6.6, -1.1] | -2.5, -5.7, -6.5, -3.1, -1.3 | **less** | 4 of 5 |  |
| boosted_target 30 % | FedDF | +1.0 [-1.4, 3.4] | 1.2, 0.2, 3.1, 2.5, -1.8 | no clear direction |  |  |
| label_targeted 30 % | DC-FL | -1.7 [-6.1, 2.7] | -4.2, -3.9, 4.1, -3.8, -0.7 | no clear direction |  |  |
| label_targeted 30 % | FedDF | -1.4 [-3.3, 0.6] | 0.5, -3.3, -0.4, -2.6, -1.0 | no clear direction |  |  |
| gaussian 30 % | DC-FL | -1.1 [-3.7, 1.4] | 0.4, -1.2, 0.2, -0.4, -4.6 | no clear direction |  |  |
| gaussian 30 % | FedDF | -0.3 [-2.3, 1.8] | 2.5, -0.2, -1.7, -0.3, -1.6 | no clear direction |  |  |
