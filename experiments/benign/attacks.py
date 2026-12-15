"""Untargeted conditions for the local MHFL experiment."""
import numpy as np

from e2 import placement
from e15 import WIDTHS

KINDS = ("label", "gaussian", "sign")
LEVELS = (10, 20, 30)


class Attack:
    def __init__(self, kind, percent, seed, strata):
        if kind not in KINDS or percent not in LEVELS:
            raise ValueError("Unknown attack condition")
        if not np.array_equal(np.sort(strata), np.repeat(np.arange(3), 10)):
            raise ValueError("Expected ten clients per width")
        self.kind = kind
        self.name = f"{kind}-{percent}"
        self.seed = seed
        self.affected = placement(np.array(WIDTHS)[strata], seed) <= percent // 10

    def training_labels(self, y, clients):
        """One fixed, uniformly incorrect label per affected training example."""
        if self.kind != "label":
            return y
        mask = self.affected[clients]
        rng = np.random.default_rng([self.seed, 301])
        offsets = rng.integers(1, 10, size=len(y))
        result = y.copy()
        result[mask] = (y[mask] + offsets[mask]) % 10
        return result

    def submission(self, base, local, client, round_id):
        """Transform the assigned local delta relative to its own extracted base."""
        if not self.affected[client] or self.kind == "label":
            return local
        delta = {k: v - base[k] for k, v in local.items()}
        if self.kind == "sign":
            result = {k: base[k] - d for k, d in delta.items()}
        else:
            energy = sum(np.square(d, dtype=float).sum() for d in delta.values())
            sigma = np.sqrt(energy / sum(d.size for d in delta.values()))
            rng = np.random.default_rng([self.seed, 302, round_id, client])
            result = {k: (local[k] + rng.normal(0, sigma, d.shape)).astype(d.dtype)
                      for k, d in delta.items()}
        if not all(np.isfinite(v).all() for v in result.values()):
            raise ValueError("Nonfinite submission")
        return result
