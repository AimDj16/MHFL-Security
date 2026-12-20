# RC-03B.1 | Clean image KD reconciliation

The RC-02 parent retains the modular night192.py. Both workers diverged from 24d7a4d660ab3a3af5194ae3fbf4c49938f637ca. The clean worker from 0e8580fb362aea7f09158fa57f2c53adf65f90f6 is preserved byte for byte as night192_kd.py. The KD driver and synthetic replay import it explicitly. This keeps the server binding, trace and replay checks together. The existing tier_server handles aggregation. Both production entry points are blocked in this candidate. The historical launch instructions apply only to the original revision.

Keep 192 image rounds and 256 IDS rounds. Preserve all live checkouts, assignments, evidence, backups and original resume revisions. Never resume an existing run from this candidate. No results are migrated. The adjacent FedRolex diagnostics remain separate from KD evaluation.

Run run_pc02.ps1 in a fresh PowerShell process from a pinned clone with core.autocrlf=false. It checks the parent diff, frozen records and original Git blobs, installs pinned dependencies in a unique temporary directory, then tests synthetic CPU servers, mapping and round-two resumed versus uninterrupted model states. The smoke test excludes record metadata. It does not verify GPU parity, historical archives, independent backups or release readiness. Retain the transcript. Keep migration on hold pending independent evidence checks.
