# E6.0 clean image reference freeze

**Record:** IMG-192 clean reference v1.0  
**Freeze date:** 21 December 2026  
**Policy:** 192 communication rounds  
**Evidence status:** Complete with documented limitations

## Decision

The clean reference matrix for CIFAR-10 and Fashion-MNIST is frozen at 192 communication rounds. This is a common fixed experimental budget, not a claim that every delivered model has converged. The primary final window is rounds 161–192; the supplementary complete-rotation window is rounds 129–192. The corresponding intermediate windows are 65–96 and 33–96.

No clean training was repeated for this audit. Original source archives and historical experiment outputs remain unchanged.

## Verified matrix

| Item | Verified |
|---|---:|
| Full source archives | 12 / 12 |
| Clean trajectories | 64 / 64 |
| Delivered model histories | 144 |
| Capacity-matched allocation comparisons | 120 / 120 |
| Regression tests | 7 passed, 0 failed |
| Reserved test access | None |

The six mechanisms are FedAvg, HeteroFL, FedRolex, ClusterFedAvg, FedDF and DC-FL (S4). The matrix covers HOMO, HS, HM and HSM as applicable to the frozen design, both datasets, seeds 42 and 211, and Small, Medium and Large delivered capacities.

## Final audit artefact

- Archive: `E60MNOP-20261221-103659-evcelmy3.zip`
- SHA-256: `4BF3BD3EB49BE0EA35A9ED9F3B5537DE26A583F6BFF890AEAB3E3CC40F763300`
- Audit implementation base: `518d75a29c23b82b4bdc873736c8cbf8326b1281`
- Implementation SHA-256: `e80e5505730d6366ae3a5854cee19a38f561235a645b97588c0d27fedb4a57c1`
- Python: 3.14.6
- NumPy: 2.4.6
- Archive payload: 14 files, each verified against the embedded `SHA256.json`.

The final machine-readable evidence register is `IMAGE192_POLICY.json`.

## Evidence limitations

The audit status is `ALL_SOURCES_WITH_LIMITATIONS`, not an unrestricted independent reproduction claim.

1. Historical Large FedAvg E6.0-A and E6.0-B archives do not contain individual update norms. Their payload and participation evidence is retained; missing per-client norms are not imputed.
2. Stored diagnostics and traces establish consistency of the saved evidence. They do not independently reproduce local training, parameter aggregation or server-side distillation.
3. The 120 matched comparisons concern allocation/ownership matching as implemented by the audit. They should not be described as proof that every training operation was identical across mechanisms.

These limitations do not invalidate the completed inventory and consistency audit. They must accompany any reported results that rely on the affected evidence.

## Preservation and next stage

The final archive is to be preserved unchanged in UWE OneDrive under:

`PhD/MHFL-Security/E6-Images/Clean-Frozen-192/`

Keep the original per-workstation archives, checksum sidecars, and final MNOP audit archive. Do not replace them with derived reports.

The clean image reference is now frozen. The attack-side work remains separately gated by image-specific A2 source-to-target registration, numerical intervention settings, implementation acceptance, runtime qualification and clean-reference pairing. This freeze does not itself authorise or start attack execution.
