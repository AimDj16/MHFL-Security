"""Read-only inspection of the proposed IMG-192 attack-parameter grid."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from mhfl_security.studies.images.qualification import main  # noqa: E402


if __name__ == "__main__":
    main()
