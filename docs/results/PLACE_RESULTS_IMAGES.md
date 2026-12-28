# Placement of the attackers (PLACE-v1): image part and all four datasets

Read on 28 December 2026 with `tools/ids/place_read_images.py`, pushed before any PLACE image result was opened (4c5fcaa), after the IDS part
was read. 60 of 60 runs, none collapsed. The means, intervals and verdict numbers of P1 to P3 were computed a second time with separate code and agree.
The IDS part is in `PLACE_RESULTS_IDS.md`.

| Prediction | 5G-NIDD | ToN-IoT | CIFAR-10 | Fashion-MNIST |
|---|---|---|---|---|
| P1 sign flip: most worse than none | **+61.2 confirmed** | **+76.2 confirmed** | **+57.7 confirmed** | **+87.3 confirmed** |
| P1 random flip | +22.6 same direction | **+5.4 confirmed** | **+33.5 confirmed** | **+4.7 confirmed** |
| P2 sign flip: 3 with most worse than 9 random | +25.6 same direction | **+55.0 confirmed** | +12.8 same direction | **+39.0 confirmed** |
| P2 random flip | +17.4 same direction | **+4.3 confirmed** | +16.0 same direction | +0.1 same direction (no real difference) |
| P3 targeted: 3 with most more than 9 random | P4, not clearly higher: -8.3 confirmed | +14.0 same direction | +10.3 same direction | -5.4 **not confirmed** |

P1: 7 of 8 confirmed. P2: 3 of 8 confirmed. P3: 0 of 3 confirmed. P4: confirmed.

**Limits to say in the paper**
- Fashion-MNIST, sign flip: the whole model fails, not only Trouser. macro-F1 falls by 65.6 points with "most" and 10.6 with "none"
  (difference +55.0 [42.9, 67.1]). In the other seven cases high minus none has no clear difference in macro-F1.
- Attackers without the class are not harmless: they still cost macro-F1, up to 10.6 points on average on Fashion-MNIST (sign flip).
- "3 beat 9" is not a general rule (3 of 8), and it is not supported for targeted flips (0 of 3).
- After the attack (rounds 161-192, exploratory): Trouser in seed 307 still loses 75.6 points after the sign flip, the other seeds 2.6 to 19.3.
- "Most" also removes honest rows of the class. The two causes cannot be separated.
- One condition: non-IID, all clients Medium, FedAvg. It says nothing about mixed sizes by itself.
- The six runs of one block came from different PCs. The 10 repeated clean runs give the same scores as before in every round.

## Full output

