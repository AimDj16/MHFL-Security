# 5G-NIDD: how far the results rest on UDPFlood and Benign

Correction after the IDS freeze, 26 December 2026. Tools: `tools/ids/check_5g_pattern.py` and `tools/ids/check_same_rows.py` (counts, need the prepared data of a lab PC) and `tools/ids/ids_pair.py` (tables below). Nothing was trained and no saved result was changed.

## What was counted, on the files our runs trained on

Rows that are equal in every feature once `Offset` is left out. `Offset` is the position of a record in the recording file, not a property of the traffic. `Seq`, `SrcTCPBase` and `DstTCPBase` are already set to zero.

| Rows | UDPFlood | of them equal to a Benign row | Benign | of them equal to a UDPFlood row |
|---|---:|---:|---:|---:|
| Client training rows | 288,125 | 209,624 (73 %) | 300,965 | 171,755 (57 %) |
| Development rows | 45,733 | 44,836 (98 %) | 47,771 | 31,517 (66 %) |

- **One pattern** holds 40,813 UDPFlood rows (89 %) and 23,887 Benign rows (50 %) of the development split.
- No UDPFlood or Benign pattern of the development split occurs in the client training rows (0 of 45,733 and 0 of 47,771). This is how the split was made (equal rows stay together), so it is no fault by itself. The fault is that both classes share the same patterns, and that one of them is so large.
- So on 5G-NIDD only `Offset` can tell most UDPFlood rows from Benign ones, in training and in evaluation.
- The reserved test set was not opened.

**No other attack class has this problem** (`tools/ids/check_same_rows.py`, 26 December). Counted for every attack class of both datasets, client training rows and development rows: on 5G-NIDD the other seven classes, HTTPFlood included, share 0.0 % of their rows with Benign once `Offset` is left out. On ToN-IoT all nine classes share 0.0 % with normal in all 881 features. Only exactly equal rows are counted, not similar ones.

## Clean runs, UDPFlood called Benign

180 models of the main grid (method, size and seed): median 3.4 % in rounds 65-96 and 2.8 % in round 256. Above 50 %: 3 models in rounds 65-96 and 8 in round 256 (HOM 1, HM 2, HSM 5). A model that misses exactly the one large pattern calls 89.2 % Benign. Several of these models are close to that (seed 509 Small in HOM: 89.4 % in rounds 65-96, 85.9 % in round 256).

## What follows

1. **Flip to Benign and boosted flip on 5G-NIDD.** Only 10.8 % of the UDPFlood rows lie outside the one pattern, so every rise above 10.8 points must come partly from it. With the plain flip in HS (+47.0 points) at least 37 points do, with the boosted flip in HS (+84.9) at least 74. The attack is real, but on this dataset it is measured almost only on one pattern that `Offset` alone separates. Report it with this limit, never as evidence for a main message.
2. **macro-F1.** The nine-class value stays the main number. The value without the two classes stands beside it for every 5G-NIDD result (below), also where it looks better.
3. **Main messages.** (1) Non-IID data and sign flip 30 %: +27.0 moderate, without the pair +29.2 weak. ToN-IoT stays strong. (3) ClusterFedAvg at sign flip 20 %: +25.0 and +23.6, both strong. (4) Size gap: at 20 % +49.3 and +46.6, both strong. At 30 % +36.0 weak, without the pair +33.0 and **not clear**, so the message rests on 20 % (exploratory). (5) DC-FL, random flip 30 %: +9.8 and +11.7, both strong. FedDF +6.4 weak and +9.0 strong.
4. **The macro-F1 damage of the flip to Benign disappears** without the pair: HS minus HOM +5.4 becomes +0.2 at 30 %. It lies in the two classes only.
5. **The pilot range "6 to 91 points"** (IDS-ATTACKS-v1, seeds 17 and 29) is a raw rate without a clean run beside it. It is no paper result. Of its 91 %, at least 80 points lie in the one pattern.

## Sentence for the paper (meaning, not wording)

Say that 5G-NIDD contains UDPFlood and Benign records that are identical except for `Offset` (98 % of the UDPFlood evaluation rows), that one pattern makes up 89 % of them, that results on this pair are therefore limited, and that macro-F1 is also given without the two classes.

# Every 5G-NIDD macro-F1 result, both versions

Damage in points, rounds 65-96, positive is more damage. Bold is clear. Per seed: 42, 211, 307, 509, 701.

132 complete contrasts: 20 clear with the pair, 13 without it. 119 keep their status. 1 clear ones change their sign.
Check of the method: macro-F1 of all nine classes from the same table differs from the registered one by at most 2.8 points in a contrast and 9.3 in a single model, because the registered one averages rounds and this one takes them together. 4 of the 13 changes come from that and not from the pair.

## Non-IID against IID data, FedAvg

