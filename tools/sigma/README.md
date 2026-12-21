# Sigma calibration launcher

Read-only. Computes candidate references and Gaussian sigma values from the clean
per-client update RMS of extracted image runs. It chooses no rule and no multiplier.
See [UNIFIED_ATTACKS.md](../../docs/methodology/UNIFIED_ATTACKS.md).

1. Verify the clean archives and extract each run to a folder containing
   `round-000.npz`, `round-001.npz`, and so on.
2. Copy `runs.example.csv` to `runs-cifar10.csv` (or `runs-fashion-mnist.csv`)
   outside the repository and replace each `<folder>`. The 12 runs are three
   capacities by HOMO and HS by seeds 42 and 211, FedAvg only.
3. Run from any folder:

```powershell
.\tools\sigma\run_sigma_calibration.ps1 -Dataset cifar10 -RunsCsv .\runs-cifar10.csv
```

`-ArchiveRoot <folder>` additionally checks each ZIP against its `.sha256` sidecar.
The launcher clones the pinned calibration commit into a fresh folder, runs the
synthetic tests, and writes the report and a transcript under `~\MHFL-audits`.
It uses `-E -s -B` rather than `-I` because the calibration script imports a
neighbouring module. Output directories are never reused.
