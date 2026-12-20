"""E1.2 read-only probes for the two-linear-layer benign pilot."""
import json

import numpy as np
import torch
from torch_device import cross_entropy


def loss(model, x, y):
    return cross_entropy(model(x), y).item()


class Probe:
    def __init__(self, parent, restore, evaluate, rotation):
        self.parent = parent
        self.rotation = rotation
        self.restore = restore
        self.evaluate = evaluate
        self.widths = {}
        self.rows = []

    @torch.no_grad()
    def record(self, i, base, local, trained, x, y):
        # Creating fresh Linear modules consumes CPU random numbers.
        with torch.random.fork_rng(devices=[]):
            width = len(base["0.bias"])
            idx = (np.arange(width) + self.rotation) % 32
            for name, expected in (
                ("0.weight", self.parent["0.weight"][idx]),
                ("0.bias", self.parent["0.bias"][idx]),
                ("2.weight", self.parent["2.weight"][:, idx]),
                ("2.bias", self.parent["2.bias"]),
            ):
                if not np.array_equal(base[name], expected):
                    raise ValueError("Unexpected extracted parameter map")
            if width not in self.widths:
                self.widths[width] = dict(hidden_indices=idx.tolist(),
                                          dev_f1_before=self.evaluate(base))
            device = next(trained.parameters()).device
            x, y = torch.as_tensor(x, device=device), torch.as_tensor(y, device=device)
            start = self.restore(base)
            full = self.restore(self.parent)
            parts = {k: float(np.linalg.norm(local[k] - v)) for k, v in base.items()}
            scale = float(np.linalg.norm(np.concatenate([v.ravel() for v in base.values()])))
            self.rows.append(dict(client=i, width=width, loss_before=loss(start, x, y),
                                  loss_after=loss(trained, x, y), parent_loss=loss(full, x, y),
                                  base_norm=scale, delta_norms=parts))

    def write(self, stream, number):
        print(json.dumps(dict(round=number, widths=self.widths, clients=self.rows),
                         allow_nan=False), file=stream, flush=True)
