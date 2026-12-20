"""Small read-only provenance checks used before accepting a study plan."""

from hashlib import sha256
from pathlib import Path


def verified_file(root: Path, relative_path: str, expected_sha256: str) -> Path:
    """Resolve a tracked policy and reject a changed or escaped file."""
    root = Path(root).resolve()
    path = (root / relative_path).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Missing or escaped policy file: {relative_path}")
    if sha256(path.read_bytes()).hexdigest() != expected_sha256:
        raise ValueError(f"Policy digest changed: {relative_path}")
    return path
