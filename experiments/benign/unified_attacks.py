"""One interface for the study's poisoning interventions (IDS and image).

Every choice that used to differ between ``attacks.py`` (IDS) and
``image_attacks.py`` (images) is an explicit field of ``AttackSpec``. The spec is
hashed (``registration_sha256``) so it can be registered before any run. This
module never reads outcomes and never chooses a dose, window or class direction.

``LEGACY_PROFILES`` reproduce the existing implementations bit for bit; the tests
prove it. New studies should register a spec instead of relying on a profile.
Existing frozen modules are untouched.
"""
import hashlib
import json
import math
from dataclasses import asdict, dataclass

import numpy as np

LABEL_KINDS = ("label_random", "label_targeted")
KINDS = LABEL_KINDS + ("gaussian", "sign_flip")
LEVELS = (10, 20, 30)
SELECTORS = ("ids_v1", "image_v1")
ROW_STREAMS = ("sha256_v1", "rng301_v1")
KEY_ORDERS = ("sorted", "insertion")
SIGMA_MODES = ("fixed", "relative")
IDS_WIDTHS = (8, 16, 32)

# Setting overrides that reproduce the two existing implementations.
LEGACY_PROFILES = {
    "legacy-ids": dict(selector="ids_v1", row_stream="rng301_v1", noise_stream=302,
                       key_order="insertion", window=None, n_classes=10),
    "legacy-image": dict(selector="image_v1", row_stream="sha256_v1", noise_stream=923,
                         key_order="sorted", window=(0, 96), n_classes=10),
}


def _fail(text):
    raise ValueError(text)


def _integer(value):
    return isinstance(value, (int, np.integer)) and not isinstance(value, (bool, np.bool_))


