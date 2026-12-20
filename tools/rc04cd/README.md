# RC-04C and RC-04D | PC02 clean qualification

Use a new checkout of this candidate with core.autocrlf=false. Run test_audit.py and audit.py using the PC02 interpreter with -I -B. Give audit.py a new directory under the user’s MHFL-audits folder. The PC02 working tree, result store and temporary outputs must be disjoint.

## RC-04C

Read the 31 RC-02 inventory entries under MHFL-results. Compare SHA256 for every available entry before and after qualification. A missing E60HI, E60K or Images192-v1-PC02 ZIP blocks local qualification. Other missing pins remain explicitly unverified. E60Q pins its checksum list only. This audit cannot certify a backup or an unexamined archive.

Use E6.0-Q to check all 64 IDS sequences, rounds 0 through 256, including the context, client count and architecture-specific parameter contract. Use the original image reader to check PC02's four HSM FedRolex histories, rounds 0 through 192, including the embedded checksums, context, prediction arrays and FP32 logit cadence. No historical checkpoint is resumed or written.

In disposable CPU fixtures only, compare resumed and uninterrupted round-two IDS FedRolex model and random state arrays and the summary score. Reuse the clean image KD smoke test for FedDF and DCFL-S4, including first-round replay and round-two array signatures. Timing and record metadata are outside the round-two array comparison. These probes do not establish GPU equivalence or replay of historical training.

## RC-04D

Validate 24 frozen decision digests and the distinct dataset, seed, population and budget contracts. Reject overlapping paths and cross-domain policy substitutions. Use separate child processes and temporary dependency directories for dev8 and dev9 with the RC-04A pins. These guards apply to this audit. Production launchers remain unchanged.

The report records local scope, inventory gaps and before/after digests. PASS_PC02 leaves release_authorised false. Keep the JSON, checksum and transcript. The runner does not launch a study, change assignments or access raw datasets. Archive hashing may generate substantial disk reads.
