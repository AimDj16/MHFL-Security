"""Common training and evaluation for the pilot and its matched replays."""
import os

import numpy as np
import torch
from torch import nn


def configure_device(device):
    device = torch.device(device)
    if device.type not in ("cpu", "cuda"):
        raise ValueError("Expected cpu or cuda")
    if device.type == "cuda":
        # Configure cuBLAS before the first CUDA call in this process.
        workspace = os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
        if workspace not in (":4096:8", ":16:8"):
            raise RuntimeError("Set CUBLAS_WORKSPACE_CONFIG to :4096:8 or :16:8")
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA requested but unavailable. Check the NVIDIA driver "
                               "and install a CUDA-enabled PyTorch build.")
        torch.backends.cuda.matmul.fp32_precision = "ieee"
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    return device


def cross_entropy(logits, labels):
    if logits.is_cuda:
        # CUDA NLLLoss can be rejected by strict deterministic mode.
        # The pilot uses unweighted, integer labels with no ignored targets.
        return -logits.log_softmax(dim=1).gather(1, labels[:, None]).mean()
    return nn.functional.cross_entropy(logits, labels)


def arrays(model):
    return {k: v.detach().cpu().numpy().copy() for k, v in model.state_dict().items()}


class LocalMLP:
    """Initialise on CPU for a common seed, fit on device, aggregate in NumPy."""

    def __init__(self, x, dev, labels, seed, device):
        self.device = configure_device(device)
        torch.manual_seed(seed)
        # Upload observations once per trajectory, including read-only memmaps.
        self.x = torch.tensor(x, device=self.device) if self.device.type == "cuda" else x
        self.dev = torch.tensor(dev, device=self.device)
        self.labels = labels

    def net(self, width):
        return nn.Sequential(nn.Linear(self.x.shape[1], width), nn.ReLU(), nn.Linear(width, 10))

    def restore(self, state):
        model = self.net(len(state["0.bias"]))
        model.load_state_dict({k: torch.from_numpy(v.copy()) for k, v in state.items()})
        return model.to(self.device)

    def client_batch(self, ids, y):
        if self.device.type == "cuda":
            features = self.x.index_select(0, torch.as_tensor(ids, device=self.device))
        else:
            features = torch.from_numpy(self.x[ids])
        return features, torch.as_tensor(y[ids], device=self.device)

    def fit(self, base, features, labels):
        model = self.restore(base)
        opt = torch.optim.SGD(model.parameters(), lr=.05)
        losses = []
        for start in range(0, len(features), 128):
            opt.zero_grad()
            loss = cross_entropy(model(features[start:start+128]), labels[start:start+128])
            losses.append(loss.detach())
            loss.backward()
            opt.step()
        # Synchronise once per client instead of after every GPU minibatch.
        if not torch.stack(losses).isfinite().all():
            raise ValueError("Nonfinite loss")
        return model

    @torch.no_grad()
    def evaluate(self, state, *, observer=None, round_id=None, width=None):
        logits = self.restore(state)(self.dev)
        if not logits.isfinite().all():
            raise ValueError("Nonfinite predictions")
        predictions = logits.argmax(1).cpu().numpy()
        cm = np.bincount(10*self.labels + predictions, minlength=100).reshape(10, 10)
        if observer is not None:
            observer(round_id, width, predictions)
        return float((2*cm.diagonal() / np.maximum(cm.sum(0)+cm.sum(1), 1)).mean())
