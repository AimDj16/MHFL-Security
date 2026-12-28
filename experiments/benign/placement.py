"""PLACE-v1: three attackers chosen by how much of one class they hold, not at random.

"high" = the three clients with the most training rows of the class. "none" = three of the clients
that hold no row of it, drawn by the seed. Everything else (flip rule, rows, window) is the attack
of the main grid. Clients have equal size, so both arms control the same number of rows.
The registration is configs/studies/PLACE-v1.json.
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

REGISTRATION = Path(__file__).resolve().parents[2] / 'configs/studies/PLACE-v1.json'
ARMS = ('high', 'none')
TARGETED = ('label_targeted', 'label_toward_benign')


def load():
    return json.loads(REGISTRATION.read_text(encoding='utf-8'))


def cells(domain):
    """The six cells of one block, clean first. domain is 'ids' or 'images'."""
    return ['clean'] + load()['cells'][domain]


def split(cell):
    """('label_random-10-high') -> ('label_random-10', 'high'); other cells -> (cell, None)."""
    base, _, arm = cell.rpartition('-')
    return (base, arm) if arm in ARMS else (cell, None)


def class_of(dataset, kind):
    """Targeted flips use the registered source class; the other attacks use the class fixed here."""
    reg = load()
    return reg['targeted_source' if kind in TARGETED else 'untargeted_class'][dataset]


def members(owner, labels, class_id, arm, seed):
    owner, labels = np.asarray(owner), np.asarray(labels)
    held = np.bincount(owner[labels == class_id], minlength=30)
    order = np.random.default_rng([seed, 777]).permutation(30)       # decides ties only
    if arm == 'high':
        chosen = sorted(order, key=lambda i: -held[i])[:3]
    elif arm == 'none':
        chosen = [i for i in order if held[i] == 0][:3]
        if len(chosen) != 3:
            raise ValueError('Fewer than three clients without the class')
    else:
        raise ValueError('Unknown arm')
    share = float(held[list(chosen)].sum() / held.sum())
    return tuple(sorted(int(i) for i in chosen)), share


def apply_ids(attack, owner, labels, class_id, arm):
    """Move a UnifiedAttack (built at 10 percent) to the chosen clients."""
    chosen, share = members(owner, labels, class_id, arm, attack.seed)
    attack.members, attack._member_set = chosen, frozenset(chosen)
    attack.positions, attack._tensor_labels = {}, {}
    if attack.labels is not None:
        attack.labels = attack._flip(np.asarray(owner), np.asarray(labels))
        attack.labels.setflags(write=False)
    attack.placement = dict(arm=arm, class_id=int(class_id), class_share=share)
    plain = attack.manifest
    attack.manifest = lambda: dict(plain(), placement=attack.placement)
    return attack


def apply_images(attack, owner, labels, class_id, arm):
    """Move an ImageAttack (built at 10 percent) to the chosen clients. Same flip rule as ImageAttack."""
    owner, labels = np.asarray(owner), np.asarray(labels)
    chosen, share = members(owner, labels, class_id, arm, attack.seed)
    attack.members, attack.positions, attack._tensor_labels = chosen, {}, {}
    out = labels.copy()
    if attack.kind in ('A1', 'A2'):
        seed, kind, fraction = attack.seed, attack.kind, attack.config['fraction']
        source, target = attack.config.get('source'), attack.config.get('target')
        for client in chosen:
            eligible = np.flatnonzero((owner == client) & ((labels == source) if kind == 'A2' else True))
            priority = lambda i: hashlib.sha256(f'{seed}:image:{kind}:{int(i)}'.encode()).digest()
            rows = np.array(sorted(sorted(eligible, key=priority)[:math.floor(len(eligible) * fraction)]), dtype=np.int64)
            attack.positions[client] = rows
            if kind == 'A2':
                out[rows] = target
            else:
                offsets = [1 + int.from_bytes(hashlib.sha256(f'{seed}:A1:label:{int(i)}'.encode()).digest()[:8],
                                              'little') % 9 for i in rows]
                out[rows] = (labels[rows] + offsets) % 10
    out.setflags(write=False)
    attack.labels = out
    attack.config = dict(attack.config, placement=arm, class_id=int(class_id), class_share=share)
    return attack


IDS_PCS = [f'PC{n:02}' for n in range(1, 11)]
IMAGE_PCS = [f'PC{n:02}' for n in (11, 12, 13, 14, 15, 16, 7, 8, 9, 10)]


def blocks(datasets, pcs):
    """One block = one dataset and seed, all six cells on one PC."""
    seeds = load()['seeds']
    return [(pcs[i], d, s) for i, (s, d) in enumerate((s, d) for s in seeds for d in datasets)]


def ids_rows():
    return [dict(pc=pc, dataset=d, seed=s, condition='HS', method='FedAvg-Medium', cell=c)
            for pc, d, s in blocks(('5g-nidd', 'ton-iot'), IDS_PCS) for c in cells('ids')]


def image_rows():
    return [dict(dataset=d, seed=s, condition='HS', method='FedAvg-Medium', cell=c, phase=0, pc=pc)
            for pc, d, s in blocks(('cifar10', 'fashion-mnist'), IMAGE_PCS) for c in cells('images')]
