# Undefended global model evaluation

Python 3.11 or later, standard library only. Run from the repository root.
Inputs are read only. Use a new output filename for each analysis.

    python scripts/test_undefended.py
    python scripts/evaluate_undefended.py attack-magnitudes.zip --baseline benign-e13.zip --dataset ton-iot --output ton-report.zip
    python scripts/evaluate_undefended.py fashion-p1.zip --dataset fashion-mnist --output fashion-report.zip
    python scripts/evaluate_undefended.py attack-utility.csv fedavg.csv --dataset ton-iot --output combined.zip

The third command reads the original Fashion P1 archive with its manifest.
The fourth illustrates combining different conditions. Never supply two
exports of the same run. ToN-IoT accepts the original feature ZIP with
matching E1.3 SHA-256 fingerprints, or the historical attack-utility.csv
or P1-impact curves.csv without independent hash verification. Only C0
width 32 describes the FedRolex global model. C1 and C2 are excluded.
Legacy exports assume the original undefended development protocol.

## Common paired CSV

Use this header for new observations. One input group represents one
dataset, study protocol, class pair and evaluation population.

    dataset,defence,split,aggregation,condition,seed,scenario,percent,round,metric,clean,observed

- Dataset keys are ton-iot, fashion-mnist and cifar10. Use none for defence
  and development for split. Use FedAvg for HOMO (IID) and HS (skew),
  FedRolex for HM (IID) and HSM (skew).
- Supply rounds 1 to 32 separately for seeds 42 and 211. For each metric
  and condition include a clean scenario at 0 with identical clean and
  observed rates. Use label, gaussian, sign or another identifier for
  independent observations at 10, 20 or 30 percent. Retain the original
  training design, including 30 clients, full participation, one local
  epoch, batch size 128 and widths 8/16/32 for FedRolex. Aggregate CSV
  values cannot establish client identity, participation, training settings
  or split membership. Verify those in the producer's run records.
- Use proportions in [0,1]. Supply macro_f1, accuracy, source_recall, tmr
  or asr only when measured. For tmr and asr use the identical eligible
  population and evaluation inputs for both models. Document the denominator
  and exclusion rules separately. Do not encode an undefined rate as zero.
- Paired clean values must exactly match the corresponding clean series.
  Duplicate rows, incomplete trajectories and inconsistent baselines fail.
  Missing entire runs remain missing. Coverage expects the original nine
  macro-F1 cases plus any additional metric/scenario/percent tuples supplied.

## Interpretation

Positive effects mean degradation. Use clean minus observed for utility
and observed minus clean for tmr and asr, multiplied by 100. Negative
effects are retained. Clean and observed means remain proportions.
The primary endpoint is the mean paired effect over rounds 29 to 32.
Round 32 and the arithmetic mean over rounds 1 to 32 are secondary.
The latter is not the trapezoidal area in the earlier Fashion report.

The ZIP contains curves.csv, paired.csv, summary.csv, coverage.csv,
contrasts.csv and manifest.json. Summary means require both seeds.
Contrasts are within seed on the primary endpoint. The interaction is
(HSM minus HS) minus (HM minus HOMO). Missing operands leave blank cells.
The model comparison changes aggregation as well as architecture.
Two seeds support descriptive comparisons only. No test set is accessed.