| Attack | Contrast | macro-F1, all nine classes (main number) | Without UDPFlood and Benign | Changes? |
|---|---|---|---|---|
| Sign flip 30 % | HS - HOM | **+27.0 [5.9, 48.1]** moderate 3/5<br>+34.1 +21.6 +14.2 +12.0 +53.2 | **+29.2 [1.8, 56.6]** weak 1/5<br>+41.0 +26.2 +4.4 +14.2 +60.1 |  |
| Sign flip 20 % | HS - HOM | +3.1 [-4.8, 10.9]<br>-4.1 -3.2 +8.3 +9.1 +5.3 | +3.3 [-5.4, 12.1]<br>-4.5 -3.6 +6.5 +11.5 +6.8 |  |
| Sign flip 10 % | HS - HOM | +1.0 [-2.9, 4.8]<br>-2.3 -1.0 +1.1 +1.1 +5.9 | +1.0 [-2.8, 4.8]<br>-2.2 -0.9 +0.8 +1.4 +5.8 |  |
| Random flip 30 % | HS - HOM | +12.4 [-6.7, 31.4]<br>+19.0 -1.0 +2.2 +5.5 +36.2 | +13.9 [-8.5, 36.4]<br>+24.1 +0.8 +1.8 +1.8 +41.1 |  |
| Random flip 20 % | HS - HOM | +6.8 [-1.9, 15.6]<br>+15.9 -0.7 +0.0 +9.3 +9.6 | +7.7 [-3.4, 18.8]<br>+21.8 +0.7 -0.1 +5.4 +10.6 |  |
| Random flip 10 % | HS - HOM | +4.0 [-1.5, 9.5]<br>+3.7 +5.6 -3.5 +7.3 +7.0 | +4.6 [-1.9, 11.2]<br>+5.6 +7.7 -4.3 +4.8 +9.2 |  |
| Gaussian 30 % | HS - HOM | +2.2 [-2.2, 6.7]<br>+3.5 +0.2 -2.0 +7.5 +1.9 | +0.7 [-2.9, 4.3]<br>+0.6 +0.3 -3.5 +4.5 +1.7 |  |
| UDPFlood to SYNFlood 30 % | HS - HOM | +3.3 [-0.5, 7.2]<br>+0.0 +6.3 +3.4 +6.5 +0.3 | +2.6 [-1.0, 6.2]<br>+2.1 +7.3 -0.4 +3.1 +0.9 |  |
| Flip to Benign 30 % | HS - HOM | **+5.4 [2.9, 7.8]** strong 5/5<br>+5.0 +7.3 +2.7 +7.3 +4.5 | +0.2 [-1.3, 1.7]<br>+0.3 -1.8 +0.4 +1.5 +0.5 | no longer clear |
| Flip to Benign 20 % | HS - HOM | **+5.5 [3.1, 7.9]** strong 5/5<br>+4.3 +8.7 +4.4 +6.1 +4.0 | +0.7 [-0.4, 1.7]<br>-0.2 +0.5 +0.2 +1.9 +0.9 | no longer clear |
| Flip to Benign 10 % | HS - HOM | **+3.7 [1.5, 5.9]** strong 5/5<br>+4.2 +5.3 +1.1 +5.2 +2.8 | +0.6 [-0.2, 1.3]<br>+0.2 +0.6 +0.4 +1.6 +0.2 | no longer clear |
| Boosted flip 30 % | HS - HOM | -1.0 [-6.2, 4.3]<br>-0.4 +1.8 -2.3 +3.6 -7.4 | -0.5 [-3.5, 2.6]<br>+2.4 +0.0 -2.9 +1.3 -3.1 |  |

## H1: mixed sizes against the same size

