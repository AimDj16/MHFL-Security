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