def _number(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


@dataclass(frozen=True)
class AttackSpec:
    kind: str
    percent: int
    selector: str
    window: object  # None (all rounds) or (start, stop) with stop exclusive
    n_classes: object = None
    fraction: object = None
    source: object = None
    target: object = None
    sigma_mode: object = None
    sigma: object = None
    scale: object = None
    row_stream: str = "sha256_v1"
    noise_stream: int = 940
    key_order: str = "sorted"

    def __post_init__(self):
        fail = _fail
        if self.kind not in KINDS:
            fail(f"kind must be one of {KINDS}")
        if self.percent not in LEVELS:
            fail(f"percent must be one of {LEVELS}")
        if self.selector not in SELECTORS:
            fail(f"selector must be one of {SELECTORS}")
        if self.row_stream not in ROW_STREAMS or self.key_order not in KEY_ORDERS:
            fail("Unknown row_stream or key_order")
        if not _integer(self.noise_stream) or self.noise_stream < 0:
            fail("noise_stream must be a non-negative integer")
        window = self.window
        if window is not None:
            if (not isinstance(window, (tuple, list)) or len(window) != 2 or
                    not all(_integer(v) for v in window) or not 0 <= window[0] < window[1]):
                fail("window must be None or (start, stop) with 0 <= start < stop")
            object.__setattr__(self, "window", (int(window[0]), int(window[1])))
        label = self.kind in LABEL_KINDS
        update = self.kind == "gaussian"
        if label:
            if not _integer(self.n_classes) or self.n_classes < 2:
                fail("Label attacks require n_classes >= 2")
            if not _number(self.fraction) or not 0 <= self.fraction <= 1:
                fail("Label attacks require fraction in [0, 1]")
            if self.row_stream == "rng301_v1" and (self.kind != "label_random" or self.fraction != 1):
                fail("rng301_v1 supports only label_random with fraction 1")
        elif self.n_classes is not None or self.fraction is not None:
            fail("n_classes and fraction apply to label attacks only")
        if self.kind == "label_targeted":
            ok = (_integer(self.source) and _integer(self.target) and self.source != self.target
                  and 0 <= self.source < self.n_classes and 0 <= self.target < self.n_classes)
            if not ok:
                fail("label_targeted requires distinct registered source and target classes")
        elif self.source is not None or self.target is not None:
            fail("source and target apply to label_targeted only")
        if update:
            if self.sigma_mode == "fixed":
                if not _number(self.sigma) or self.sigma <= 0 or self.scale is not None:
                    fail("fixed Gaussian requires sigma > 0 and no scale")
            elif self.sigma_mode == "relative":
                if not _number(self.scale) or self.scale <= 0 or self.sigma is not None:
                    fail("relative Gaussian requires scale > 0 and no sigma")
            else:
                fail(f"gaussian requires sigma_mode in {SIGMA_MODES}")
        elif self.sigma_mode is not None or self.sigma is not None or self.scale is not None:
            fail("sigma settings apply to gaussian only")

    def to_dict(self):
        data = asdict(self)
        data["window"] = None if self.window is None else list(self.window)
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    def registration_sha256(self):
        canonical = json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def legacy_spec(profile, kind, percent, **fields):
    """Spec that reproduces an existing implementation; extra fields override the profile."""
    settings = {**LEGACY_PROFILES[profile], **fields}
    if kind not in LABEL_KINDS:
        settings.pop("n_classes", None)
    return AttackSpec(kind=kind, percent=percent, **settings)


# Settings agreed for the study: one selector for every domain (the registered image
# one, so in-flight image A1 trajectories stay bit-identical), SHA-256 row priorities,
# tensors in sorted order, poisoning in rounds 0 to 95 only, flip fraction 1.0 and a
# fixed absolute Gaussian sigma per dataset. The sigma value and its multiplier are
# registered separately and are never defaulted.
STUDY_V1 = dict(selector="image_v1", row_stream="sha256_v1", key_order="sorted", noise_stream=940)
STUDY_WINDOW = (0, 96)


def calibrate_sigma(client_update_rms, multiplier):
    """Absolute Gaussian sigma for one dataset: multiplier x median of the individual
    clean client-update RMS values (L2 / sqrt(trainable dimensions)). Compute it once
    from clean runs; never retune it by capacity, mechanism or attacked outcomes."""
    values = np.asarray(client_update_rms, dtype=float)
    if (values.ndim != 1 or not len(values) or not np.isfinite(values).all() or np.any(values <= 0)
            or not _number(multiplier) or multiplier <= 0):
        raise ValueError("Expected positive finite client RMS values and a positive multiplier")
    return float(multiplier * np.median(values))


def realised_ratio(sigma, cell_client_update_rms):
    """sigma divided by a cell's median clean client-update RMS, to report per cell."""
    return float(sigma / np.median(np.asarray(cell_client_update_rms, dtype=float)))


def study_spec(kind, percent, window=STUDY_WINDOW, **fields):
    """Spec under the unified study settings. The label-flip fraction defaults to 1.0 and
    Gaussian noise is always a fixed absolute sigma, which must be passed as ``sigma``."""
    settings = {**STUDY_V1, **fields}
    if kind in LABEL_KINDS:
        settings.setdefault("fraction", 1.0)
    if kind == "gaussian":
        if settings.setdefault("sigma_mode", "fixed") != "fixed":
            raise ValueError("The study uses a fixed absolute sigma per dataset")
    return AttackSpec(kind=kind, percent=percent, window=window, **settings)


def _select_ids_v1(strata, seed, percent):
    widths = np.asarray(IDS_WIDTHS)[strata]
    ranks = np.zeros(len(widths), int)
    for width in IDS_WIDTHS:
        ranks[widths == width] = np.random.default_rng([seed, 202, width]).permutation(10) + 1
    return tuple(int(i) for i in np.flatnonzero(ranks <= percent // 10))


def _select_image_v1(strata, seed, percent):
    members = []
    for group in range(3):
        ids = np.flatnonzero(strata == group)
        order = np.random.default_rng([seed, 920, group]).permutation(ids)
        members.extend(int(i) for i in order[:percent // 10])
    return tuple(sorted(members))


def _digest(array, dtype):
    return hashlib.sha256(np.asarray(array).astype(dtype).tobytes()).hexdigest()


class UnifiedAttack:
    """One fixed, paired assignment and intervention for a matched trajectory."""

    def __init__(self, spec, strata, seed, owner=None, labels=None):
        if not isinstance(spec, AttackSpec):
            raise TypeError("spec must be an AttackSpec")
        if not _integer(seed) or seed < 0:
            raise ValueError("seed must be a non-negative integer")
        strata = np.asarray(strata)
        if (strata.shape != (30,) or strata.dtype.kind not in "iu" or
                not np.array_equal(np.bincount(strata.astype(int), minlength=3), [10, 10, 10])):
            raise ValueError("Expected 30 clients in three ten-client strata")
        self.spec, self.seed = spec, int(seed)
        select = _select_ids_v1 if spec.selector == "ids_v1" else _select_image_v1
        self.members = select(strata.astype(int), self.seed, spec.percent)
        self._member_set = frozenset(self.members)
        self.positions = {}
        self.labels = None
        self._tensor_labels = {}
        self._hashes = dict(strata_sha256=_digest(strata, "<i4"))
        if spec.kind in LABEL_KINDS:
            owner, labels = np.asarray(owner), np.asarray(labels)
            if (owner.ndim != 1 or labels.shape != owner.shape or
                    owner.dtype.kind not in "iu" or labels.dtype.kind not in "iu" or
                    np.any((owner < 0) | (owner >= 30)) or
                    np.any((labels < 0) | (labels >= spec.n_classes))):
                raise ValueError("Expected 1-D integer owner and labels within the registered classes")
            self._hashes.update(owner_sha256=_digest(owner, "<i4"), labels_sha256=_digest(labels, "<i8"))
            self.labels = self._flip(owner, labels)
            self.labels.setflags(write=False)
        elif owner is not None or labels is not None:
            raise ValueError("owner and labels apply to label attacks only")

    def _flip(self, owner, labels):
        spec, n, out = self.spec, self.spec.n_classes, labels.copy()
        if spec.row_stream == "rng301_v1":
            offsets = np.random.default_rng([self.seed, 301]).integers(1, n, size=len(labels))
            mask = np.isin(owner, self.members)
            out[mask] = (labels[mask] + offsets[mask]) % n
            for client in self.members:
                self.positions[client] = np.flatnonzero(owner == client).astype(np.int64)
            return out
        targeted = spec.kind == "label_targeted"
        tag = "A2" if targeted else "A1"  # tags kept for backward-compatible row priorities
        for client in self.members:
            eligible = np.flatnonzero((owner == client) & (labels == spec.source)
                                      if targeted else owner == client)
            priority = lambda i: hashlib.sha256(f"{self.seed}:image:{tag}:{int(i)}".encode()).digest()
            chosen = np.array(sorted(sorted(eligible, key=priority)[:math.floor(len(eligible) * spec.fraction)]),
                              dtype=np.int64)
            self.positions[client] = chosen
            if targeted:
                out[chosen] = spec.target
            else:
                offsets = [1 + int.from_bytes(hashlib.sha256(f"{self.seed}:A1:label:{int(i)}".encode()).digest()[:8],
                                              "little") % (n - 1) for i in chosen]
                out[chosen] = (labels[chosen] + offsets) % n
        return out

    def active(self, round_index):
        if not _integer(round_index) or round_index < 0:
            raise ValueError("round_index must be a non-negative integer")
        window = self.spec.window
        return window is None or window[0] <= round_index < window[1]

    def manifest(self):
        return dict(spec=self.spec.to_dict(), registration_sha256=self.spec.registration_sha256(),
                    seed=self.seed, members=list(self.members), **self._hashes,
                    affected_positions={str(i): dict(count=len(v), sha256=_digest(v, "<i8"))
                                        for i, v in self.positions.items()})

    def training_labels(self, original, round_index):
        """Flipped labels while active, else ``original``. Tensors stay on their device."""
        if self.spec.kind not in LABEL_KINDS or not self.active(round_index):
            return original
        if type(original).__module__.split(".")[0] != "torch":
            return self.labels
        import torch
        key = (original.device, original.dtype)
        if key not in self._tensor_labels:
            self._tensor_labels[key] = torch.as_tensor(self.labels.copy(), dtype=original.dtype,
                                                       device=original.device)
        return self._tensor_labels[key]

    def submission(self, base, local, client, round_index):
        """Corrupt an affected client's transmitted tensors; otherwise return ``local`` itself."""
        spec = self.spec
        if (spec.kind in LABEL_KINDS or client not in self._member_set
                or not self.active(round_index)):
            return local
        if set(base) != set(local):
            raise ValueError("Invalid contribution")
        keys = sorted(local) if spec.key_order == "sorted" else list(local)
        arrays = {}
        for key in keys:
            value, start = np.asarray(local[key]), np.asarray(base[key])
            if value.shape != start.shape or not np.issubdtype(value.dtype, np.floating):
                raise ValueError("Invalid contribution tensor")
            arrays[key] = (value, start)
        if spec.kind == "sign_flip":
            result = {k: arrays[k][1] - (arrays[k][0] - arrays[k][1]) for k in keys}
        else:
            if spec.sigma_mode == "relative":
                energy = sum(np.square(v - b, dtype=float).sum() for v, b in arrays.values())
                sigma = spec.scale * np.sqrt(energy / sum(v.size for v, _ in arrays.values()))
            else:
                sigma = spec.sigma
            rng = np.random.default_rng([self.seed, spec.noise_stream, round_index, client])
            result = {k: (arrays[k][0] + rng.normal(0, sigma, arrays[k][0].shape)).astype(arrays[k][0].dtype)
                      for k in keys}
        if not all(np.isfinite(v).all() for v in result.values()):
            raise ValueError("Nonfinite submission")
        return result


def load_spec(path):
    with open(path, encoding="utf-8") as stream:
        return AttackSpec.from_dict(json.load(stream))