```
1. 60 of 60 image placement runs are in OneDrive
2. 10 of 10 clean runs give the same scores as before in every round
3. attackers as planned
4. the old runs give the known results

Points, mean [95 % interval] | seeds 42 211 307 509 701

=== Harm to the class in the attack rounds (65-96) ===
cifar10, label_random, class airplane
   3 with most rows  +30.6 [ +22.7,  +38.5] |  +29.3  +41.3  +25.2  +30.6  +26.6
   3 with no row      -2.9 [  -8.4,   +2.7] |   -5.1   +1.1   -6.3   -6.9   +2.8
   9 random          +14.6 [  +0.4,  +28.8] |   -2.3  +13.1  +13.4  +19.8  +29.0
   3 random           +7.2 [  -1.2,  +15.5] |   -0.3  +14.5  +12.8   +0.8   +8.1
cifar10, sign_flip, class airplane
   3 with most rows  +49.6 [ +36.3,  +62.8] |  +52.7  +61.7  +33.2  +54.2  +46.1
   3 with no row      -8.2 [ -13.3,   -3.1] |   -9.4   -7.4  -10.7  -11.9   -1.5
   9 random          +36.8 [ +11.0,  +62.6] |  +53.6  +17.1  +21.6  +27.6  +64.1
   3 random           +5.1 [  +1.2,   +8.9] |   +0.9   +4.5   +9.7   +4.9   +5.4
cifar10, label_targeted, class automobile
   3 with most rows  +33.2 [ +26.9,  +39.6] |  +31.1  +41.3  +28.2  +30.5  +35.0
   9 random          +23.0 [  +8.4,  +37.5] |  +14.3  +18.9  +40.6  +28.7  +12.3
fashion-mnist, label_random, class Trouser
   3 with most rows   +4.3 [  +0.0,   +8.5] |   +3.0   +2.0   +3.4   +2.6  +10.3
   3 with no row      -0.4 [  -0.9,   +0.1] |   -0.5   -0.2   -1.0   -0.4   -0.0
   9 random           +4.1 [  -3.5,  +11.7] |   -0.8   +3.1  +14.4   -0.1   +4.0
   3 random           +4.8 [  -7.4,  +17.0] |   +1.4   +0.1  +22.3   +0.1   +0.0
fashion-mnist, sign_flip, class Trouser
   3 with most rows  +89.1 [ +71.5, +106.7] |  +96.4  +64.6  +97.1  +89.1  +98.3
   3 with no row      +1.8 [  -4.3,   +7.9] |   -0.9   +0.5   -1.3   +0.2  +10.5
   9 random          +50.1 [ +27.0,  +73.3] |  +67.7  +50.6  +49.3  +20.0  +63.1
   3 random          +19.7 [ -31.0,  +70.3] |   +0.1   +0.8  +92.6   -0.0   +4.9
fashion-mnist, label_targeted, class Pullover
   3 with most rows  +21.5 [  +9.0,  +34.0] |   +5.9  +27.2  +25.6  +31.2  +17.6
   9 random          +26.9 [  +1.2,  +52.6] |  +14.5  +27.9  +35.8  +55.2   +0.9

=== P1: 3 with most rows do more harm than 3 with no row ===
cifar10        label_random     +33.5 [ +25.7,  +41.3] |  +34.4  +40.2  +31.5  +37.5  +23.8 | CONFIRMED
cifar10        sign_flip        +57.7 [ +43.7,  +71.7] |  +62.0  +69.1  +44.0  +66.1  +47.6 | CONFIRMED
fashion-mnist  label_random      +4.7 [  +0.7,   +8.7] |   +3.6   +2.2   +4.4   +2.9  +10.3 | CONFIRMED
fashion-mnist  sign_flip        +87.3 [ +70.2, +104.4] |  +97.2  +64.2  +98.4  +88.9  +87.8 | CONFIRMED

=== P2: 3 with most rows do more harm than 9 random ===
cifar10        label_random     +16.0 [  -1.3,  +33.3] |  +31.6  +28.2  +11.8  +10.8   -2.4 | SAME DIRECTION
cifar10        sign_flip        +12.8 [ -17.3,  +42.8] |   -0.9  +44.5  +11.6  +26.6  -18.1 | SAME DIRECTION
fashion-mnist  label_random      +0.1 [  -8.3,   +8.6] |   +3.8   -1.1  -11.0   +2.7   +6.3 | SAME DIRECTION
fashion-mnist  sign_flip        +39.0 [ +13.2,  +64.8] |  +28.6  +14.1  +47.8  +69.1  +35.2 | CONFIRMED

=== P3: targeted flip, 3 with most rows do more than 9 random ===
cifar10        label_targeted   +10.3 [  -8.7,  +29.2] |  +16.8  +22.4  -12.4   +1.7  +22.8 | SAME DIRECTION
fashion-mnist  label_targeted    -5.4 [ -23.9,  +13.1] |   -8.6   -0.7  -10.2  -24.0  +16.7 | NOT CONFIRMED

=== Exploratory, no prediction: against 3 random, same number of attackers ===
cifar10        label_random     +23.4 [ +13.9,  +32.9] |  +29.6  +26.8  +12.5  +29.8  +18.5 | clear
cifar10        sign_flip        +44.5 [ +28.2,  +60.8] |  +51.7  +57.2  +23.5  +49.2  +40.7 | clear
fashion-mnist  label_random      -0.5 [ -14.0,  +13.0] |   +1.6   +1.9  -18.9   +2.4  +10.3
fashion-mnist  sign_flip        +69.4 [ +21.7, +117.2] |  +96.2  +63.8   +4.6  +89.1  +93.4 | clear

=== Exploratory: macro-F1 lost in the attack rounds ===
cifar10        label_random-10-high        +8.2 [  +5.9,  +10.5] |  +11.2   +7.9   +8.3   +6.3   +7.2
cifar10        label_random-10-none        +7.3 [  +3.3,  +11.2] |   +8.6   +4.4  +12.2   +6.0   +5.0
cifar10        sign_flip-10-high          +14.2 [  +0.2,  +28.1] |  +13.3  +33.2   +4.0   +8.9  +11.5
cifar10        sign_flip-10-none           +6.7 [  -0.1,  +13.5] |   +8.5   -1.2  +13.1   +9.1   +3.8
cifar10        label_targeted-10-high      +4.4 [  +3.4,   +5.5] |   +5.1   +3.8   +3.5   +5.6   +4.3
fashion-mnist  label_random-10-high        +0.8 [  -1.9,   +3.4] |   +1.6   +3.9   +0.7   -1.4   -1.0
fashion-mnist  label_random-10-none        +4.0 [  +0.0,   +8.0] |   +5.0   +3.1   +4.6   +8.1   -0.7
fashion-mnist  sign_flip-10-high          +65.6 [ +60.0,  +71.2] |  +65.9  +66.1  +72.7  +60.8  +62.5
fashion-mnist  sign_flip-10-none          +10.6 [  +3.3,  +17.9] |   +4.1   +9.5   +6.2  +16.1  +17.3
fashion-mnist  label_targeted-10-high      +1.7 [  -0.1,   +3.4] |   +2.1   +2.9   +2.6   +1.5   -0.6

=== Exploratory: harm left in rounds 161-192 ===
cifar10        label_random-10-high        +0.1 [  -5.4,   +5.6] |   -0.1   +5.0   -7.1   +1.6   +1.1
cifar10        label_random-10-none        +2.3 [  +0.6,   +4.1] |   +2.7   +1.2   +1.1   +4.5   +2.2
cifar10        sign_flip-10-high           +4.2 [ -10.9,  +19.3] |   +3.4  +24.0   -9.4   +0.5   +2.5
cifar10        sign_flip-10-none           +5.2 [  -2.3,  +12.7] |   -1.2  +14.9   +4.3   +6.2   +1.8
cifar10        label_targeted-10-high      +5.4 [  -0.7,  +11.5] |   +2.1   +2.7  +12.4   +1.0   +8.6
fashion-mnist  label_random-10-high        -0.1 [  -0.8,   +0.6] |   -0.6   -0.1   -0.1   -0.4   +0.9
fashion-mnist  label_random-10-none        +0.0 [  -0.9,   +0.9] |   -0.8   +0.2   +1.0   +0.3   -0.6
fashion-mnist  sign_flip-10-high          +22.5 [ -15.4,  +60.4] |   +2.6  +12.2  +75.6   +2.9  +19.3
fashion-mnist  sign_flip-10-none           -1.0 [  -1.9,   -0.0] |   -1.7   -0.2   -0.9   -0.3   -1.8
fashion-mnist  label_targeted-10-high      -1.9 [  -4.8,   +1.0] |   -1.0   +0.4   -5.8   -2.3   -1.1
```
