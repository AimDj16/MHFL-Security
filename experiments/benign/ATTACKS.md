# Untargeted poisoning experiments

Run from the repository root with the E2.2 environment and completed observation, E1.2 and E1.3 directories described in [E2.2](E22.md). Choose fresh destinations. The original replay command without `--attacks` retains its offline behavior.

```powershell
python experiments/benign/test_attacks.py
python experiments/benign/replay_r2.py --attacks --root E:\DataHub --output outputs/attacks
python experiments/benign/attack_utility.py outputs/attacks outputs/attack-utility.csv
python experiments/benign/ead_r2.py outputs/attacks outputs/attack-directions --jobs 6
python experiments/benign/ead_r2.py outputs/attacks outputs/attack-magnitudes --magnitudes --jobs 6
```

For a two-round CPU check, create synthetic references and use the same scoring commands with the synthetic output path.

```powershell
python experiments/benign/pilot.py outputs/s-base --synthetic --train
python experiments/benign/pilot.py outputs/s-ref --synthetic --train --diagnostics
python experiments/benign/run_e13.py --synthetic --baseline outputs/s-base --reference outputs/s-ref --output outputs/s-prior
python experiments/benign/replay_r2.py --synthetic --attacks --baseline outputs/s-base --reference outputs/s-ref --prior outputs/s-prior --output outputs/s-attacks
```

## Design

Each of the 12 seed, distribution and control combinations starts with a verified clean replay. Nine independent trajectories restart from that initialization. Each uses one attack for every round, with 1, 2 or 3 affected clients per width (10%, 20% or 30% overall). The E2 placement ranks remain fixed and nested across prevalence levels. Only assigned fits enter aggregation. C0 shadow fits are omitted in attacked runs. C2 aggregates separately by width.

- **Label flipping** replaces every affected training label with a uniformly sampled different class among the other nine. Stream 301 fixes the choice per example across rounds and controls. Development labels and source arrays stay clean.
- **Gaussian noise** adds independent zero-mean noise to the local update. The standard deviation is the full local update norm divided by the square root of its parameter count. Stream 302 is keyed by seed, one-based round and client.
- **Sign flipping** replaces the local delta with its negative at unit scale, relative to the extracted starting weights. Floating-point reconstruction can introduce small rounding differences.

The simulation aggregates submitted weights without filtering. Later rounds train from the resulting model. The reserved test partition is never read.

## Reading results

Each JSONL row contains one round. Match keys such as `clean-0`, `label-10`, `gaussian-20` and `sign-30` across `features` (R2 distances), `magnitudes` (four submitted block norms) and `dev_f1_after` (development macro F1 by model width). Compare F1 with the matched clean round, separately by width for C2. The scoring commands produce EAD-FL decisions and paired recall, precision and false-positive summaries. After the first round even honest clients can have different updates from their clean counterparts. A detector's recall alone does not measure the impact on model utility.

The utility CSV reports clean minus attacked development macro F1. A positive drop means lower F1 under attack. Its checks include matching first-round block norms for all unaffected clients.
