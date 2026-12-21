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

## Many machines: extract on each, combine once

The clean runs live on different PCs and the ZIPs are large, so nothing is copied
around. Each machine reads its own archives in place (no unzipping) and produces a
small bundle; one machine then merges the bundles.

On every machine that holds clean runs (replace the path with the folder that holds
the ZIPs or run folders; it is searched recursively and only read):

```powershell
.\tools\sigma\extract_local.ps1 -Source "C:\path\to\clean\runs"
```

It prints the histories it found and any it skipped with the reason, then leaves
`~\MHFL-audits\SIGMA-EXTRACT-<computer>-<stamp>.zip` and a `.sha256` file. Copy both
to the combining machine.

On the combining machine, put all the bundle ZIPs (with their `.sha256` files) in one
folder, then list what is available:

```powershell
.\tools\sigma\combine_extracts.ps1 -Dataset cifar10 -Extracts (Get-ChildItem .\bundles\*.zip) -List
```

and choose the 12 runs with a pattern, which has no default:

```powershell
.\tools\sigma\combine_extracts.ps1 -Dataset cifar10 -Extracts (Get-ChildItem .\bundles\*.zip) -Include "cifar10"
```

It refuses bundles whose checksum, code revision or window differ, two copies of the
same run, and any selection that is not exactly 12 histories. Run it once per dataset.