| Attack | Contrast | macro-F1, all nine classes (main number) | Without UDPFlood and Benign | Changes? |
|---|---|---|---|---|
| Sign flip 30 % | HM, HeteroFL | +2.1 [-1.9, 6.0]<br>+2.3 +2.6 +6.9 -1.6 +0.1 | +2.3 [-3.0, 7.5]<br>+2.8 +2.8 +8.5 -3.0 +0.2 |  |
| Sign flip 30 % | HM, FedRolex | **+2.6 [0.9, 4.3]** moderate 3/5<br>+3.3 +4.1 +0.6 +3.1 +1.8 | **+1.8 [0.5, 3.1]** weak 2/5<br>+2.8 +2.9 +0.7 +1.7 +0.9 |  |
| Sign flip 30 % | HM, ClusterFedAvg | -0.0 [-1.2, 1.2]<br>+0.2 -1.6 +0.9 +0.2 +0.3 | -0.1 [-1.7, 1.5]<br>+0.0 -2.2 +1.4 +0.1 +0.1 |  |
| Sign flip 30 % | HSM, HeteroFL | **+22.5 [7.2, 37.9]** moderate 4/5<br>+19.2 +38.8 +18.5 +29.9 +6.2 | **+22.1 [3.2, 41.0]** weak 1/5<br>+13.8 +39.2 +23.7 +32.7 +1.0 |  |
| Sign flip 30 % | HSM, FedRolex | -4.9 [-16.8, 7.1]<br>-6.6 -7.6 -7.6 +11.5 -14.0 | -6.2 [-22.2, 9.9]<br>-10.6 -13.4 +3.2 +10.9 -20.9 |  |
| Sign flip 30 % | HSM, ClusterFedAvg | +13.8 [-10.7, 38.3]<br>+2.6 +35.9 +15.7 +28.1 -13.4 | +11.2 [-16.0, 38.3]<br>-2.0 +32.2 +21.8 +24.4 -20.5 |  |
| Sign flip 20 % | HM, HeteroFL | -0.8 [-4.3, 2.6]<br>+0.5 -1.7 +2.0 -5.2 +0.3 | -0.7 [-4.3, 2.9]<br>+1.0 -1.8 +2.0 -5.3 +0.4 |  |
| Sign flip 20 % | HM, FedRolex | **+0.5 [0.0, 1.0]** weak 2/5<br>+0.8 +0.1 +0.9 +0.6 +0.1 | -0.1 [-0.7, 0.4]<br>+0.3 -0.3 +0.4 -0.2 -0.7 | no longer clear (also with all nine classes, rounds taken together) |
| Sign flip 20 % | HM, ClusterFedAvg | -0.7 [-2.7, 1.3]<br>+0.3 -3.5 -0.1 -0.2 +0.0 | -0.8 [-3.2, 1.6]<br>+0.4 -4.2 -0.1 -0.3 +0.0 |  |
| Sign flip 20 % | HSM, HeteroFL | +16.3 [0.0, 32.7]<br>+33.0 +21.3 +7.4 +20.6 -0.7 | +16.0 [-4.9, 36.9]<br>+34.1 +27.3 +1.9 +21.7 -5.2 |  |
| Sign flip 20 % | HSM, FedRolex | +2.3 [-7.8, 12.4]<br>+12.5 +6.0 -7.0 +5.0 -5.1 | +2.0 [-10.1, 14.1]<br>+15.7 +5.5 -7.6 +3.7 -7.2 |  |
| Sign flip 20 % | HSM, ClusterFedAvg | **+25.0 [17.5, 32.5]** strong 5/5<br>+29.9 +25.6 +16.3 +31.1 +22.1 | **+23.6 [12.5, 34.7]** strong 5/5<br>+29.7 +31.7 +10.8 +27.9 +17.9 |  |
| Sign flip 10 % | HM, HeteroFL | -1.1 [-4.7, 2.5]<br>+1.0 +0.3 -0.4 -6.2 +0.0 | -1.0 [-5.0, 2.9]<br>+1.5 +0.3 -0.6 -6.5 +0.1 |  |
| Sign flip 10 % | HM, FedRolex | -0.2 [-0.6, 0.3]<br>-0.3 +0.5 -0.3 -0.2 -0.5 | -0.6 [-1.3, 0.2]<br>-0.8 +0.5 -0.5 -1.0 -1.0 |  |
| Sign flip 10 % | HM, ClusterFedAvg | -0.3 [-1.1, 0.4]<br>-0.1 -1.3 -0.5 +0.0 +0.1 | -0.4 [-1.4, 0.5]<br>-0.1 -1.7 -0.6 -0.0 +0.2 |  |
| Sign flip 10 % | HSM, HeteroFL | +5.2 [-7.0, 17.3]<br>-0.8 -0.1 +1.4 +22.5 +2.7 | +6.9 [-7.7, 21.5]<br>-1.5 +1.4 +2.3 +27.6 +4.8 |  |
| Sign flip 10 % | HSM, FedRolex | +0.1 [-5.5, 5.7]<br>-1.6 +5.7 -1.8 +3.6 -5.4 | -0.0 [-5.2, 5.2]<br>-2.7 +4.4 -0.9 +4.1 -5.1 |  |
| Sign flip 10 % | HSM, ClusterFedAvg | +12.9 [-0.9, 26.7]<br>+2.8 +7.1 +13.9 +31.5 +9.2 | +14.1 [-1.4, 29.6]<br>+5.8 +9.3 +12.6 +35.9 +6.7 |  |
| Random flip 30 % | HM, HeteroFL | +0.8 [-5.3, 7.0]<br>+3.4 -6.7 +6.4 -0.8 +1.9 | +0.5 [-8.4, 9.4]<br>+5.4 -8.6 +7.9 -5.6 +3.3 |  |
| Random flip 30 % | HM, FedRolex | **+5.5 [1.0, 10.0]** weak 1/5<br>+8.9 +0.8 +3.7 +9.4 +4.6 | +5.4 [-0.4, 11.3]<br>+10.9 -2.0 +5.7 +5.4 +7.1 | no longer clear (also with all nine classes, rounds taken together) |
| Random flip 30 % | HM, ClusterFedAvg | +0.8 [-2.6, 4.1]<br>+0.3 -2.7 +0.0 +1.6 +4.6 | +0.7 [-3.7, 5.2]<br>-0.1 -4.2 +0.1 +2.0 +5.7 |  |
| Random flip 30 % | HSM, HeteroFL | +7.9 [-4.9, 20.8]<br>-0.1 +17.4 +14.6 +13.8 -6.1 | +8.5 [-7.4, 24.5]<br>-3.0 +18.6 +18.0 +16.8 -7.7 |  |
| Random flip 30 % | HSM, FedRolex | -1.2 [-14.4, 12.0]<br>-3.2 +6.4 +3.3 +6.4 -18.9 | -2.1 [-17.3, 13.1]<br>-5.0 +6.9 +4.5 +5.4 -22.4 |  |
| Random flip 30 % | HSM, ClusterFedAvg | +1.7 [-12.3, 15.6]<br>-1.6 +6.2 +5.9 +13.7 -16.0 | +1.5 [-16.2, 19.3]<br>-1.2 +9.6 +5.0 +15.8 -21.5 |  |
| Random flip 20 % | HM, HeteroFL | +0.3 [-3.0, 3.7]<br>+4.1 -3.0 -0.5 -0.6 +1.7 | +0.1 [-4.7, 5.0]<br>+6.0 -2.9 -0.1 -3.7 +1.5 |  |
| Random flip 20 % | HM, FedRolex | +2.9 [-0.3, 6.1]<br>+5.5 +1.0 -0.5 +4.8 +3.8 | +1.6 [-3.6, 6.8]<br>+6.2 -1.0 -2.2 -1.3 +6.2 |  |
| Random flip 20 % | HM, ClusterFedAvg | -0.9 [-2.0, 0.2]<br>+0.3 -1.7 -1.8 -0.4 -0.7 | -1.1 [-2.7, 0.5]<br>+0.5 -1.7 -2.9 -0.5 -0.9 |  |
| Random flip 20 % | HSM, HeteroFL | +7.4 [-0.5, 15.3]<br>-1.2 +7.4 +10.5 +15.7 +4.6 | +6.8 [-4.7, 18.4]<br>-5.7 +10.8 +6.3 +19.5 +3.3 |  |
| Random flip 20 % | HSM, FedRolex | +1.2 [-4.4, 6.7]<br>-2.9 +6.7 +0.8 +4.5 -3.3 | -0.1 [-6.9, 6.6]<br>-5.5 +7.5 -1.4 +3.1 -4.5 |  |
| Random flip 20 % | HSM, ClusterFedAvg | +1.1 [-10.7, 13.0]<br>-7.3 -0.1 +4.0 +15.9 -6.9 | -0.9 [-15.7, 13.9]<br>-7.8 +1.8 -4.0 +18.2 -12.8 |  |
| Random flip 10 % | HM, HeteroFL | +0.3 [-3.1, 3.7]<br>+4.3 -1.4 +1.6 -2.6 -0.3 | +0.2 [-5.1, 5.5]<br>+6.2 -1.8 +2.3 -5.2 -0.5 |  |
| Random flip 10 % | HM, FedRolex | +2.0 [-2.2, 6.1]<br>+1.7 +4.7 -2.4 +5.7 +0.1 | -0.3 [-3.6, 3.0]<br>+1.3 +2.5 -4.4 +0.3 -1.1 |  |
| Random flip 10 % | HM, ClusterFedAvg | -0.6 [-1.3, 0.1]<br>-0.3 -1.4 -0.5 +0.0 -1.0 | -0.7 [-1.6, 0.2]<br>-0.3 -1.6 -0.5 +0.2 -1.3 |  |
| Random flip 10 % | HSM, HeteroFL | +5.7 [-2.7, 14.1]<br>+4.3 +1.1 +6.7 +16.7 -0.5 | +6.1 [-5.4, 17.6]<br>+3.6 +2.2 +7.1 +21.1 -3.6 |  |
| Random flip 10 % | HSM, FedRolex | +1.4 [-3.2, 6.0]<br>+2.1 +1.7 +1.9 +5.8 -4.4 | +0.5 [-5.2, 6.3]<br>+2.0 +1.7 +1.6 +4.7 -7.4 |  |
| Random flip 10 % | HSM, ClusterFedAvg | +1.5 [-9.6, 12.7]<br>-5.8 -2.3 +3.6 +16.3 -4.1 | +1.3 [-12.4, 14.9]<br>-5.3 -0.6 +2.8 +19.1 -9.6 |  |
| Gaussian 30 % | HM, HeteroFL | +0.9 [-1.4, 3.2]<br>+3.9 +0.5 +0.1 +1.2 -1.0 | +0.2 [-1.9, 2.3]<br>+2.8 +0.9 -0.2 -1.0 -1.4 |  |
| Gaussian 30 % | HM, FedRolex | +1.0 [-3.1, 5.0]<br>-1.5 +1.2 +0.7 +6.3 -1.8 | +0.6 [-2.8, 3.9]<br>-1.8 +1.6 +0.7 +4.5 -2.2 |  |
| Gaussian 30 % | HM, ClusterFedAvg | +1.3 [-1.3, 3.8]<br>+0.5 +2.4 +0.2 +4.3 -1.0 | +0.6 [-1.4, 2.6]<br>+0.2 +3.1 -0.0 +1.1 -1.3 |  |
| Gaussian 30 % | HSM, HeteroFL | +0.7 [-2.5, 3.9]<br>-2.0 -1.3 +3.5 +0.2 +3.3 | +1.1 [-2.8, 5.0]<br>-0.8 -2.2 +4.7 -0.4 +4.2 |  |
| Gaussian 30 % | HSM, FedRolex | +0.2 [-1.4, 1.8]<br>-0.4 +1.5 +1.5 -0.2 -1.5 | +1.6 [-1.0, 4.3]<br>+3.8 +1.7 +3.3 +0.9 -1.5 |  |
| Gaussian 30 % | HSM, ClusterFedAvg | +0.5 [-4.7, 5.6]<br>-2.2 -4.2 +5.3 +4.2 -0.9 | +0.7 [-3.4, 4.8]<br>+3.1 -4.0 +1.9 +3.9 -1.4 |  |
| UDPFlood to SYNFlood 30 % | HM, HeteroFL | -1.4 [-5.0, 2.1]<br>+1.0 +0.2 -1.6 -6.3 -0.5 | -2.1 [-8.7, 4.6]<br>+3.3 -0.0 -1.8 -10.9 -0.7 |  |
| UDPFlood to SYNFlood 30 % | HM, FedRolex | +3.3 [-1.8, 8.4]<br>+1.3 +3.0 +0.2 +10.4 +1.6 | **+6.2 [4.0, 8.4]** strong 5/5<br>+6.0 +6.1 +4.6 +9.2 +5.2 | becomes clear (also with all nine classes, rounds taken together) |
| UDPFlood to SYNFlood 30 % | HM, ClusterFedAvg | -0.2 [-0.8, 0.3]<br>-0.3 -0.3 +0.2 -0.9 +0.2 | -0.3 [-1.0, 0.4]<br>-0.4 -0.5 +0.2 -1.2 +0.2 |  |
| UDPFlood to SYNFlood 30 % | HSM, HeteroFL | -1.0 [-8.2, 6.3]<br>-8.4 +7.5 -3.3 -1.0 +0.5 | -1.6 [-10.6, 7.4]<br>-11.0 +8.8 -4.6 -1.2 -0.2 |  |
| UDPFlood to SYNFlood 30 % | HSM, FedRolex | +0.9 [-0.8, 2.6]<br>+0.9 +2.3 -0.9 +0.0 +2.1 | **+3.1 [1.1, 5.2]** strong 5/5<br>+1.6 +5.5 +4.2 +2.2 +2.1 | becomes clear (also with all nine classes, rounds taken together) |
| UDPFlood to SYNFlood 30 % | HSM, ClusterFedAvg | +2.1 [-1.0, 5.1]<br>+0.1 +2.9 +6.0 +0.3 +1.0 | +1.5 [-1.6, 4.6]<br>-0.3 +1.8 +5.7 -0.4 +0.8 |  |
| Flip to Benign 30 % | HM, HeteroFL | -2.6 [-6.5, 1.3]<br>-2.0 +0.1 -3.6 -7.4 +0.0 | -3.3 [-10.0, 3.3]<br>-2.8 -1.9 +0.7 -12.6 -0.0 |  |
| Flip to Benign 30 % | HM, FedRolex | +3.8 [-1.3, 8.9]<br>+1.0 +2.7 +0.3 +10.6 +4.4 | +0.6 [-1.3, 2.4]<br>-1.0 -1.1 +1.3 +2.0 +1.6 |  |
| Flip to Benign 30 % | HM, ClusterFedAvg | +0.1 [-1.3, 1.5]<br>+1.5 -1.7 +0.5 +0.1 -0.0 | -0.3 [-1.7, 1.1]<br>+0.1 -2.3 +0.7 +0.1 -0.1 |  |
| Flip to Benign 30 % | HSM, HeteroFL | -0.4 [-5.2, 4.3]<br>-5.5 +1.1 +4.9 -1.9 -1.0 | -0.2 [-3.6, 3.1]<br>-3.6 +0.9 +3.4 -0.0 -1.8 |  |
| Flip to Benign 30 % | HSM, FedRolex | -2.9 [-5.6, -0.2]<br>-5.4 -4.0 -2.6 +0.4 -2.8 | -0.9 [-2.2, 0.5]<br>-0.4 +0.9 -1.6 -1.7 -1.4 |  |
| Flip to Benign 30 % | HSM, ClusterFedAvg | -0.6 [-5.3, 4.1]<br>-6.6 +3.1 -0.4 +2.2 -1.3 | +0.3 [-2.0, 2.5]<br>-1.4 +3.0 -1.4 +0.4 +0.6 |  |
| Flip to Benign 20 % | HM, HeteroFL | -1.9 [-5.7, 1.9]<br>-2.2 -0.4 +0.1 -7.1 -0.1 | -2.7 [-9.1, 3.8]<br>-2.0 +0.1 +0.6 -11.7 -0.1 |  |
| Flip to Benign 20 % | HM, FedRolex | **+4.6 [0.2, 9.0]** weak 2/5<br>+1.1 +3.3 +4.0 +10.6 +4.1 | +1.0 [-0.7, 2.7]<br>-1.1 +1.7 +1.3 +2.6 +0.5 | no longer clear |
| Flip to Benign 20 % | HM, ClusterFedAvg | +0.1 [-0.2, 0.5]<br>-0.2 -0.0 +0.5 +0.2 +0.3 | +0.3 [-0.1, 0.6]<br>-0.1 +0.3 +0.7 +0.1 +0.3 |  |
| Flip to Benign 20 % | HSM, HeteroFL | -0.6 [-3.7, 2.5]<br>-5.0 +0.8 +0.9 +0.1 +0.2 | -1.0 [-3.7, 1.8]<br>-4.5 -0.2 +1.4 -0.1 -1.4 |  |
| Flip to Benign 20 % | HSM, FedRolex | -2.1 [-5.4, 1.3]<br>-4.0 -5.2 +0.1 +1.3 -2.7 | -0.1 [-2.1, 1.8]<br>+0.0 +2.4 -1.3 -0.2 -1.5 |  |
| Flip to Benign 20 % | HSM, ClusterFedAvg | -0.4 [-3.7, 3.0]<br>-4.4 +3.1 -0.5 +0.8 -0.8 | +0.3 [-1.6, 2.3]<br>-0.7 +3.0 -1.0 +0.2 +0.2 |  |
| Flip to Benign 10 % | HM, HeteroFL | -1.7 [-5.9, 2.5]<br>-0.9 -0.1 +0.5 -7.7 -0.4 | -2.4 [-9.0, 4.1]<br>-0.6 +0.3 +0.5 -11.9 -0.6 |  |
| Flip to Benign 10 % | HM, FedRolex | +4.1 [-0.6, 8.8]<br>+0.6 +2.2 +2.4 +10.1 +5.3 | +1.1 [-0.5, 2.8]<br>-0.7 +1.7 +0.7 +2.9 +1.0 |  |
| Flip to Benign 10 % | HM, ClusterFedAvg | +0.2 [-0.2, 0.6]<br>+0.0 +0.2 +0.3 -0.2 +0.7 | +0.3 [-0.3, 0.9]<br>+0.1 +0.3 +0.4 -0.3 +0.9 |  |
| Flip to Benign 10 % | HSM, HeteroFL | -0.6 [-3.3, 2.1]<br>-4.4 +1.0 +0.1 -0.2 +0.5 | -0.9 [-2.4, 0.6]<br>-2.7 -0.6 +0.6 -0.3 -1.3 |  |
| Flip to Benign 10 % | HSM, FedRolex | -1.5 [-4.3, 1.2]<br>-4.0 -3.1 +1.2 +0.4 -2.1 | -0.0 [-1.4, 1.3]<br>-0.2 +1.9 -0.8 -0.4 -0.6 |  |
| Flip to Benign 10 % | HSM, ClusterFedAvg | +0.2 [-3.4, 3.8]<br>-4.5 +3.3 +1.6 +0.8 -0.1 | +0.5 [-1.0, 1.9]<br>-1.0 +2.2 +0.3 +0.3 +0.7 |  |
| Boosted flip 30 % | HM, HeteroFL | -0.6 [-6.8, 5.7]<br>+1.2 +4.9 -0.8 -8.8 +0.7 | -1.6 [-10.9, 7.7]<br>+2.5 +3.6 -0.1 -14.7 +0.9 |  |
| Boosted flip 30 % | HM, FedRolex | **-4.7 [-6.5, -2.9]** strong 5/5<br>-3.0 -5.1 -6.8 -3.8 -4.9 | -0.7 [-3.8, 2.4]<br>+1.3 -2.1 -2.5 -3.0 +2.6 | no longer clear |
| Boosted flip 30 % | HM, ClusterFedAvg | -0.0 [-1.2, 1.2]<br>-0.6 +0.5 +1.3 -1.1 -0.2 | -0.5 [-2.3, 1.2]<br>-0.6 -2.0 +1.6 -1.5 -0.2 |  |
| Boosted flip 30 % | HSM, HeteroFL | +1.0 [-3.2, 5.3]<br>-3.9 +1.5 +3.0 -0.4 +5.0 | +2.8 [-0.4, 6.1]<br>-0.8 +4.0 +4.2 +1.1 +5.7 |  |
| Boosted flip 30 % | HSM, FedRolex | **-5.2 [-6.9, -3.5]** strong 5/5<br>-7.2 -3.7 -4.2 -5.4 -5.3 | -1.5 [-5.5, 2.4]<br>+2.0 +1.3 -1.9 -3.5 -5.6 | no longer clear |
| Boosted flip 30 % | HSM, ClusterFedAvg | -0.3 [-3.0, 2.5]<br>-3.9 +0.8 -0.2 +0.1 +1.9 | +2.0 [-0.5, 4.4]<br>+1.2 +4.0 -0.6 +1.3 +4.0 |  |

