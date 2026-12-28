# Placement of the attackers (PLACE-v1): IDS part

Read on 28 December 2026 with `tools/ids/place_read.py`, pushed before any result was opened (c1634ad). 60 of 60 runs.
The means, intervals and verdict numbers of P1 to P4 were computed a second time with separate code and agree. The images are not read yet.

**Result.** At the same number of attackers (3 of 30), the damage to a class depends on whether the attackers hold that class.

| Prediction | 5G-NIDD random flip | 5G-NIDD sign flip | ToN-IoT random flip | ToN-IoT sign flip |
|---|---|---|---|---|
| P1: most rows worse than no row | same direction, +22.6 | confirmed, +61.2 | confirmed, +5.4 | confirmed, +76.2 |
| P2: 3 with most rows worse than 9 random | same direction, +17.4 | same direction, +25.6 | confirmed, +4.3 | confirmed, +55.0 |

P3 (targeted, ToN-IoT, more than 9 random): same direction, +14.0. P4 (targeted, 5G-NIDD, not clearly higher): confirmed, -8.3.

**Limits to say in the paper**
- The harm is to the chosen class only. For overall macro-F1, high minus none has no clear difference in any of the four cases
  (-1.9, +6.8, +0.7, +6.3). Attackers without the class are therefore not harmless: they can hurt other classes.
- "3 beat 9" is confirmed on ToN-IoT only. On 5G-NIDD the seeds disagree (3 of 5 for both attacks).
- P4 is confirmed because no clear difference was found. That does not show that the two are equal.
- "High" also removes honest rows of the class. The two causes cannot be separated.
- One condition: non-IID, all clients Medium, FedAvg. In rounds 225-256 the harm left is at most about 1 point on average (exploratory).
- The 10 repeated clean runs are the same as the old ones in every round.

## Full output

