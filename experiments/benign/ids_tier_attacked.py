"""Attacked trajectories for the tier-based methods (ClusterFedAvg, FedDF, DCFL-S4).

The loop mirrors tier_matrix.one line for line. Only three things differ, and each is a no-op without an attack:
  1. before a round's local training, the working label array is swapped for the attacked clients' rows;
  2. after local training, attacked clients' submissions are replaced before aggregation;
  3. the client records also carry the submitted update norm when it was changed.
Everything else (setup, qualification, checkpoints, server inputs) is the clean pipeline's own code.
"""
import hashlib
import json
import os
from contextlib import nullcontext
from pathlib import Path

import numpy as np

TIER_METHODS = ('ClusterFedAvg', 'FedDF', 'DCFL-S4', 'DCFL-V0')
CLIENT_NOISE = ('peak_gpu_bytes',)


def delta_l2(local, base):
    return float(np.sqrt(sum(np.square(local[k].astype(float) - base[k]).sum() for k in local)))


def train_tier(lib, folder, model, full, ids, y_clean, seed, widths, mark, method, inputs, attack, classes,
               rounds, out):
    """lib supplies m, opt, check, save, aggregate, evaluate, groups_for, server, ORDER (the clean pipeline's names)."""
    m, opt, check, save = lib.m, lib.opt, lib.check, lib.save
    folder = Path(folder)
    y_work = np.array(y_clean, copy=True)
    groups = lib.groups_for(widths)
    states = {w: s for w, s in m.planner('HeteroFL')(full, 1, widths)[1].items()}
    kd, val, labels = inputs
    backend = lib.server(method, model.device, kd, val, labels)
    cuda = model.device.type == 'cuda'
    if method == 'FedDF':
        kd = kd.to(model.device)
    def prepare(bases, r, _):
        def commit(rows, indices):
            return lib.aggregate(model, bases, groups, rows, indices, classes, method, backend, seed, r, kd)[0]
        return groups, bases, commit

    q = folder / 'qualification.json'
    if not q.exists():
        check(not list(folder.glob('round-*.npz')), 'Missing qualification')
        with m.monitor(out, folder.name + '-qualification', save) if cuda else nullcontext():
            save(q, m.qualify(model, states, ids, y_clean, seed, widths, prepare))
    replay = opt.read(q)['replay']
    context = hashlib.sha256(m.encode([mark, replay]).encode()).hexdigest()
    history = []
    files = sorted(folder.glob('round-*.npz'))
    check(len(files) <= rounds + 1 and all(p.name == f'round-{i:03}.npz' for i, p in enumerate(files)), 'Checkpoint gap')
    with m.monitor(out, folder.name + '-training', save) if cuda and len(files) <= rounds else nullcontext():
        for r in range(rounds + 1):
            path = folder / f'round-{r:03}.npz'
            if path.exists():
                with np.load(path, allow_pickle=False) as z:
                    record = json.loads(str(z['record']))
                    check(record['round'] == r and record['context'] == context, 'Checkpoint mismatch')
                    states = {w: {key: z[f'{w}/{key}'] for key in s} for w, s in states.items()}
            else:
                evidence, clients = {}, []
                if r:
                    index = r - 1
                    if attack is not None:
                        y_work[:] = attack.training_labels(y_clean, index)
                    rows = m.fit(model, ids, y_work, seed, r, (groups, states, None), replay)
                    sent_rows, stats = [], []
                    for i, before, after, local, t in rows:
                        base = states[widths[i]]
                        norm = sum(float(np.square(local[k].astype(float) - base[k]).sum()) for k in local) ** .5
                        entry = dict(id=i, width=widths[i], samples=len(ids[i]), before=before, after=after, l2=norm)
                        sent = local if attack is None else attack.submission(base, local, i, index)
                        if sent is not local:
                            entry['sent_l2'] = delta_l2(sent, base)
                        clients.append(entry)
                        sent_rows.append((i, before, after, sent, t))
                    states, evidence = lib.aggregate(model, states, groups, sent_rows, ids, classes, method, backend,
                                                     seed, r, kd)
                record = dict(round=r, context=context, server=evidence, clients=clients, **lib.evaluate(model, states))
                tmp = path.with_suffix('.partial')
                with tmp.open('wb') as f:
                    np.savez(f, record=m.encode(record), **{f'{w}/{k}': v for w, s in states.items() for k, v in s.items()})
                os.replace(tmp, path)
            history.append(record)
            if r in (0, 1, rounds) or r % 16 == 0:
                print(folder.name, r, 'tier mean macro-F1', record['macro_f1'], flush=True)
    save(folder / 'history.json', history)
    return history


def load_library():
    """The clean pipeline's own names, imported only where torch exists."""
    import dcfl_label_free as free
    import tier_matrix as tier
    from types import SimpleNamespace
    return SimpleNamespace(m=tier.m, opt=tier.opt, check=tier.check, save=tier.save, aggregate=free.aggregate,
                           evaluate=tier.evaluate, groups_for=tier.groups_for, server=free.server, ORDER=tier.ORDER,
                           # DCFL-V0 reads the unlabelled distillation rows only, exactly as FedDF does.
                           server_inputs=lambda zips, d, method: tier.server_inputs(
                               zips, d, 'FedDF' if method == free.METHOD else method))