## H2: server training against ClusterFedAvg

| Attack | Contrast | macro-F1, all nine classes (main number) | Without UDPFlood and Benign | Changes? |
|---|---|---|---|---|
| Sign flip 30 % | HM, FedDF | +0.3 [-5.5, 6.1]<br>-3.9 +7.8 -2.4 +1.6 -1.7 | +0.5 [-6.5, 7.6]<br>-4.7 +9.7 -2.7 +2.3 -1.9 |  |
| Sign flip 30 % | HM, DCFL-S4 | **+3.7 [0.5, 6.8]** weak 2/5<br>+1.6 +7.6 +4.6 +3.0 +1.5 | +4.2 [-0.0, 8.4]<br>+1.7 +9.9 +4.3 +3.1 +1.9 | no longer clear |
| Sign flip 30 % | HSM, FedDF | -1.8 [-32.4, 28.7]<br>+24.3 +17.2 -25.4 -29.8 +4.5 | +1.7 [-31.2, 34.7]<br>+32.4 +21.7 -24.0 -26.6 +5.0 |  |
| Sign flip 30 % | HSM, DCFL-S4 | -7.1 [-36.6, 22.5]<br>+9.3 -0.2 -25.6 -37.7 +18.9 | -8.3 [-41.2, 24.6]<br>+8.2 -0.4 -37.0 -34.8 +22.5 |  |
| Sign flip 20 % | HM, FedDF | +1.2 [-4.5, 6.8]<br>-3.9 +8.5 +0.0 +1.4 -0.1 | +1.8 [-5.8, 9.3]<br>-5.1 +11.6 +0.2 +2.3 -0.1 |  |
| Sign flip 20 % | HM, DCFL-S4 | **+3.2 [0.4, 5.9]** weak 1/5<br>+1.7 +1.6 +7.1 +2.9 +2.5 | **+3.8 [0.1, 7.6]** weak 1/5<br>+1.8 +1.6 +9.1 +3.5 +3.1 |  |
| Sign flip 20 % | HSM, FedDF | -3.4 [-47.2, 40.5]<br>+0.6 +55.0 -18.7 -37.4 -16.4 | +0.2 [-43.6, 43.9]<br>+7.0 +57.1 -13.1 -35.9 -14.2 |  |
| Sign flip 20 % | HSM, DCFL-S4 | -10.2 [-31.0, 10.7]<br>-7.1 -22.5 -7.2 -28.7 +14.7 | -9.5 [-38.2, 19.1]<br>-10.3 -26.9 -11.6 -27.9 +29.0 |  |
| Sign flip 10 % | HM, FedDF | -0.2 [-1.8, 1.3]<br>-2.2 +0.9 +0.8 -0.0 -0.6 | -0.2 [-1.9, 1.6]<br>-2.3 +1.1 +1.1 -0.1 -0.7 |  |
| Sign flip 10 % | HM, DCFL-S4 | +0.8 [-1.1, 2.7]<br>+2.0 +2.9 -0.1 -0.3 -0.4 | +0.9 [-1.4, 3.3]<br>+2.4 +3.6 -0.2 -0.3 -0.7 |  |
| Sign flip 10 % | HSM, FedDF | -12.8 [-27.6, 2.1]<br>-3.1 -7.2 -15.5 -32.4 -5.5 | -14.4 [-30.8, 2.0]<br>-6.7 -9.6 -14.6 -37.0 -4.2 |  |
| Sign flip 10 % | HSM, DCFL-S4 | -0.8 [-13.4, 11.8]<br>-1.5 +10.9 -16.9 +1.7 +1.8 | +0.1 [-16.1, 16.3]<br>-5.7 +13.9 -19.2 +2.8 +8.7 |  |
| Random flip 30 % | HM, FedDF | **+6.4 [1.8, 11.1]** weak 2/5<br>+4.7 +9.4 +7.5 +9.9 +0.8 | **+9.0 [3.4, 14.7]** strong 5/5<br>+7.7 +14.4 +11.6 +9.4 +2.2 |  |
| Random flip 30 % | HM, DCFL-S4 | **+9.8 [4.4, 15.1]** strong 5/5<br>+9.7 +8.5 +8.6 +16.9 +5.1 | **+11.7 [7.7, 15.6]** strong 5/5<br>+11.7 +11.0 +11.9 +16.3 +7.3 |  |
| Random flip 30 % | HSM, FedDF | +5.7 [-5.8, 17.3]<br>+16.9 +2.1 -0.3 -4.2 +14.2 | +8.6 [-4.9, 22.0]<br>+20.0 +0.8 +4.3 -2.5 +20.3 |  |
| Random flip 30 % | HSM, DCFL-S4 | +10.4 [-9.6, 30.4]<br>+12.4 +0.7 -8.9 +13.7 +34.0 | +14.8 [-13.3, 42.9]<br>+15.6 -4.6 -7.2 +21.7 +48.6 |  |
| Random flip 20 % | HM, FedDF | **+10.2 [6.0, 14.4]** strong 5/5<br>+6.3 +11.0 +8.6 +15.3 +9.8 | **+12.7 [9.6, 15.9]** strong 5/5<br>+9.2 +14.8 +11.7 +15.5 +12.4 |  |
| Random flip 20 % | HM, DCFL-S4 | **+10.3 [7.4, 13.2]** strong 5/5<br>+8.3 +9.4 +12.7 +13.0 +8.1 | **+11.8 [7.9, 15.7]** strong 5/5<br>+10.0 +12.7 +16.8 +11.1 +8.4 |  |
| Random flip 20 % | HSM, FedDF | +6.7 [-6.4, 19.9]<br>+17.2 +4.1 +4.7 -8.7 +16.3 | +10.4 [-6.0, 26.9]<br>+19.2 +3.3 +10.7 -7.5 +26.4 |  |
| Random flip 20 % | HSM, DCFL-S4 | +12.3 [-7.2, 31.9]<br>+6.3 +4.5 +14.2 -1.9 +38.6 | +18.4 [-9.4, 46.1]<br>+4.7 +4.7 +24.6 +2.8 +55.0 |  |
| Random flip 10 % | HM, FedDF | **+8.0 [1.6, 14.4]** moderate 3/5<br>+9.5 +15.8 +7.9 +4.0 +2.7 | +9.2 [-0.8, 19.2]<br>+12.7 +20.3 +10.2 +1.1 +1.6 | no longer clear |
| Random flip 10 % | HM, DCFL-S4 | **+8.1 [1.2, 14.9]** moderate 3/5<br>+17.1 +3.5 +8.3 +8.0 +3.5 | **+9.2 [0.3, 18.1]** weak 1/5<br>+21.2 +4.4 +10.5 +5.5 +4.5 |  |
| Random flip 10 % | HSM, FedDF | +6.1 [-8.4, 20.5]<br>+17.2 +3.3 +5.7 -11.6 +15.8 | +6.9 [-11.7, 25.6]<br>+18.8 +0.7 +6.8 -14.6 +22.9 |  |
| Random flip 10 % | HSM, DCFL-S4 | +11.4 [0.1, 22.7]<br>+8.0 +14.5 -2.8 +17.8 +19.6 | +13.1 [-3.2, 29.4]<br>+0.5 +17.1 -2.1 +25.3 +24.8 |  |
| Gaussian 30 % | HM, FedDF | +0.4 [-2.1, 2.8]<br>-3.0 +0.3 +1.6 +1.2 +1.8 | +0.5 [-1.8, 2.9]<br>-2.2 +0.2 +2.3 +0.1 +2.3 |  |
| Gaussian 30 % | HM, DCFL-S4 | +1.9 [-2.1, 6.0]<br>+3.0 -2.9 +0.2 +4.4 +5.0 | +2.5 [-3.5, 8.5]<br>+4.6 -4.8 -0.1 +6.3 +6.5 |  |
| Gaussian 30 % | HSM, FedDF | +5.3 [-2.5, 13.2]<br>+12.5 +7.1 +3.0 -4.3 +8.4 | +6.8 [-2.1, 15.6]<br>+13.5 +3.0 +10.8 -3.9 +10.6 |  |
| Gaussian 30 % | HSM, DCFL-S4 | -1.9 [-12.8, 9.0]<br>+5.4 -1.1 -7.3 -13.9 +7.2 | -3.8 [-13.2, 5.6]<br>-6.3 -2.0 -4.6 -13.4 +7.5 |  |
| UDPFlood to SYNFlood 30 % | HM, FedDF | +1.1 [-5.9, 8.0]<br>-3.8 +6.6 -4.7 +7.1 +0.2 | +1.2 [-5.9, 8.2]<br>-2.4 +8.7 -5.5 +4.8 +0.3 |  |
| UDPFlood to SYNFlood 30 % | HM, DCFL-S4 | +4.1 [-2.7, 10.9]<br>+9.7 -0.2 -3.1 +6.4 +7.7 | +4.3 [-4.4, 13.1]<br>+13.7 -0.1 -3.5 +2.3 +9.4 |  |
| UDPFlood to SYNFlood 30 % | HSM, FedDF | +2.9 [-0.4, 6.3]<br>+4.7 +3.8 +5.9 +0.4 -0.2 | +2.9 [-0.5, 6.2]<br>+5.6 +3.6 +5.1 +0.4 -0.4 |  |
| UDPFlood to SYNFlood 30 % | HSM, DCFL-S4 | -6.8 [-15.2, 1.6]<br>-1.1 -9.8 -11.5 -13.4 +1.9 | -7.2 [-16.5, 2.1]<br>-0.5 -9.9 -12.8 -14.8 +2.0 |  |
| Flip to Benign 30 % | HM, FedDF | -1.1 [-9.0, 6.8]<br>-7.4 -0.3 -6.1 +8.7 -0.4 | -1.1 [-3.9, 1.6]<br>-4.7 -0.3 -1.5 +1.3 -0.5 |  |
| Flip to Benign 30 % | HM, DCFL-S4 | +2.6 [-2.2, 7.5]<br>-2.1 +0.8 +2.1 +8.5 +3.7 | **+2.5 [0.7, 4.3]** moderate 4/5<br>+1.2 +1.9 +1.4 +3.2 +4.7 | becomes clear |
| Flip to Benign 30 % | HSM, FedDF | +1.8 [-4.6, 8.3]<br>+7.2 -5.8 +3.0 -0.7 +5.4 | +2.1 [-4.1, 8.4]<br>+5.1 -0.4 +9.5 -0.8 -2.7 |  |
| Flip to Benign 30 % | HSM, DCFL-S4 | -2.2 [-9.5, 5.1]<br>-1.2 -0.3 +0.7 -12.5 +2.1 | -1.5 [-9.3, 6.3]<br>+0.2 +1.9 -3.5 -11.2 +5.1 |  |
| Flip to Benign 20 % | HM, FedDF | +1.0 [-5.5, 7.5]<br>-3.3 -0.0 -1.1 +10.1 -0.6 | -0.2 [-3.1, 2.8]<br>-3.2 +0.1 -0.5 +3.4 -0.7 |  |
| Flip to Benign 20 % | HM, DCFL-S4 | +2.4 [-2.8, 7.7]<br>+0.8 -1.8 +1.0 +9.4 +2.7 | +1.3 [-2.7, 5.2]<br>+1.0 -1.9 -1.6 +5.4 +3.4 |  |
| Flip to Benign 20 % | HSM, FedDF | -1.1 [-7.8, 5.6]<br>+6.4 -8.5 -2.9 -1.2 +0.4 | -0.7 [-3.6, 2.1]<br>+1.5 -2.8 -3.3 -0.5 +1.5 |  |
| Flip to Benign 20 % | HSM, DCFL-S4 | -5.2 [-14.6, 4.1]<br>-1.1 -14.1 -4.2 -11.2 +4.5 | -2.8 [-12.5, 7.0]<br>+0.1 -9.7 -1.0 -11.3 +8.1 |  |
| Flip to Benign 10 % | HM, FedDF | +0.4 [-3.0, 3.8]<br>-2.1 -0.9 -0.5 +5.1 +0.4 | +0.0 [-2.1, 2.2]<br>-1.6 -0.9 -0.6 +2.8 +0.5 |  |
| Flip to Benign 10 % | HM, DCFL-S4 | +2.0 [-1.9, 6.0]<br>+0.4 +2.7 +0.1 +7.3 -0.3 | +1.6 [-1.1, 4.4]<br>+0.5 +3.4 +0.2 +4.6 -0.5 |  |
| Flip to Benign 10 % | HSM, FedDF | -0.0 [-7.9, 7.9]<br>+2.4 -8.9 +8.3 +0.8 -2.7 | +2.1 [-5.5, 9.7]<br>+1.1 -2.4 +12.4 +2.2 -2.8 |  |
| Flip to Benign 10 % | HSM, DCFL-S4 | -2.3 [-9.3, 4.7]<br>-0.9 -1.6 -2.4 -11.2 +4.5 | +0.0 [-9.3, 9.4]<br>+0.0 +4.6 -0.2 -12.0 +7.8 |  |
| Boosted flip 30 % | HM, FedDF | +0.6 [-2.2, 3.5]<br>-0.5 +2.9 -2.0 +3.2 -0.5 | +0.7 [-2.2, 3.6]<br>-0.1 +3.6 -2.3 +2.5 -0.3 |  |
| Boosted flip 30 % | HM, DCFL-S4 | +3.4 [-0.5, 7.3]<br>+7.6 +0.9 +0.1 +5.3 +3.2 | +3.4 [-1.0, 7.8]<br>+9.2 +0.9 +0.2 +2.7 +4.0 |  |
| Boosted flip 30 % | HSM, FedDF | -0.1 [-2.4, 2.2]<br>+2.3 +0.0 -2.9 -0.3 +0.3 | +0.7 [-2.7, 4.1]<br>+2.7 +2.1 -2.3 -2.3 +3.2 |  |
| Boosted flip 30 % | HSM, DCFL-S4 | -4.5 [-13.4, 4.4]<br>-13.0 -0.1 -1.1 -11.2 +3.0 | -3.6 [-14.2, 7.0]<br>-9.4 -0.9 +0.6 -14.8 +6.6 |  |

