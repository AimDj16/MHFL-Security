# Collapsed runs of the five new seeds (REPEAT-v1, IDS)

Written on 27 December 2026. State: no score of a new seed had been opened. Only the run status and the model weights were looked at.

**Five runs collapsed. All are ToN-IoT, ClusterFedAvg, sign flip 30 %.** Each stopped twice (rule of `IDS-COLLAPSE-v1`), and the server weights were growing without bound before the stop.

| Seed | Data | Last saved round | Size that ran away | Largest server weight in the last saved round, small / medium / large | Stop |
|---|---|---|---|---|---|
| 1009 | non-IID (HSM) | 58 | Medium, then Small | 1.7e10 / 1.2e11 / 2.2 | Nonfinite loss |
| 1013 | non-IID (HSM) | 45 | Large | 26 / 8.6 / 6.0e5 | Nonfinite loss |
| 1019 | **IID (HM)** | 79 | Large, Small also growing | 470 / 1.6 / 4.3e16 | Nonfinite local weights |
| 1021 | **IID (HM)** | 41 | Medium | 1.3 / 7.0e4 / 0.76 | Nonfinite local weights |
| 1031 | **IID (HM)** | 85 | Large | 1.9 / 1.6 / 4.6e3 | Nonfinite local weights |

In round 1 every weight was below 0.5. Tool: `tools/ids/collapse_collect.py --copies`. Copies with all checkpoints: OneDrive `E6-IDS/Collapsed-Repeat-v1`.

## What this changes

- **Prediction M2 is NOT CONFIRMED on ToN-IoT**, by the registered rule: a contrast with a collapsed run cannot be CONFIRMED, and M2 has no third verdict. The other three datasets are still open.
- **"Runs collapse only with non-IID data" is no longer true.** It held for the five original seeds.
- Original seed 211 with IID data failed in the same configuration without stopping: Small fell to 1.8 % macro-F1 around round 92 and ended at 3.5 %. With it, 4 of 10 seeds lost at least one of the three ClusterFedAvg models with IID data. This count mixes two kinds of failure and must say so.
- FedAvg of the same sizes: no run stopped, old or new (30 runs). Whether the new ones are healthy is not known until the results are opened.

## Limits

- No size is always the first: Small, Medium and Large each failed.
- In ClusterFedAvg each model averages 10 clients, in FedAvg 30. So the cause may be the number of clients per model and not the mix of sizes. These runs cannot separate the two.
- One dataset, one method, one attack, the highest attacker share.