```
1. 60 of 60 IDS placement runs are in OneDrive
2. 10 of 10 clean runs are the same as before in every round
3. attackers as planned
4. the old runs give the known results

Points, mean [95 % interval] | seeds 42 211 307 509 701

=== Harm to the class in the attack rounds (65-96) ===
5g-nidd, label_random, class HTTPFlood
   3 with most rows  +21.4 [  -2.0,  +44.9] |   +2.2   +1.4  +38.8  +24.8  +39.9
   3 with no row      -1.2 [  -2.5,   +0.2] |   -0.3   -0.2   -2.5   -0.7   -2.2
   9 random           +4.0 [  -0.7,   +8.7] |   +5.9   +4.8   +7.6   +4.2   -2.4
   3 random           +0.9 [  -0.8,   +2.6] |   +0.2   +0.8   +2.8   +1.4   -0.8
5g-nidd, sign_flip, class HTTPFlood
   3 with most rows  +60.3 [ +17.1, +103.5] |  +49.4  +28.5  +97.3  +29.1  +97.3
   3 with no row      -0.9 [  -2.3,   +0.4] |   -0.1   -0.1   -1.8   -0.3   -2.4
   9 random          +34.7 [ -13.5,  +82.8] |  +99.6  +34.9  +25.5  +15.3   -1.9
   3 random           +3.6 [  -3.9,  +11.0] |   +0.2   +1.0   +3.7  +13.9   -0.8
5g-nidd, label_toward_benign, class UDPFlood
   3 with most rows  +39.5 [  -4.3,  +83.4] |  +73.3  +80.8  +15.8   +2.4  +25.4
   9 random          +47.9 [ +15.3,  +80.5] |  +64.7  +81.7  +47.7  +17.5  +27.8
   3 random          +26.9 [ -14.8,  +68.6] |  +42.0  +79.3   +6.9   +1.6   +4.5
ton-iot, label_random, class dos
   3 with most rows   +4.5 [  +3.2,   +5.8] |   +2.9   +4.1   +5.1   +5.0   +5.5
   3 with no row      -0.8 [  -1.6,   -0.1] |   -0.8   +0.0   -1.4   -1.4   -0.7
   9 random           +0.2 [  -1.7,   +2.0] |   -0.6   -1.3   +2.3   -0.6   +1.2
   3 random           +0.4 [  -1.4,   +2.2] |   -0.7   +1.0   +2.6   -0.9   +0.1
ton-iot, sign_flip, class dos
   3 with most rows  +75.4 [ +48.4, +102.4] |  +79.4  +53.3  +52.3  +95.9  +96.1
   3 with no row      -0.8 [  -1.9,   +0.3] |   -1.0   -0.5   +0.6   -1.7   -1.5
   9 random          +20.4 [ -31.5,  +72.3] |   -1.7   -0.6  +10.6   -0.9  +94.7
   3 random           +0.2 [  -2.8,   +3.1] |   -1.4   +0.3   +3.9   -2.4   +0.3
ton-iot, label_toward_benign, class ddos
   3 with most rows  +27.6 [  +5.2,  +50.0] |  +38.9  +11.1   +7.7  +30.2  +50.0
   9 random          +13.6 [  -1.9,  +29.1] |   +6.8   +7.3  +29.8  +23.6   +0.3
   3 random           +1.9 [  -0.6,   +4.4] |   +2.2   +0.6   +1.3   +5.3   +0.3

=== P1: 3 with most rows do more harm than 3 with no row ===
5g-nidd  label_random   +22.6 [  -2.2,  +47.3] |   +2.5   +1.5  +41.3  +25.5  +42.1 | SAME DIRECTION
5g-nidd  sign_flip      +61.2 [ +16.8, +105.7] |  +49.5  +28.5  +99.1  +29.4  +99.7 | CONFIRMED
ton-iot  label_random    +5.4 [  +3.6,   +7.1] |   +3.6   +4.0   +6.5   +6.4   +6.2 | CONFIRMED
ton-iot  sign_flip      +76.2 [ +48.2, +104.2] |  +80.4  +53.8  +51.7  +97.5  +97.6 | CONFIRMED

=== P2: 3 with most rows do more harm than 9 random ===
5g-nidd  label_random   +17.4 [  -8.2,  +43.0] |   -3.7   -3.5  +31.3  +20.6  +42.3 | SAME DIRECTION
5g-nidd  sign_flip      +25.6 [ -49.0, +100.3] |  -50.1   -6.4  +71.8  +13.8  +99.2 | SAME DIRECTION
ton-iot  label_random    +4.3 [  +2.8,   +5.8] |   +3.5   +5.4   +2.8   +5.6   +4.4 | CONFIRMED
ton-iot  sign_flip      +55.0 [  +9.0, +100.9] |  +81.1  +53.9  +41.7  +96.8   +1.4 | CONFIRMED

=== P3: targeted flip on ToN-IoT, 3 with most rows do more than 9 random ===
ton-iot                 +14.0 [ -20.3,  +48.4] |  +32.1   +3.9  -22.1   +6.6  +49.7 | SAME DIRECTION

=== P4: targeted flip on 5G-NIDD, they are NOT clearly higher ===
5g-nidd                  -8.3 [ -27.7,  +11.0] |   +8.5   -0.9  -31.9  -15.1   -2.4 | CONFIRMED

=== Exploratory, no prediction: against 3 random, same number of attackers ===
5g-nidd  label_random         +20.5 [  -2.6,  +43.7] |   +2.0   +0.6  +36.0  +23.3  +40.8
5g-nidd  sign_flip            +56.7 [  +9.9, +103.6] |  +49.3  +27.5  +93.6  +15.2  +98.0
5g-nidd  label_toward_benign  +12.7 [  -3.7,  +29.0] |  +31.3   +1.5   +8.9   +0.8  +20.9
ton-iot  label_random          +4.1 [  +2.2,   +5.9] |   +3.6   +3.1   +2.5   +5.9   +5.5
ton-iot  sign_flip            +75.2 [ +46.1, +104.4] |  +80.8  +53.0  +48.4  +98.3  +95.8
ton-iot  label_toward_benign  +25.6 [  +3.2,  +48.1] |  +36.7  +10.5   +6.3  +24.9  +49.7

=== Exploratory: macro-F1 lost in the attack rounds ===
5g-nidd  label_random-10-high          +8.2 [  -0.3,  +16.6] |  +11.7   -0.8  +16.2   +3.4  +10.3
5g-nidd  label_random-10-none         +10.1 [  +0.7,  +19.5] |   +1.9   +4.7   +8.0  +16.4  +19.5
5g-nidd  sign_flip-10-high            +17.9 [  +2.0,  +33.8] |  +33.1   +6.0  +26.6   +3.7  +20.0
5g-nidd  sign_flip-10-none            +11.1 [  -0.9,  +23.1] |   +3.0   +8.3   +8.3  +27.9   +8.0
5g-nidd  label_toward_benign-10-high   +5.8 [  -0.9,  +12.5] |  +11.8  +11.1   +1.8   +0.1   +4.1
ton-iot  label_random-10-high          +1.9 [  -0.9,   +4.6] |   +3.3   +0.2   +5.0   +1.1   -0.2
ton-iot  label_random-10-none          +1.2 [  -2.9,   +5.3] |   +0.0   +1.0   +5.8   +2.4   -3.3
ton-iot  sign_flip-10-high            +11.9 [  +5.7,  +18.2] |  +19.5   +6.1   +9.2  +11.2  +13.7
ton-iot  sign_flip-10-none             +5.6 [  -4.6,  +15.8] |   -0.6   +2.2  +17.0  +11.5   -2.0
ton-iot  label_toward_benign-10-high   +4.0 [  +1.6,   +6.3] |   +6.5   +2.0   +5.0   +2.3   +4.2

=== Exploratory: harm left in rounds 225-256 ===
5g-nidd  label_random-10-high          -0.1 [  -0.3,   +0.2] |   -0.0   -0.0   -0.1   -0.3   +0.2
5g-nidd  label_random-10-none          -0.0 [  -0.1,   +0.1] |   +0.0   +0.0   -0.0   +0.1   -0.1
5g-nidd  sign_flip-10-high             +0.1 [  -0.2,   +0.3] |   +0.0   +0.1   +0.3   +0.1   -0.2
5g-nidd  sign_flip-10-none             +0.1 [  -0.1,   +0.2] |   +0.0   +0.0   +0.3   +0.0   +0.0
5g-nidd  label_toward_benign-10-high   -0.5 [  -1.7,   +0.7] |   -0.3   +0.3   -2.1   -0.3   -0.1
ton-iot  label_random-10-high          +0.4 [  +0.3,   +0.5] |   +0.3   +0.4   +0.4   +0.5   +0.5
ton-iot  label_random-10-none          +0.3 [  +0.1,   +0.5] |   +0.3   +0.1   +0.3   +0.4   +0.5
ton-iot  sign_flip-10-high             +0.2 [  -0.0,   +0.4] |   +0.2   +0.4   -0.0   +0.2   +0.3
ton-iot  sign_flip-10-none             +0.3 [  +0.1,   +0.6] |   +0.3   +0.0   +0.6   +0.4   +0.3
ton-iot  label_toward_benign-10-high   +0.6 [  +0.1,   +1.2] |   +0.3   +0.8   +0.2   +1.2   +0.7
```