## Gap between the worst and the best size, ClusterFedAvg in HSM against FedAvg in HS (exploratory)

| Attack | All nine classes | Without UDPFlood and Benign |
|---|---|---|
| Sign flip 30 % | **+36.0 [8.7, 63.2]** weak 2/5<br>+13.5 +10.9 +48.6 +57.4 +49.5 | +33.0 [0.3, 65.8]<br>-4.1 +14.4 +48.8 +53.8 +52.3 |
| Sign flip 20 % | **+49.3 [43.4, 55.2]** strong 5/5<br>+52.8 +52.9 +41.3 +48.8 +50.6 | **+46.6 [33.9, 59.2]** strong 5/5<br>+38.8 +64.2 +45.3 +40.7 +43.8 |
| Sign flip 10 % | **+33.7 [17.4, 50.0]** strong 5/5<br>+19.3 +19.3 +43.0 +42.9 +44.0 | **+31.5 [15.9, 47.1]** strong 5/5<br>+12.8 +25.0 +43.2 +40.4 +36.0 |
| Random flip 30 % | +15.3 [0.3, 30.2]<br>+13.0 +17.1 +25.9 -4.1 +24.4 | +13.9 [-8.1, 35.9]<br>-7.3 +20.2 +24.1 -1.9 +34.4 |
