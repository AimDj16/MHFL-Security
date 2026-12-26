# IDS part: frozen on 25 December 2026

The owner froze the IDS part so that the work can move to the images.

## Frozen

- **Runs.** Main grid 1,920 (1,908 finished, 12 collapsed). Boosted flip 160 (all finished). DC-FL without validation 80 (79 finished, 1 collapsed). No IDS run is added, repeated or dropped.
- **Numbers.** Every IDS number in `FINDINGS.md`, `REGISTERED_H1_H2.md`, `F4_CLASSES.md`, `CANDIDATE_CLAIMS.md` and `IDS_SUMMARY.md`.
- **Labels.** Registered or exploratory, strong, moderate or weak, and the list of what we must not claim.
- **Questions.** No new IDS analysis. The limits chosen after seeing the data (20, 50 and 10 points) stay as they are.

## May still change

1. **An error.** It is corrected, and the change is written in the list below with its reason.
2. **The five main messages.** Their IDS numbers are fixed. Their wording and order wait for the images, because the paper covers both.
3. **One open item.** The registered low values of the seven collapsed HeteroFL and FedRolex runs need a lab PC. They fill registered secondary cells on ToN-IoT, sign flip 20 and 30 %, HSM. No main message uses them. If they are not computed, the paper says so.
4. **Extra runs.** Decided only after the image results are read (`SUPPLEMENTARY_RUNS.md`). They would be labelled supplementary and would not replace any frozen number.
5. **The reserved test set.** Closed. To be discussed with the supervisor.

## For the images

The same measures, windows, limits and rules are used as for IDS, so that nothing is chosen to fit the image results. Differences that were registered before (for example 192 rounds, or the source-to-target rate for the targeted flip) stay.

## Changes after the freeze

| Date | What | Why |
|---|---|---|
| 26 December | 5G-NIDD: UDPFlood and Benign are equal except for `Offset` in 98 % of the UDPFlood development rows. No number changed. The limit, a second macro-F1 without the two classes and the weaker wording for the size gap at 30 % were added (`5G_PAIR_CHECK.md`, FINDINGS 3d) | Found in WEAD-FL on 25 December, counted on our files on 26 December. Results had been read before |
| 26 December | Limit added, no number changes: all datasets, methods and attacks use the same five random draws for client sizes, attackers and splits. In every seed each client has the same model size and attacker level on 5G-NIDD, ToN-IoT and both image datasets. Who holds which class, by class position, correlates by 0.50 to 0.68 between 5G-NIDD and the others and by 0.90 to 0.92 between ToN-IoT and the images (0 between different seeds). Comparisons inside a seed are paired. Agreement across datasets is not independent confirmation of anything that depends on the split | Found in image Block 10 while asking which seeds were a real test (`tools/ids/image_breaks.py`, `IMAGES.md`). Results had been read before. Wording for the main text decided by the owner |
