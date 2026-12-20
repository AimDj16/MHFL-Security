"""Frozen, opt-in A1/A2/A3 interventions for the 192-round image worker.

The caller registers image-specific settings. This module never chooses a class
direction or a numerical dose from observed outcomes.
"""
import hashlib
import json
import math

import numpy as np


KINDS = ("A1", "A2", "A3")
LEVELS = (10, 20, 30)


def _integer(value):
    return isinstance(value, (int, np.integer)) and not isinstance(value, (bool, np.bool_))


class ImageAttack:
    """One fixed assignment and intervention for a matched image trajectory."""

    def __init__(self, config, owner, strata, labels, seed):
        kind, percent = config.get("kind"), config.get("percent")
        if kind not in KINDS or percent not in LEVELS or not _integer(seed) or seed < 0:
            raise ValueError("Expected A1/A2/A3, 10/20/30 percent and non-negative seed")
        owner, strata, labels = map(np.asarray, (owner, strata, labels))
        if (owner.ndim != 1 or labels.shape != owner.shape or
                owner.dtype.kind not in "iu" or labels.dtype.kind not in "iu" or
                np.any((owner < 0) | (owner >= 30)) or np.any((labels < 0) | (labels >= 10)) or
                strata.shape != (30,) or strata.dtype.kind not in "iu" or
                not np.array_equal(np.bincount(strata.astype(int), minlength=3), [10, 10, 10])):
            raise ValueError("Expected 30 clients in three ten-client strata and ten image classes")
        self.kind, self.percent, self.seed = kind, percent, int(seed)
        self.config = dict(config)
        self.members = []
        for group in range(3):
            ids = np.flatnonzero(strata == group)
            order = np.random.default_rng([seed, 920, group]).permutation(ids)
            self.members.extend(int(i) for i in order[:percent // 10])
        self.members = tuple(sorted(self.members))
        self.owner_sha256 = hashlib.sha256(owner.astype("<i4").tobytes()).hexdigest()
        self.strata_sha256 = hashlib.sha256(strata.astype("<i4").tobytes()).hexdigest()
        self.labels_sha256 = hashlib.sha256(labels.astype("<i8").tobytes()).hexdigest()
        self.positions = {}
        self.labels = labels.copy()
        self._tensor_labels = {}
        fraction = config.get("fraction")
        if kind in ("A1", "A2"):
            if (not isinstance(fraction, (int, float)) or isinstance(fraction, bool) or
                    not math.isfinite(fraction) or not 0 <= fraction <= 1):
                raise ValueError("Label intervention requires fraction in [0, 1]")
            source, target = config.get("source"), config.get("target")
            if kind == "A2" and (not _integer(source) or not _integer(target) or
                                  not 0 <= source < 10 or not 0 <= target < 10 or source == target):
                raise ValueError("A2 requires distinct registered source and target class IDs")
            for client in self.members:
                eligible = np.flatnonzero((owner == client) & ((labels == source) if kind == "A2" else True))
                # The same row has the same priority in every paired trajectory.
                priority = lambda i: hashlib.sha256(f"{seed}:image:{kind}:{int(i)}".encode()).digest()
                chosen = np.array(sorted(sorted(eligible, key=priority)[:math.floor(len(eligible) * fraction)]), dtype=np.int64)
                self.positions[client] = chosen
                if kind == "A2":
                    self.labels[chosen] = target
                else:
                    offsets = [1 + int.from_bytes(hashlib.sha256(f"{seed}:A1:label:{int(i)}".encode()).digest()[:8], "little") % 9 for i in chosen]
                    self.labels[chosen] = (labels[chosen] + offsets) % 10
        else:
            sigma = config.get("sigma")
            if (not isinstance(sigma, (int, float)) or isinstance(sigma, bool) or
                    not math.isfinite(sigma) or sigma <= 0 or config.get("mode") != "additive"):
                raise ValueError("A3 requires positive finite sigma and explicit additive mode")
        self.labels.setflags(write=False)

    def manifest(self):
        return dict(config=self.config, seed=self.seed, members=list(self.members),
                    owner_sha256=self.owner_sha256, strata_sha256=self.strata_sha256,
                    labels_sha256=self.labels_sha256,
                    affected_positions={str(i): dict(count=len(v), sha256=hashlib.sha256(v.astype("<i8").tobytes()).hexdigest())
                                        for i, v in self.positions.items()})

    def training_labels(self, original):
        """Return labels of the same tensor type, on its original device."""
        if self.kind == "A3":
            return original
        import torch
        key = (original.device, original.dtype)
        if key not in self._tensor_labels:
            self._tensor_labels[key] = torch.as_tensor(
                self.labels.copy(), dtype=original.dtype, device=original.device)
        return self._tensor_labels[key]

    def submission(self, base, local, client, round_index):
        """Corrupt only an affected A3 client's transmitted trainable tensors."""
        if self.kind != "A3" or client not in self.members or round_index >= 96:
            return local
        if round_index < 0 or set(base) != set(local):
            raise ValueError("Invalid contribution")
        rng = np.random.default_rng([self.seed, 923, round_index, client])
        result = {}
        for key in sorted(local):
            value = np.asarray(local[key])
            if value.shape != np.asarray(base[key]).shape or not np.issubdtype(value.dtype, np.floating):
                raise ValueError("Invalid contribution tensor")
            result[key] = (value + rng.normal(0, self.config["sigma"], value.shape)).astype(value.dtype)
            if not np.isfinite(result[key]).all():
                raise ValueError("Nonfinite contribution")
        return result


def load_config(path, owner, strata, labels, seed):
    with open(path, encoding="utf-8") as stream:
        return ImageAttack(json.load(stream), owner, strata, labels, seed)
