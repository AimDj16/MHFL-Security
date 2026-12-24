"""DC-FL without labelled validation (planned ablation AG6-V0; registration IDS-DCFL-V0-v1).

Only the validation-based decisions differ from DCFL-S4:
  teacher    always the largest model, fixed before training (S4: highest validation accuracy in the round)
  candidate  every finite distilled model is delivered (S4: accepted only if validation accuracy does not drop)
Averaging within each size, distillation data, loss, optimiser, steps, seeds and row order are the S4 code itself.
"""
import numpy as np
import torch

import tier_server
from fedagghub.backends.dcfl_torch import TorchS4
from homo_clean import check
from tier_server import ORDER, ClusterBackend
from torch_device import arrays

METHOD = 'DCFL-V0'
TEACHER = ORDER[-1]


class LabelFreeBackend(TorchS4):
    """The S4 distillation backend with no validation rows or labels. Asking it for a score is an error."""

    def __init__(self, kd, device):
        super().__init__(kd, kd[:1], torch.zeros(1, dtype=torch.long), device=device)
        self.validation = self.labels = None
        self.averaging = ClusterBackend(device)

    def confusion(self, model, classes):
        raise RuntimeError('This DC-FL variant has no validation data')


def server(method, device, kd=None, val=None, labels=None):
    if method != METHOD:
        return tier_server.server(method, device, kd, val, labels)
    check(val is None and labels is None, 'Validation data must be withheld')
    return LabelFreeBackend(kd, device)


def aggregate(model, states, groups, rows, ids, names, method, backend, seed, r, kd=None):
    if method != METHOD:
        return tier_server.aggregate(model, states, groups, rows, ids, names, method, backend, seed, r, kd)
    averaged, evidence = tier_server.aggregate(model, states, groups, rows, ids, names, 'ClusterFedAvg',
                                               backend.averaging, seed, r)
    widths = dict(zip(ORDER, groups, strict=True))
    teacher = model.restore(averaged[widths[TEACHER]])
    before = backend.digest(teacher)
    out, decisions = dict(averaged), []
    for j, key in enumerate(ORDER):
        if key == TEACHER:
            decisions.append(dict(source=key, action='teacher'))
            continue
        student = model.restore(averaged[widths[key]])
        used, steps, loss, order = backend.train_candidate(student, teacher, len(names), seed + 1000 * r + j)
        check(backend.digest(teacher) == before, 'Teacher changed')
        out[widths[key]] = arrays(student)
        decisions.append(dict(source=key, action='deliver', seed=used, steps=steps, loss=loss, order_hash=order))
    check(all(np.isfinite(a).all() for s in out.values() for a in s.values()), 'Nonfinite state')
    evidence['decision'] = dict(rule='largest teacher, every finite candidate delivered, no validation data',
                                teacher=TEACHER, kd_size=backend.kd_size, decisions=decisions)
    return out, evidence
