# Cross-workstation frozen FedRolex audit

Use run_rolex_transfer.ps1 with the pinned revision in a separate PowerShell window on each workstation. Keep the original training windows open. This is an alternative to the original same-host audit. Do not queue both versions for the same parent.

| Source | Condition | Evaluation host |
|---|---|---|
| PC04 | HM | PC05 |
| PC02 | HSM | PC07 |

PC04 and PC02 perform a read-only export of their completed Images192-v1 archives and checksum sidecars to the user's UWE OneDrive MHFL-Transfer/FedRolex-192-v1/parents directory. They do not use CUDA or acquire the training lock. The destination waits up to 30 minutes for sync, then copies to MHFL-results/FedRolex-imports-v1. Rerun the same command after a sync timeout. Conflicting files cause an error. Identical ones are reused.

The original frozen-parent protocol in FROZEN_ROLEX.md applies. Verify the source workstation, pinned SHA-256, archive manifest, matching driver and numerical runtime. Record the execution host separately. Verify exact phase-zero predictions, logits and batch normalisation buffers before continuing with each parent. Keep each local archive and checksum. The audit launcher copies both to MHFL-Transfer/FedRolex-192-v1/audits for analysis on PC02. A local verification message does not confirm cloud synchronisation. Check the files on the receiving machine.
