"""Inspect a proposed parameter qualification; never launch an experiment."""

import argparse
import json
import math
from pathlib import Path
from statistics import median

from mhfl_security.core.provenance import verified_file

PLAN = Path("configs/studies/images/IMG-PARAM-QUAL-v1.json")
ROOT = Path(__file__).resolve().parents[4]


def load_plan(root: Path = ROOT) -> dict:
    root = Path(root)
    plan = json.loads((root / PLAN).read_text(encoding="utf-8"))
    if plan.get("id") != "IMG-PARAM-QUAL-v1" or plan.get("status") != "PROPOSED_NOT_EXECUTABLE":
        raise ValueError("Qualification plan must remain an unlaunched proposal")
    refs = plan.get("frozen_references", {})
    if set(refs) != {"image_policy", "prior_a1_registration"}:
        raise ValueError("Missing frozen references")
    for entry in refs.values():
        verified_file(root, entry["path"], entry["sha256"])
    if plan.get("confirmatory_seeds") != [42, 211]:
        raise ValueError("IMG-192 confirmatory seeds changed")
    pilot = plan.get("qualification_seeds")
    if pilot != [17, 29] or set(pilot) & {42, 211}:
        raise ValueError("Qualification and confirmation seeds overlap")
    if plan.get("compromised_client_percent") != [10, 20, 30]:
        raise ValueError("Changed compromised-client proportions")
    doses = plan.get("candidate_doses", {})
    if doses.get("A1_row_fraction") != [0.25, 0.5, 1.0] or doses.get("A2_source_row_fraction") != [0.25, 0.5, 1.0] or doses.get("A3_rms_multiplier") != [0.25, 0.5, 1.0]:
        raise ValueError("Changed prespecified candidate grid")
    if plan.get("A2_events") != {"cifar10": None, "fashion-mnist": None}:
        raise ValueError("A2 event must be registered separately before execution")
    if plan.get("selection") != "report_full_grid_or_freeze_primary_before_confirmatory_results":
        raise ValueError("Unregistered dose-selection rule")
    return plan


def clean_update_rms(records: list[dict]) -> float:
    """Median per-coordinate RMS from *individual* clean client deltas.

    Each record must contain the L2 norm and trainable dimension of one client
    update. An aggregate or server delta cannot be substituted for these data.
    """
    if not records:
        raise ValueError("Individual clean updates are required")
    values = []
    for record in records:
        norm, dimensions = record["l2"], record["trainable_dimensions"]
        if (isinstance(norm, bool) or not isinstance(norm, (int, float)) or
                not math.isfinite(norm) or norm < 0 or
                isinstance(dimensions, bool) or not isinstance(dimensions, int) or dimensions <= 0):
            raise ValueError("Invalid individual update norm or dimension")
        values.append(norm / math.sqrt(dimensions))
    result = median(values)
    if result <= 0:
        raise ValueError("Clean update reference must be positive")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(load_plan(args.repo), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
