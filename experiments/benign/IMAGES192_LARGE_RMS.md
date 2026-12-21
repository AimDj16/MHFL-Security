# Images192 Large reference with per-client update records

The frozen Large FedAvg references (E6.0-A on PC01 and E6.0-B on PC03) saved no per-client
update sizes, so the fixed Gaussian sigma cannot be calibrated against Large clients. This job
re-trains the Large FedAvg references with the unchanged night192.py worker, which records
update_l2 and rms for every client every round. It is a calibration source, not a replacement
for the frozen references.

| Host | Allocation | Mechanism | Width | Trajectories |
|---|---|---|---:|---:|
| PC05 | HOMO | FedAvg | 16 | 4 (CIFAR-10 and Fashion-MNIST, seeds 42 and 211) |
| PC06 | HS | FedAvg | 16 | 4 |

`night192_large.py` replaces only the worker's job, host and prior-archive tables in memory, then
runs `night192.main()`. Every worker check still applies. It refuses to run unless the host,
allocation and mechanism match the registered Small and Medium job.

Run from a fresh checkout, on PC05 and on PC06 (the allocation and mechanism are those of the
registered Small and Medium jobs on PC01 and PC03; only the workstations differ):

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\experiments\benign\run_night192_large.ps1 -Revision (git rev-parse HEAD)

Results go to `MHFL-results\Images192-LargeRMS-v1\Images192-v1-PCxx` (ZIP and sidecar), with a verified
backup on D: and a verified copy in OneDrive at
`PhD\MHFL-Security\E6-Images\Clean-Large-RMS-192\PCxx`. Nothing is overwritten. Repeat the identical
command to resume. Confirm the OneDrive sync tick separately.

Not verified: the worker could not be run where this was written (no GPU, no data). The job table
swap is unit-tested with mocks only. Watch the first rounds for `PASS exact round 1 replay`.
