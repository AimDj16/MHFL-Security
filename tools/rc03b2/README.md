# RC-03B.2 | Reconciliation register

This candidate extends the qualified RC-03B.1 parent. The [register](register.json) maps 40 required RC-03A paths to 43 source versions. Seven paths remain under RC-03B.1. The remaining 33 account for 36 versions. Source commits refer to AimDj16/MHFL-Security. The RC-03A historical and superseded classifications remain unchanged.

## Methodology

The [earlier E6.0C](../../docs/methodology/history/8a500448/E6.0C.md) left the master-teacher policy open. The [later E6.0C](../../docs/methodology/E6.0C.md) changes two lines in section 5. It specifies DC-FL S4 without a master model and points to the [aggregation decision](../../docs/methodology/E6.0D.1-aggregation.md). Use this version for the architecture decision. AG6-V0 remains supplementary. Neither document authorises additional experiments. Both originals are byte-preserved. The S4 rationale links directly to its historical audit script. The earlier population and evaluation proposals are linked for context only.

Keep [IDS](../../docs/methodology/E60V.md) at 256 rounds and [images](../../docs/methodology/IMAGE192_POLICY.md) at 192. The original Section 3.3 and the Stage A, B and B.2 provenance records are retained. Historical launch instructions, assignments and proposed controls do not change domain policies or readiness.

## Reproduction boundaries

The snapshot directory stores original source bytes as text to prevent test discovery and accidental launch. Reproduce historical work from the full source revision in the register. Keep its supporting dependencies and workstation checks. The transfer helper remains pinned by run_night192.ps1 at 28ea058f63b38eeec4f23b6da2e375a66ea7e252.

| Frozen-parent worker blob | Original context | Pairing |
|---|---|---|
| b7c9817 | Original same-host audit | run_frozen_rolex.ps1 |
| 98043e4 | Central PC02 audit | run_central_rolex.ps1 and central_rolex.py with pc04_on_pc02 |
| 3710185 | Offloaded audit | run_frozen_rolex.ps1 with transfer mapping |

Use the transfer dependency from each relevant original checkout. The three variants share a test source and the ordinary launcher. They are not interchangeable. Preserve B1, B2 and B3 diagnostics separately from the primary delivered evaluation.

Run python -B tools/rc03b2/check.py from the pinned fresh clone with core.autocrlf=false. The check verifies the parent diff, source register and frozen decisions, then runs 11 synthetic partition, allocation and categorical review tests in temporary storage. It does not execute historical launchers, requalify the parent KD runtime, test every archived module, inspect results or verify backups. No migration, merge or release is authorised.
