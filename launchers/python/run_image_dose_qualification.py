"""Thin entry point for the isolated IMG-DOSE-QUAL-v1 worker."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from mhfl_security.studies.images.dose_qualification import main  # noqa: E402


if __name__ == "__main__":
    main()
