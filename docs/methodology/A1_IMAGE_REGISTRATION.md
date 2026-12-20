# IMG-A1-100-v1 · user-directed A1 setting

The A1 random label flip fraction is fixed at **100% of the training rows owned
by each compromised client** for both CIFAR-10 and Fashion-MNIST. This is a
user-directed intervention setting. No fraction efficacy result exists, and
this decision does not imply that 100% is empirically optimal. The earlier
[fraction qualification proposal](../../experiments/benign/A1_QUALIFICATION.md)
is superseded for the primary A1 study. Keep its code and tests as a historical
proposal; do not run it to change this setting after observing A1 outcomes.

The 10%, 20% and 30% **client** levels remain separate: 3, 6 and 9 nested
clients, selected in equal numbers from the three matching strata. Every one
of the 30 clients participates in every round. Affected clients train on fixed
incorrect labels in rounds 1–96, then all clients resume original labels in
rounds 97–192. Preserve the 192-round schedule, the qualified 90/5/5 split,
the archived client assignments, and the reserved test boundary.

## First six-computer wave: HOMO FedAvg

| Computer | Dataset | ResNet-20 base width | Seeds | A1 trajectories | Clean trajectories |
|---|---|---:|---|---:|---:|
| PC01 | CIFAR-10 | 4 Small | 42, 211 | 6 | 2 |
| PC02 | CIFAR-10 | 8 Medium | 42, 211 | 6 | 2 |
| PC05 | CIFAR-10 | 16 Large | 42, 211 | 6 | 2 |
| PC06 | Fashion-MNIST | 4 Small | 42, 211 | 6 | 2 |
| PC07 | Fashion-MNIST | 8 Medium | 42, 211 | 6 | 2 |
| PC08 | Fashion-MNIST | 16 Large | 42, 211 | 6 | 2 |

The [machine-readable registration](A1_IMAGE_REGISTRATION.json) binds each
hostname to one cell. Each machine produces six A1 trajectories (three client
levels × two seeds) and two paired clean trajectories, all 192 rounds. Thus
the first wave is 36 A1 and 12 clean trajectories, 48 total. Separate clean
runs avoid treating an unverified historical archive as an exact pair. The
results remain on their assigned computers until their archives are verified
and collected. Other conditions and mechanisms require their own job plan;
this six-computer wave does not complete the full A1 matrix.

Launch from a pinned checkout with
[`run_a1_homo192.ps1`](../../experiments/benign/run_a1_homo192.ps1).
On each assigned PC, after finishing any existing image worker, use a fresh
checkout at the same commit and run from its repository root:

```powershell
$revision = (git rev-parse HEAD).Trim()
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./experiments/benign/run_a1_homo192.ps1 -Revision $revision
```

The launcher defaults to the qualified paths used by the earlier image work:
`D:/ResearchData/DataHub` and `D:/Research/DataHub/.venv/Scripts/python.exe`
on PC01, PC05–PC08; the dedicated `MHFL-Images192-Data` and
`MHFL-Images192-venv` directories on PC02. It uses the pinned DataHub checkout
under the user's home directory. Pass `-Python`, `-HubRoot`, and `-DataRoot`
only where the verified local paths differ. Repeat the identical command to
resume. No two hosts should be assigned the same slot.

The runner validates hostname, DataHub revision, CUDA, assignment and resume
context; writes 193 checkpoints per trajectory; reconstructs development
metrics and class results; and creates a checked ZIP with a SHA-256 sidecar.
Use a separate output directory from every clean or earlier study. The
qualified image data stay outside Git. Following the existing collection
pattern, the PowerShell launcher retains the original ZIP in `MHFL-results`,
verifies a local backup under `D:/ResearchData/MHFL-Image-Backups`, and copies
the checked archive to `OneDrive - UWE Bristol/PhD/MHFL-Security/E6-Images/
A1-100-HOMO-v1/PCxx`. An existing identical copy is reused; a conflict stops
the launcher. Wait for OneDrive synchronisation after the local read-back.
