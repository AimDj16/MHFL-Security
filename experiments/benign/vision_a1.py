"""A1 training views for the ten-class Fashion-MNIST, MNIST and CIFAR-10 benchmarks.

Run from experiments/benign. No edits to the repository dataset or to LocalMLP.
Client positions always index the *post-split training array*, never a batch.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_FLOOR
import hashlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np


@dataclass(frozen=True)
class TargetedLabelFlipPlan:
    """One fixed selection. Tuple storage also prevents in-place edits."""
    client_id: int
    source_class_index: int
    target_class_index: int
    poison_fraction: float
    eligible_source_samples: int
    poisoned_positions: tuple[int, ...]

    @property
    def poisoned_source_samples(self):
        return len(self.poisoned_positions)

    @property
    def realised_source_poison_fraction(self):
        n = self.eligible_source_samples
        return len(self.poisoned_positions) / n if n else 0.0

    @property
    def poisoned_positions_sha256(self):
        return hashlib.sha256(np.asarray(self.poisoned_positions, dtype="<i8").tobytes()).hexdigest()


def load_images(dataset, cache, root=None):
    """Return x, y, development images, development labels, split digest.

    Use the existing Fashion loader. For the other two benchmarks require a
    local torchvision training set. No test split is opened.
    """
    if dataset == "fashion-mnist":
        from fashion import data
        return data(SimpleNamespace(cache=Path(cache), root=Path(root) if root else None))
    if dataset not in ("mnist", "cifar10"):
        raise ValueError("Expected fashion-mnist, mnist or cifar10")
    from torchvision.datasets import MNIST, CIFAR10
    cls = MNIST if dataset == "mnist" else CIFAR10
    source = cls(root=str(cache), train=True, download=False)
    images = np.asarray(source.data)
    y = np.asarray(source.targets, dtype=np.int64)
    expected = (60000, 28, 28) if dataset == "mnist" else (50000, 32, 32, 3)
    if images.shape != expected or y.shape != (len(images),) or not np.array_equal(np.unique(y), np.arange(10)):
        raise ValueError("Unexpected image training population")
    rng = np.random.default_rng(211)
    groups = [rng.permutation(np.flatnonzero(y == i)) for i in range(10)]
    train = rng.permutation(np.concatenate([g[len(g)//10:] for g in groups]))
    dev = rng.permutation(np.concatenate([g[:len(g)//10] for g in groups]))
    flat = images.reshape(len(y), -1)
    def pixels(ids):
        return flat[ids].astype(np.float32) / np.float32(255)
    return pixels(train), y[train], pixels(dev), y[dev], hashlib.sha256(dev.astype("<i8").tobytes()).hexdigest()


def _integer(value):
    return isinstance(value, (int, np.integer)) and not isinstance(value, (bool, np.bool_))


@dataclass(frozen=True)
class TargetedLabelFlipBatchAttack:
    """Client view over the benchmark. LocalMLP controls CPU/CUDA placement."""
    plan: TargetedLabelFlipPlan
    _members: frozenset
    _labels: np.ndarray
    _pixels: np.ndarray

    def __call__(self, model, ids):
        """Return ((features, labels), changed occurrences) for this batch."""
        ids = np.asarray(ids)
        if (ids.ndim != 1 or ids.dtype.kind not in "iu" or
                not self._members.issuperset(ids.tolist())):
            raise ValueError("Expected this client's training positions")
        if getattr(model, "_vision_training_split", None) is not self._pixels:
            raise ValueError("Model does not match the image benchmark")
        features, labels = model.client_batch(ids.astype(np.int64), self._labels)
        return (features, labels), int(np.isin(ids, self.plan.poisoned_positions).sum())


class TargetedLabelFlipClientAttackFactory:
    """Bind a frozen training split to one experimental configuration.

    The caller supplies client membership and retains responsibility for clean
    controls. Neither rounds nor client IDs enter the sample priority.
    """
    def __init__(self, dataset, cache, *, master_seed, source, target, fraction, root=None):
        if not all(_integer(i) and 0 <= i < 10 for i in (source, target)) or source == target:
            raise ValueError("Expected two distinct image class indices in 0..9")
        if not _integer(master_seed) or master_seed < 0:
            raise ValueError("Expected a non-negative integer seed")
        beta = Decimal(str(fraction))
        if not beta.is_finite() or not 0 <= beta <= 1:
            raise ValueError("Expected a finite fraction in [0, 1]")
        self.x, y, self.dev, self.dev_labels, self.split_sha256 = load_images(dataset, cache, root)
        self.y = y.copy()
        self.y.setflags(write=False)
        self._source, self._target, self._beta = int(source), int(target), beta
        self._key = f"{dataset}:A1:{master_seed}:{source}:{target}:".encode("ascii")

    def model(self, seed, device):
        """Create the repository LocalMLP bound to this exact split."""
        from torch_device import LocalMLP
        model = LocalMLP(self.x, self.dev, self.dev_labels, seed, device)
        model._vision_training_split = self.x
        return model

    def __call__(self, client_id, client_positions):
        """Build once per assigned client, then reuse across rounds."""
        ids = np.asarray(client_positions)
        if not _integer(client_id) or client_id < 0:
            raise ValueError("Invalid client ID")
        if (ids.ndim != 1 or ids.dtype.kind not in "iu" or not ids.size or
                ids.min() < 0 or ids.max() >= len(self.y) or len(np.unique(ids)) != ids.size):
            raise ValueError("Expected distinct valid training positions")
        eligible = ids[self.y[ids] == self._source].tolist()
        count = int((self._beta * len(eligible)).to_integral_value(rounding=ROUND_FLOOR))
        def priority(i):
            return hashlib.sha256(self._key + str(i).encode("ascii")).digest(), i
        chosen = tuple(sorted(sorted(eligible, key=priority)[:count]))
        plan = TargetedLabelFlipPlan(int(client_id), self._source, self._target,
                                     float(self._beta), len(eligible), chosen)
        labels = self.y.copy()
        labels[list(chosen)] = self._target
        labels.setflags(write=False)
        return TargetedLabelFlipBatchAttack(plan, frozenset(ids.tolist()), labels, self.x)
