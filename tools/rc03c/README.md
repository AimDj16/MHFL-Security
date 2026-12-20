# RC-03C | Decisions on existing paths

The [register](register.json) records the common ancestor, the other branch tip and the qualified RC-03B.2 version for each path. Review the original [CUDA evidence revision](https://github.com/AimDj16/MHFL-Security/tree/b24b87b71c775e58a28119a3fff506565f651dfb/experiments/benign) as a unit. All nine files at the qualified parent match the common ancestor. These are one-sided changes. The other revision adds an H0 comparison to the earlier C0–C2 study. Its experimental grid and replay assumptions do not define the E6.0 registry. Preserve it by commit, without adding its runners to the active study. This does not establish equivalence between the implementations.

| Path under experiments/benign | Decision and rationale |
|---|---|
| EVIDENCE.md | Keep the original evidence guide. Read the H0 addendum with its own revision. |
| attack_utility.py | Keep historical behaviour with its original study and tests. |
| ead_r2.py | Retain the earlier detector study context separately from the current primary comparison. |
| r2.py | Keep the revision-specific R2 controls together. |
| replay_r2.py | Pair replay with its original R2 outputs. No cross-revision reuse is assumed. |
| run_e13.py | Preserve E1.3 provenance and the original archive interpretation. |
| run_study.py | Keep the H0 grid separate from the current two-domain registry. |
| test_attacks.py | Retain regression expectations with their corresponding implementation. |
| test_study.py | Keep grid expectations with the originating runner. |
| night192.py | Both sides changed. Retain the modular worker and the exact clean KD worker as night192_kd.py under the [RC-03B.1 decision](../rc03b1/README.md). |

[IDS](../../docs/methodology/E60V.md) retains 256 rounds. [Images](../../docs/methodology/IMAGE192_POLICY.md) retains 192. The seven KD paths and 33 other required paths remain under the [RC-03B.2 register](../rc03b2/register.json). No training, archive migration, branch deletion or production release follows from this review.

Run check.py from a fresh full clone. The check reads Git objects without importing experiment modules. The PC02 command also creates a separate Git bundle for the candidate and both original tips. Keep the bundle with the transcript. It preserves source history only. Result archives and independent backups require separate verification. RC-03B.1 and RC-03B.2 launchers remain pinned to their original commits.
