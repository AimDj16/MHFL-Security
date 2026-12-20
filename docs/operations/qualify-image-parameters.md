# Image A1/A2/A3 parameter qualification

The read-only plan is `configs/studies/images/IMG-PARAM-QUAL-v1.json`. Inspect
and verify its frozen references from the repository root with:

```bash
PYTHONPATH=src python -m mhfl_security.studies.images.qualification
python launchers/python/inspect_image_qualification.py
```

On Windows, `launchers/windows/inspect_image_qualification.ps1` does the same.
These commands do not read image pixels, launch training or alter old outputs.

The candidate grid is 25%, 50%, and 100% for A1 training rows on compromised
clients; 25%, 50%, and 100% of source-class rows for A2; and 0.25, 0.5, and 1
times the clean per-coordinate client-update RMS for A3. Qualification seeds
17 and 29 are separate from confirmatory seeds 42 and 211. This is a proposed
grid, not a scientific claim that its highest dose is best.

Before a qualification job, record the data and dependency hashes, the exact
qualified split, host, client IDs, and a new output root. Existing stopped A1
directories and `IMG-A1-100-v1` are historical evidence. Do not resume them
as if they belonged to a new registration.

For A2, nominate one ordered source-to-target event per dataset from class
meaning and clean development support. Freeze the class IDs, vocabulary hash,
support, rationale and clean confusion before viewing attacked outcomes.
Assigned clients with zero source support remain in the plan, with zero
affected rows and an explicit denominator. No IDS class direction transfers.

For A3, calculate `median(l2 / sqrt(trainable_dimensions))` from *individual*
clean client updates for a prespecified dataset sampling frame. Record which
capacities and rounds were available, missing cells, and the resulting single
absolute sigma for each dataset and multiplier. A server aggregate cannot
recover missing individual norms. Do not retune sigma by model capacity or
aggregation mechanism. Record the realised sigma-to-update ratio by cell.

Choose between two defensible analyses **before** inspecting confirmatory
attack results: report the entire dose-response grid, or nominate a single
primary dose using an independently registered qualification rule and retain
the other doses as sensitivity analyses. Do not pick the dose that harms seeds
42/211 most and report that same pair as independent confirmation. Preserve
10/20/30% nested compromised-client levels, 30/30 participation, the 192-round
schedule, matched clean references, and closed reserved test data.

This inspector remains read-only. The subsequent, separately registered
exploratory pilot is described in [IMG-DOSE-QUAL-v1](qualify-image-doses.md).
Its fractions and sigmas are pilot candidates; no primary dose is selected
until both PC02 and PC07 pilot archives pass verification.

## A2 class events and clean-evidence gate

The historical candidate file records **cat → dog** (3 → 5) for CIFAR-10 and
**Pullover → Coat** (2 → 4) for Fashion-MNIST. These were semantic hypotheses,
not literature-proven highest-success pairs. It remains unchanged to preserve
the selection history. The Fashion candidate avoids class 0, which the clean
IMG-192 policy reports as a floor case in one HSM Small cell.

On a PC with the verified clean archives, run the existing read-only
`experiments/benign/image_mnop/audit.py` as described in its README. Then check
its ZIP and sidecar without opening raw pixels or test labels:

```bash
PYTHONPATH=src python -m mhfl_security.studies.images.a2_event_audit PATH_TO_E60MNOP_AUDIT.zip
```

The checker requires clean HOMO FedAvg evidence for both seeds, three widths,
and both primary windows for each event. It prints development support, clean
source recall, clean source→target rate and audit ZIP digest. Missing evidence
or a checksum mismatch blocks verification.

The independently verified clean audit ZIP has SHA-256
`c1ce3654ca8a0d8cd309dbf832d3a0217dec219d195bd1a1ee519c0aaed6bb46`.
It contains 10 full source archives and 48 clean trajectories; the FedDF and
DC-FL KD archives are missing, so the wider matrix remains partial. All 24
required HOMO event rows are present. CIFAR cat→dog showed 38.9% clean cat
recall and 23.2% cat→dog error in the Small, seed-211 exposure window. Before
any A2 outcome was examined, the CIFAR event was changed to the semantically
related **automobile → truck** (1 → 9), with at least 87.9% clean source
recall and at most 6.1% clean target error across HOMO exposure cells.
Fashion **Pullover → Coat** (2 → 4) was retained; its source recall is at
least 86.1%, with at most 7.4% clean target error. Each source has 500/600
primary development records respectively. The complete 24-row clean reference,
source-client coverage, class-name digest and audit provenance are recorded in
[`IMG-A2-EVENT-v1.json`](../../configs/studies/images/IMG-A2-EVENT-v1.json).
This is an **event-only** registration: the A2 row fraction remains unregistered,
and no A2 run is authorized by it. These pairs are not claimed to maximize
attack success.

For PowerShell on a PC with the current checkout, run the audit from its own
directory, then pass the printed ZIP path to the checker from the repository
root. Use the qualified Python environment already configured on that PC:

```powershell
$repo = (Resolve-Path .).Path
$python = 'python' # replace with the qualified environment's python.exe
Set-Location (Join-Path $repo 'experiments/benign/image_mnop')
& $python -B -m unittest -v test_audit
& $python -B -u audit.py
Set-Location $repo
$env:PYTHONPATH = Join-Path $repo 'src'
& $python -B -m mhfl_security.studies.images.a2_event_audit 'PASTE_VERIFIED_E60MNOP_ZIP_PATH_HERE'
```

The audit may create a new report ZIP under `~/MHFL-results` and read existing
OneDrive archives, but it never launches training or modifies source archives.
Keep its ZIP and `.sha256` sidecar together. The checker prints its evidence
to the console only; it does not write a registration. It now defaults to the
event-only registration and its pinned audit digest. The older candidate file
is retained for historical comparison.
