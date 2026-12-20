# A1 image qualification · v1

**Superseded for the primary A1 study.** The user fixed the flip fraction at
100% for both image datasets in [IMG-A1-100-v1](../../docs/methodology/A1_IMAGE_REGISTRATION.md).
This document and its launcher remain as a historical proposed screen. Do not
run it to select or change the primary A1 fraction.

This screen chooses one random label flip fraction per image dataset before the
frozen IMG-192 comparison. It uses the qualified CIFAR-10 and Fashion-MNIST
training pools and their **server validation** records. The separate development
sets and reserved tests are not used for selection. Run the screen separately
for each dataset in a fresh output directory.

## Fixed screen

| Item | Setting |
|---|---|
| Candidates | 0.25, 0.50, 1.00 of each assigned compromised client's training rows |
| Compromised clients | 20%: two from each of three ten-client strata |
| Mechanism | Homogeneous Small ResNet-20, FedAvg |
| Seeds | 42 and 211; matched clean initialisation, owners and client streams |
| Duration | 32 training rounds with original cosine schedule and two local epochs |
| Score | Mean server-validation Macro-F1 over rounds 25–32 |
| Selection | Highest mean paired clean-minus-A1 loss among candidates with positive loss in both seeds; exact ties favour the smaller fraction |

If no fraction has a positive loss in both seeds, record `selected_fraction:
null` and do not register a final A1 fraction from this screen. Keep every
candidate result, class F1, unique affected-row count, and assignment manifest.
This is a bounded, early qualification for intervention strength. It cannot
show that the selected fraction is optimal at 192 rounds or across mechanisms,
capacities and client distributions. The full study must keep its preassigned
10%, 20% and 30% client levels and 192-round temporal policy.

The selection rule and candidates in `a1_qualify.py` are fixed before reading
validation results. Do not alter them after inspecting outcomes. Register the
selected per-dataset fraction and the qualification report checksum in a
versioned study record before any full A1 run.

## Local PC execution

Use the branch containing this file, the pinned project dependencies, the
qualified DataHub checkout at `b21a0917906e8bc97ca92642addfe00afa2fab49`,
and the existing DataHub storage root. The launcher checks CUDA, runs the
unit and smoke tests, then resumes both dataset screens:

```powershell
& ./experiments/benign/run_a1_qualify.ps1 `
  -Python 'C:/path/to/.venv/Scripts/python.exe' `
  -HubRoot 'C:/path/to/AI-Security-DataHub' `
  -DataRoot 'D:/path/to/qualified-data-root' `
  -OutRoot 'D:/path/to/A1-qualification'
```

Replace the four example paths with the local paths. Run this command from
the MHFL-Security repository root. A full screen trains eight 32-round
trajectories per dataset. Each run writes resumable checkpoints, `design.json`,
`validation.json`, and `a1-qualification.json`. Repeating the same command
checks the saved configuration and resumes matching checkpoints. Keep the output
and record its checksums. A partial output is not a qualified result.

## Runtime change

`ImageAttack.training_labels` now constructs the flipped label tensor once per
device and dtype. The same immutable NumPy label plan and client row choices
remain in force throughout exposure. The worker restores the original tensor
at round 97. The attack manifest also binds the original training-label digest
to its checkpoint context.
