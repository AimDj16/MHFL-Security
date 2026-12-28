# Extra runs: the record

Updated 28 December 2026. Everything run on top of the main grids (IDS 1,920 runs, 1,908 finished, 12 collapsed;
images 1,440 runs, 15 of them collapsed and recorded). The proposal of 24 December follows below.

| Added | Extra runs | How many | State on 28 December | Rules written before the runs |
|---|---|---:|---|---|
| 23 Dec | Boosted targeted flip, IDS | 160 | all finished | `configs/studies/attacks/TARGETED-MODEL-POISONING-v1.json` |
| 23 Dec | Boosted targeted flip, images | 160 | finished (collapses recorded in the run folders) | the same file |
| 24 Dec | DC-FL without validation, IDS (DC-FL is our own method) | 80 | 79 finished, 1 collapsed | `configs/studies/ids/IDS-DCFL-V0-v1.json` |
| 26 Dec | HTTPFlood to Benign, plain and boosted, 5G-NIDD | 160 | run and read; confirm the finished count from the run folders | `configs/studies/ids/IDS-HTTPFLOOD-v1.json` |
| 27 Dec | Five new seeds for messages 1 to 5, four datasets | 580 | 575 finished, 5 collapsed (`REPEAT_COLLAPSES.md`) | `configs/studies/REPEAT-v1.json` |
| 28 Dec | Attackers placed by how much of a class they hold | 120 | 120 of 120 finished and read (`PLACE_RESULTS_IDS.md`, `PLACE_RESULTS_IMAGES.md`) | `configs/studies/PLACE-v1.json` |

Not in this table: the placement of attackers by model size (images, 120 runs). It was part of the image grid from
its first version on 22 December.

For the paper:
- Say which runs were added after results had been seen. All of the rows above were added during the study.
- The five main seeds and the extra runs are analysed separately.
- REPEAT was first opened at 514 of 580 runs. No run, rule or prediction changed after that.
- PLACE: from 28 December, 13:00, free PCs also take image runs of other PCs (commit 3faa046). Only who takes which run
  changed, before any PLACE result was opened. So the six runs of an image block can come from different PCs.
- PLACE was registered after the main and repeat results were known. Its predictions are new, its comparison runs are not.
- Report every extra run, also when it goes against a claim.

---

# Supplementary runs: proposal

Written 24 December 2026. **Row 5 was approved by the owner on 26 December and is registered in `configs/studies/ids/IDS-HTTPFLOOD-v1.json`, with its predictions, before the first run.** **On 27 December the owner approved a wider version of row 2:** five new seeds on all four datasets, 580 runs, for messages 1 to 5, registered in `configs/studies/REPEAT-v1.json` with predictions before the first run. Rows 1, 3 and 4 are not approved, and the list may change. New results are analysed separately from the five main seeds.

| Order | Runs | Claim it tests | Size |
|---|---|---|---:|
| 1 | **Move the attackers.** ToN-IoT, HSM, ClusterFedAvg and HeteroFL, sign flip 30 %. Same seeds, data and models; only the attackers change, once to own as much of one class as possible in a size group and once as little as possible | Class ownership inside a size group causes the collapse | 20 |
| 2 | **Five new seeds.** Both datasets, HS (FedAvg at three sizes) and HSM (ClusterFedAvg, HeteroFL): clean, sign flip 20 and 30 % | Mixed sizes make fewer attackers enough | 150 |
| 3 | **A third IDS dataset**, for example CICIoT2023. HOM and HS (three sizes each), HM and HSM (two methods each): clean, sign flip 20 and 30 %, random flip 30 %, five seeds | The main message is not limited to two datasets | 200 |
| 4 | **Milder non-IID data** (alpha 0.5). Both datasets, HS and HSM as in 2 | The effect grows with the level of non-IID data | 150 |
| 5 | **Targeted flip HTTPFlood to Benign.** 5G-NIDD, 30 % attackers, all 16 configurations, five seeds, plain and boosted. Clean runs exist | A targeted flip on 5G-NIDD that does not rest on the pair UDPFlood and Benign (`5G_PAIR_CHECK.md`). HTTPFlood shares 0.0 % of its rows with Benign | 160 |

## Rules
- Write the prediction, the measure and what would refute it before the first run.
- Report every supplementary run, also when it goes against the claim.
- Choose seeds before seeing anything about them, for example the next ones of a fixed list. Do not choose a seed, attack or dataset because it is expected to work.
- Run 1 sets the attackers on purpose. Say so: it tests a cause and does not estimate how often a collapse happens.
- A new dataset first needs its own clean qualification (features, learning rate, local epochs). Freeze it before any attack.
