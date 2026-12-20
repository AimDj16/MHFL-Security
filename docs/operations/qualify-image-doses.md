# IMG-DOSE-QUAL-v1: exploratory image attack dose qualification

The machine-readable registration is [`configs/studies/images/IMG-DOSE-QUAL-v1.json`](../../configs/studies/images/IMG-DOSE-QUAL-v1.json). This pilot runs before, and is separate from, the 192-round confirmatory study. It does not change the frozen IMG-192 policy, previous A1 runs, clean archives, or the A2 event registration. The A2 event file freezes the class pair only; this registration authorizes the stated exploratory pilot fractions, not a primary A2 dose.

## Scientific design

| Component | Registered choice |
| --- | --- |
| Hosts | PC02: CIFAR-10; PC07: Fashion-MNIST |
| Model and allocation | Medium ResNet-20 width 8, HOMO, FedAvg, 30 of 30 clients participating |
| Pilot seeds | 17 and 29; confirmatory seeds 42 and 211 are excluded from dose selection |
| Attackers | 20% of clients, selected across the same three strata for every paired trajectory |
| A1 | Random incorrect labels on 25%, 50%, or 100% of rows belonging to compromised clients |
| A2 | Automobile→truck for CIFAR-10; Pullover→Coat for Fashion-MNIST. Flip 25%, 50%, or 100% of source-class rows belonging to compromised clients |
| A3 | Additive update noise with sigma 0.25, 0.5, or 1.0 times the dataset-specific median natural client update RMS |
| Training | Original batch 64, two local epochs and learning-rate schedule, through round 96 |
| Outcome | Mean paired effect over rounds 65–96, using primary development data only |

A1 and A3 effects are clean minus attacked macro-F1, in percentage points. A2 is attacked minus clean source→target prediction rate, also in percentage points. The pilot chooses the **smallest** dose with a positive effect in all four dataset × seed cells and a mean effect of at least five percentage points. Five points is a prespecified practical effect threshold, not an estimate derived from the pilot. If no dose qualifies for an attack, stop before its confirmatory runs, report every pilot effect, and amend the registration prospectively. The pilot does not support recovery claims because it ends at round 96.

A3 reference RMS comes from the verified clean audit `E60MNOP-20261220-150900-j3kkpg3t.zip`, SHA-256 `c1ce3654ca8a0d8cd309dbf832d3a0217dec219d195bd1a1ee519c0aaed6bb46`: 11,520 individual HOMO FedAvg client updates per dataset, from Small and Medium widths, seeds 42/211 and rounds 1–96. Large individual norms were unavailable in that audit. The resulting fixed sigmas are CIFAR-10: `0.00333283256148`, `0.00666566512296`, `0.0133313302459`; Fashion-MNIST: `0.00237605457468`, `0.00475210914936`, `0.00950421829871`. These remain fixed across mechanisms and widths when a later confirmatory protocol is registered.

Each PC produces 20 trajectories: two seeds × (one new matched clean reference + nine attack doses), each with rounds 0–96, for 1,940 checkpoints. Both PCs together produce 40 trajectories. The existing clean archives for 42/211 cannot substitute for pilot clean references for 17/29.

## Run on the assigned Windows PCs

After the qualification branch is published, clone or update a **separate** checkout of that branch. Record its full commit SHA, and run this command in PowerShell from that checkout on PC02 and PC07. The launcher checks its host, the code and DataHub revisions, one CUDA GPU, required data, worker tests and available OneDrive. The `-Python`, `-HubRoot` and `-DataRoot` options can override the existing PC-specific defaults.

```powershell
$revision = (git rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $revision -notmatch '^[a-f0-9]{40}$') { throw 'Pin a full commit SHA' }
& .\launchers\windows\run_image_dose_qualification.ps1 -Revision $revision
```

The command resumes from verified checkpoints if interrupted. A shared image-study queue lock and active-process check protect other experiments on the same PC. Keep the original output folder to resume; do not delete partial evidence. The archive is saved locally under `~/MHFL-results/IMG-DOSE-QUAL-v1-PCxx.zip`, copied to a second local drive when present, and copied to `OneDrive - UWE Bristol/PhD/MHFL-Security/E6-Images/IMG-DOSE-QUAL-v1/PCxx/` with SHA-256 sidecars. Check that OneDrive has finished syncing after the local checksum pass.

Once both ZIPs and sidecars are available together, run the read-only analysis from the qualification checkout with the same Python environment:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
& $Python .\launchers\python\run_image_dose_qualification.py --analyse 'path\to\PC02.zip' 'path\to\PC07.zip' > dose-decision.json
```

Set `$Python` to the existing qualified virtual environment's `python.exe`. The analyzer verifies both ZIP checksums and file inventories, requires all 40 trajectories and 3,880 checkpoints, then applies the registered rule. Preserve `dose-decision.json` with the two archives before registering any 192-round confirmatory attack dose. No qualification outcomes have been observed at registration time.
