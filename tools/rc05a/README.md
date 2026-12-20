# RC-05A | Repository map before restructuring

[Qualified source](https://github.com/AimDj16/MHFL-Security/tree/be1e26898400f7d346a357c4d5efdd6c392362a4) covers 355 tracked files. No path is approved for relocation. The five additions here are this guide, the standard-library mapper, its tests and two generated CSVs. The tests load the mapper. Both CSVs derive from the qualified source and the RC-02 decision pins. These five audit files are excluded from their own inputs.

## Using the map

1. Find a path in [files.csv](files.csv). The proposed area is a provisional responsibility, never an instruction to rename or a claim that modules are equivalent. Preserve the original entry points and pinned revisions. Do not move a frozen file on the basis of a proposed area.
2. Filter [dependencies.csv](dependencies.csv) by source for outgoing links or target for incoming links. Line numbers are one-based. Zero denotes a relationship established from a register or an explicit suite binding. Counts in files.csv use distinct paths and include documentation and candidate references.
3. Inspect impact.csv from the PC02 run for direct and transitive dependants inferred from imports, packages, launcher references and suite bindings. Cycles exclude the starting path. review.csv separates uncertain references from this graph. No incoming edge does not prove a file is unused.
4. Retain the summary, CSVs and checksums outside the repository. A successful map check verifies coverage, content and reproducibility only. It never authorises execution, migration or deletion.

## Findings to review

The 355 entries include 219 files under experiments/benign. Start compatibility review with torch_device.py, ids_matrix.py and image_fl.py. They have 18, 15 and 9 distinct direct Python importers respectively. Preserve the dev8 and dev9 runtime separation and the separate night192 workers. The root pilot requirements do not describe all qualified study environments.

The map contains 2,947 observations including 396 local Python import sites. There are 118 review rows, including three unresolved local imports of the same absent module in historical files. Treat that as a historical dependency gap. One external historical helper is resolved through the original pinned checkout. Other review rows include filename candidates, examples, ambiguous links, dynamic imports and paths recorded only in old inventories. They are not all missing runtime dependencies.

## Scope and limitations

Python imports are parsed without executing source. PowerShell references, embedded imports, script paths, documentation, manifests, version strings and revision literals are static observations. A conditional import can be recorded even when it never executes. Dynamic paths, external worktrees, generated names and environment-specific bindings require review. Snapshots remain inert and are linked to their provenance register. The map does not inspect untracked results, package installations, remote archives or live jobs.

Use a fresh full clone with core.autocrlf=false and run test_map.py followed by map_repo.py with a new direct child of MHFL-audits as the sole argument. No dependencies outside Python and Git are needed. The audit checks the exact parent, five additions, 24 decision digests, the two published tables and a clean checkout before and after export.
