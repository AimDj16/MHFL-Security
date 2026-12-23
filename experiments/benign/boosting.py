"""Class-targeted model poisoning: train on targeted labels, then enlarge the submitted change.

The factor is not tuned. It is 1 / attacker share, the full model-replacement scale under equal client weights: the
attackers' mean change enters the average with weight one. Attackers are spread equally over the three sizes, so the
factor means the same for every size. All attacked clients enlarge their change, also those without a source-class row.
"""
import numpy as np


def factor_for(percent):
    if percent not in (10, 20, 30):
        raise ValueError('Expected 10, 20 or 30 percent')
    return 100 / percent


def boost(base, local, factor):
    if set(base) != set(local):
        raise ValueError('Invalid contribution')
    out = {}
    for k in local:
        a, b = np.asarray(local[k]), np.asarray(base[k])
        if a.shape != b.shape or not np.issubdtype(a.dtype, np.floating):
            raise ValueError('Invalid contribution tensor')
        out[k] = (b.astype(np.float64) + factor * (a.astype(np.float64) - b)).astype(a.dtype)
        if not np.isfinite(out[k]).all():
            raise ValueError('Nonfinite contribution')
    return out


class Boosted:
    """Wraps a targeted-label UnifiedAttack (IDS). Labels and members are exactly those of the unboosted attack."""

    def __init__(self, attack):
        self.attack, self.members = attack, attack.members
        self.factor = factor_for(attack.spec.percent)

    def active(self, index):
        return self.attack.active(index)

    def training_labels(self, original, index):
        return self.attack.training_labels(original, index)

    def submission(self, base, local, client, index):
        if client not in self.members or not self.active(index):
            return local
        return boost(base, local, self.factor)

    def manifest(self):
        return dict(self.attack.manifest(), boost_factor=self.factor)
