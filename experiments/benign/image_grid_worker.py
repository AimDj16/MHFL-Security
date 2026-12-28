"""One run of the image grid (IMG-POLICY-v1.1): any method, clean or attacked, resumable.

`trajectory` joins the two frozen workers: night192 (attacks, no server training) and night192_kd (server training, no
attacks). test_image_grid_worker.py checks that it gives the same tensors as each of them where they apply.
A run whose numbers stop being finite is repeated from its last checkpoint. If it stops in the same round again it is
sealed as a collapsed run (policy v1.1), never dropped.
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
import platform
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

import image_grid as grid
import placement
import repeat_seeds
from boosting import boost, factor_for
from image_attacks import ImageAttack
from image_pilot import SignFlip

FED_PIN = '2a8bec72d33fe835b2f3c56e4e175a8232dd6927'
SERVER = ('FedDF', 'DCFL-S4')


class Collapse(Exception):
    def __init__(self, round_index, reason):
        super().__init__(f'Numbers not finite in round {round_index}: {reason}')
        self.round, self.reason = round_index, reason


class WidthSigma(ImageAttack):
    """A3 with sigma chosen by the client's model width. Same members and random numbers as ImageAttack."""

    def __init__(self, percent, multiplier, reference, widths, owner, strata, labels, seed):
        super().__init__(dict(kind='A3', percent=percent, sigma=1.0, mode='additive'), owner, strata, labels, seed)
        self.widths = [int(w) for w in widths]
        if multiplier <= 0 or len(self.widths) != 30:
            raise ValueError('Expected a positive multiplier and 30 client widths')
        self.sigma = {w: multiplier * reference[str(w)] for w in sorted(set(self.widths))}
        self.config = dict(kind='A3', percent=percent, mode='additive', multiplier=multiplier,
                           sigma_by_width={str(w): s for w, s in self.sigma.items()})

    def submission(self, base, local, client, round_index):
        if client not in self.members or round_index >= 96:
            return local
        if round_index < 0 or set(base) != set(local):
            raise ValueError('Invalid contribution')
        rng = np.random.default_rng([self.seed, 923, round_index, client])
        sigma, out = self.sigma[self.widths[client]], {}
        for k in sorted(local):
            v = np.asarray(local[k])
            if v.shape != np.asarray(base[k]).shape or not np.issubdtype(v.dtype, np.floating):
                raise ValueError('Invalid contribution tensor')
            out[k] = (v + rng.normal(0, sigma, v.shape)).astype(v.dtype)
        return out


class BoostedTarget(ImageAttack):
    """A2 whose attacked clients also enlarge their submitted change by 1 / attacker share."""
    submits = True

    def __init__(self, percent, source, target, owner, strata, labels, seed):
        super().__init__(dict(kind='A2', percent=percent, fraction=1.0, source=source, target=target),
                         owner, strata, labels, seed)
        self.factor = factor_for(percent)
        self.config = dict(self.config, kind='boosted_target', boost_factor=self.factor)

    def submission(self, base, local, client, round_index):
        if client not in self.members or round_index >= 96:
            return local
        return boost(base, local, self.factor)


def place(attack, stratum, original):
    """Keep only the attackers of one size: the first three of its registered order (built from the 30 percent set)."""
    group, strata = stratum
    if attack.percent != 30 or len(attack.members) != 9:
        raise ValueError('Placement starts from the 30 percent attack')
    keep = tuple(i for i in attack.members if strata[i] == group)
    if len(keep) != 3:
        raise ValueError('Expected three attackers of one size')
    if attack.positions:
        labels = np.asarray(original).copy()
        for i in keep:
            labels[attack.positions[i]] = attack.labels[attack.positions[i]]
        labels.setflags(write=False)
        attack.labels, attack.positions = labels, {i: attack.positions[i] for i in keep}
    attack.members, attack.percent = keep, 10
    attack.config = dict(attack.config, percent=10, placement=('all Small', 'all Medium', 'all Large')[group])
    return attack


def build(reg, dataset, seed, cell, mark, widths, labels, classes):
    if cell == 'clean':
        return None
    kind, percent, where = grid.parse(cell)
    owner, strata = np.asarray(mark['owner']), np.asarray(mark['matching_strata'])
    arm = where if where in placement.ARMS else None
    size = 30 if where and not arm else percent
    if kind == 'sign_flip':
        a = SignFlip(size, owner, strata, labels, seed)
    elif kind == 'gaussian':
        a = WidthSigma(size, reg['gaussian_multiplier'], grid.sigma_reference()[dataset], widths, owner, strata, labels, seed)
    elif kind == 'label_random':
        a = ImageAttack(dict(kind='A1', percent=size, fraction=1.0), owner, strata, labels, seed)
    else:
        e = reg['events'][dataset]
        if classes[e['source']] != e['source_name'] or classes[e['target']] != e['target_name']:
            raise ValueError('Registered event does not match the class names')
        a = (BoostedTarget(size, e['source'], e['target'], owner, strata, labels, seed) if kind == 'boosted_target' else
             ImageAttack(dict(kind='A2', percent=size, fraction=1.0, source=e['source'], target=e['target']),
                         owner, strata, labels, seed))
    if arm:
        wanted = placement.class_of(dataset, kind)
        if list(classes).count(wanted) != 1:
            raise ValueError('Placement class is not in the dataset vocabulary')
        return placement.apply_images(a, owner, labels, list(classes).index(wanted), arm)
    return place(a, ({'small': 0, 'large': 2}[where], strata), labels) if where else a


def finite(states):
    return all(np.isfinite(np.asarray(a)).all() for s in states for a in s.values())


def trajectory(folder, seed, data, mark, widths, groups, env, limit=192, attack=None, server=None):
    import torch
    import night192 as n
    from night192 import p, f, check, encode, dispatch, combine, diagnostic, signature, store, load, SHARED, immutable
    folder.mkdir(exist_ok=True)
    immutable(folder / 'allocation.json', mark)
    x, y, dev, truth, flags = data
    context_input = [env, folder.name, seed, mark]
    if attack is not None:
        sha = lambda a, t: hashlib.sha256(np.asarray(a).astype(t).tobytes()).hexdigest()
        check(isinstance(attack, ImageAttack) and attack.owner_sha256 == sha(mark['owner'], '<i4') and
              attack.strata_sha256 == sha(mark['matching_strata'], '<i4') and
              attack.labels_sha256 == sha(y.detach().cpu().numpy(), '<i8') and attack.seed == seed,
              'Attack assignment mismatch')
        immutable(folder / 'attack.json', attack.manifest())
        context_input.append(attack.manifest())
    method = env['method']
    check((method in SERVER) == (server is not None), 'Wrong server binding')
    context = hashlib.sha256(encode(context_input).encode()).hexdigest()
    ids = [np.flatnonzero(np.asarray(mark['owner']) == i) for i in range(30)]
    sizes = list(map(len, ids))
    check(len(set(sizes)) == 1 and sum(sizes) == len(y), 'Wrong client sizes')
    cal = torch.as_tensor(mark['calibration_positions'], device=x.device)
    nets = {w: p.network(seed, x.device, w) for w in groups}
    parent = {w: p.parameters(nets[w]) for w in ((16,) if method in SHARED else groups)}
    engines = {w: p.Clients(x, y, ids, seed, p.parameters(nets[w]), 1, idx) for w, idx in groups.items()}

    def update(state, r):
        bases, merge = dispatch(state, widths, method, r)
        rows = {}
        if attack is not None:
            training_y = attack.training_labels(y) if r < 96 else y
            for engine in engines.values():
                engine.y = training_y
        for w, engine in engines.items():
            rows.update(engine.train(bases[w], r, p.SETTING))
        local = [diagnostic(i, w, rows[i][0], bases[w], rows[i][1], sizes[i]) for i, w in enumerate(widths)]
        if attack is not None and (attack.kind == 'A3' or getattr(attack, 'submits', False)):
            rows = {i: (attack.submission(bases[widths[i]], v, i, r), loss) for i, (v, loss) in rows.items()}
            for i, w in enumerate(widths):
                local[i]['submitted_l2'] = diagnostic(i, w, rows[i][0], bases[w], rows[i][1], sizes[i])['update_l2']
        check(finite(v for v, _ in rows.values()), 'Nonfinite submission')
        if server is not None:
            states, trace = server(state, groups, rows, ids, r + 1)
        else:
            states, trace = combine(state, groups, rows, sizes, merge, r), None
        check(finite(states.values()), 'Nonfinite aggregate')
        return states, local, trace

    history = []
    files = sorted(folder.glob('round-*.npz'))
    check(len(files) <= limit + 1, 'Too many checkpoints')
    for r, path in enumerate(files):
        check(path.name == f'round-{r:03}.npz', 'Non-contiguous history')
        saved = load(path)
        row = json.loads(str(saved['record']))
        check(row['context'] == context and row['round'] == r, 'Resume configuration mismatch')
        history.append(row)
        if r == len(files) - 1:
            parent = {w: {k: saved[f's{w}.{k}'] for k in s} for w, s in parent.items()}
    if files:
        print('Verified', folder.name, len(files), 'checkpoints', flush=True)
    for r in range(len(files), limit + 1):
        tick = time.perf_counter()
        local, trace = [], None
        try:
            if r:
                before = parent
                parent, local, trace = update(before, r - 1)
                if r == 1:
                    init = load(folder / 'round-000.npz')
                    restored = {w: {k: init[f's{w}.{k}'] for k in s} for w, s in before.items()}
                    repeat, other, replayed = update(restored, 0)
                    check(encode(trace) == encode(replayed) and local == other and
                          all(signature(v) == signature(repeat[w]) for w, v in parent.items()), 'Round 1 restart mismatch')
                    print('PASS exact round 1 replay', folder.name, flush=True)
            arrays = {f's{w}.{k}': v for w, s in parent.items() for k, v in s.items()}
            delivered, _ = dispatch(parent, widths, method, r)
            metrics = {}
            for w, s in delivered.items():
                key = str(w)
                metrics[key], pred, z = n.evaluate(nets[w], s, x, cal, dev, truth, flags)
                arrays['prediction' + key] = pred.astype(np.uint8)
                if r % 16 == 0:
                    arrays['logits' + key] = z
                for k, v in nets[w].named_buffers():
                    arrays[f'bn{w}.{k}'] = v.detach().cpu().numpy()
        except Exception as e:
            if re.search(r'finite', str(e), re.I):
                raise Collapse(r, str(e)) from e
            raise
        row = dict(context=context, round=r, models=metrics, clients=local, lr=p.lr(r - 1) if r else None,
                   dispatch=r - 1 if r else None, evaluation_phase=r % 64 if method == 'FedRolex' else 0,
                   seconds=time.perf_counter() - tick)
        if server is not None:
            row['server'] = trace
        arrays['record'] = encode(row)
        store(folder / f'round-{r:03}.npz', arrays)
        history.append(row)
        if r <= 3 or r % 8 == 0 or r == limit:
            print(folder.name, r, 'macro-F1', {w: round(s['primary']['macro_f1'], 5) for w, s in metrics.items()},
                  'seconds', round(row['seconds'], 2), flush=True)
    return history


def stored_history(folder):
    from night192 import load
    return [json.loads(str(load(q)['record'])) for q in sorted(folder.glob('round-*.npz'))]


def with_collapse(go, folder):
    """Return (history, None) or (partial history, collapse record). Two stops in one round make a collapse."""
    try:
        return go(), None
    except Collapse as first:
        print(first, '| repeating from the last checkpoint', flush=True)
        try:
            history = go()
        except Collapse as second:
            if second.round != first.round:
                raise RuntimeError(f'Unstable stop: rounds {first.round} and {second.round}') from second
            print('COLLAPSED in round', second.round, flush=True)
            return stored_history(folder), dict(round=second.round, reason=second.reason, attempts=2,
                                                last_measured_round=second.round - 1)
        raise RuntimeError(f'Stopped in round {first.round} once but not twice; result not trusted') from first


def round_rows(history, event):
    rows, (s, t) = [], (event['source'], event['target'])
    for h in history:
        for w, m in sorted(h['models'].items(), key=lambda v: int(v[0])):
            m = m['primary']
            cm = np.asarray(m['confusion'], float)
            rows.append(dict(round=h['round'], width=int(w), macro_f1=m['macro_f1'], accuracy=m['accuracy'], loss=m['loss'],
                             source_recall=cm[s, s] / cm[s].sum(), source_to_target=cm[s, t] / cm[s].sum()))
    return rows


def positions(folder, data, mark, widths, seed):
    """FedRolex only: score one saved clean model at all 64 rolling positions."""
    import torch
    import night192 as n
    x, _, dev, truth, flags = data
    cal = torch.as_tensor(mark['calibration_positions'], device=x.device)
    nets, rows = {w: n.p.network(seed, x.device, w) for w in (4, 8, 16)}, []
    for r in (96, 192):
        saved = n.load(folder / f'round-{r:03}.npz')
        parent = {16: {k[4:]: v for k, v in saved.items() if k.startswith('s16.')}}
        for phase in range(64):
            for w, s in n.dispatch(parent, widths, 'FedRolex', phase)[0].items():
                m = n.evaluate(nets[w], s, x, cal, dev, truth, flags)[0]['primary']
                rows.append(dict(round=r, phase=phase, width=w, macro_f1=m['macro_f1'], used=phase == r % 64))
    return rows


def write_csv(path, rows):
    with path.open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def seal(folder):
    """Full archive, and one for OneDrive without checkpoints or the shared data lists. Safe to repeat."""
    small = lambda q: q.suffix != '.npz' and not q.name.endswith(('-partition.json', '-adapter.json'))
    for end, keep in (('-results.zip', small), ('.zip', lambda q: True)):
        target = folder.with_name(folder.name + end)
        part = folder.with_name(folder.name + end + '.partial')
        with ZipFile(part, 'w', ZIP_DEFLATED, compresslevel=1) as z:
            for q in sorted(folder.rglob('*')):
                if q.is_file() and q.suffix not in ('.partial', '.part') and keep(q):
                    z.write(q, q.relative_to(folder).as_posix())
        with ZipFile(part) as z:
            if z.testzip() is not None:
                raise ValueError('Bad archive')
        os.replace(part, target)
        Path(str(target) + '.sha256').write_text(grid.sha(target) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ('name', 'pc'):
        ap.add_argument('--' + k, required=True)
    for k in ('repo', 'root', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    args = ap.parse_args(argv)
    import torch
    import fedagghub
    import image_e60a
    import image_fl as f
    import night192 as night
    from image_hs import PINS, skew
    reg = grid.load_registration()
    row = next((r for r in grid.plan(reg) + grid.plan(reg, 'repeat') + grid.plan(reg, 'place') if grid.name_of(r) == args.name), None)
    if row is None or args.out.name != args.name or grid.locked(reg, row):
        raise SystemExit('Not a run of the grid, or still locked: ' + args.name)
    d, seed, mode, method, cell = (row[k] for k in ('dataset', 'seed', 'condition', 'method', 'cell'))
    if f.git(args.repo, 'rev-parse', 'HEAD') != f.DH or os.environ.get('IMG_FED_PIN') != FED_PIN:
        raise SystemExit('Wrong DataHub or FedAggHub revision')
    if torch.cuda.device_count() != 1:
        raise SystemExit('Expected one CUDA GPU')
    folder, doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    image_e60a.SEEDS = (seed,)
    args.out.mkdir(exist_ok=True)
    w = grid.WIDTH.get(method, 0)
    kind = 'FedAvg' if w else method
    env = dict(policy=reg['policy'], grid='REPEAT-v1' if seed in repeat_seeds.SEEDS else reg['id'], dataset=d, seed=seed, mode=mode, method=kind, width=w, cell=cell,
               rounds=192, clients=30, batch=64, epochs=2, split_seed=6001, split=[90, 5, 5],
               alpha=.1 if mode in ('HS', 'HSM') else None, architecture='ResNet-20 Option A', lr='cosine192',
               datahub=f.DH, handoff=f.LOCK, fedagghub_commit=FED_PIN, torch=str(torch.__version__),
               numpy=np.__version__, server_bn='kd1024-b256' if kind in SERVER else None, reserved_test_accessed=False)
    image_e60a.immutable(args.out / 'run.json', env)
    with (args.out / 'sessions.jsonl').open('a') as h:
        h.write(json.dumps(dict(started=datetime.now(timezone.utc).isoformat(timespec='seconds'), pc=args.pc,
                                host=platform.node(), gpu=torch.cuda.get_device_name(0), python=platform.python_version(),
                                fedagghub=fedagghub.__version__, commit=f.git(Path(__file__).parent, 'rev-parse', 'HEAD'))) + '\n')
    cpu, marks = image_e60a.prepare(args, folder, doc, d, None)
    mark = marks[seed]
    if mark['partition_sha256'] != PINS[d]:
        raise SystemExit('Client data differ from the frozen partition')
    if mode in ('HS', 'HSM') and (d, seed) not in night.HS:
        night.HS[d, seed] = skew(d, seed, cpu[1], mark)[0]['allocation']  # new seeds have no earlier pin
    mark, widths, groups = night.ownership(d, seed, mode, cpu[1], mark, w)
    classes = json.loads((args.out / f'{d}-adapter.json').read_text())['classes']
    attack = build(reg, d, seed, cell, mark, widths, cpu[1], classes)
    data = tuple(torch.tensor(a, device='cuda') for a in cpu[:3]) + cpu[3:]
    server = None
    if kind in SERVER:
        import kd192
        server = kd192.ImageServer(kind, seed, *kd192.server_data(args, d, kind))
    run = args.out / 'run'
    history, collapse = with_collapse(
        lambda: trajectory(run, seed, data, mark, widths, groups, env, attack=attack, server=server), run)
    tag = dict(dataset=d, seed=seed, condition=mode, method=method, cell=cell)
    write_csv(args.out / 'rounds.csv', round_rows(history, reg['events'][d]))
    if collapse:
        (args.out / 'collapse.json').write_text(json.dumps(dict(tag, **collapse), indent=1))
    else:
        summary, metrics, per_class = [], [], []
        night.summarise(run, history, cpu[3], cpu[4], groups, tag, summary, metrics, per_class)
        for key, rows in (('summary', summary), ('metrics', metrics), ('per_class', per_class)):
            write_csv(args.out / f'{key}.csv', rows)
        if kind == 'FedRolex' and cell == 'clean':
            write_csv(args.out / 'positions.csv', positions(run, data, mark, widths, seed))
    with gzip.open(args.out / 'history.json.gz', 'wt', compresslevel=6) as h:
        h.write(night.encode(history))
    seal(args.out)
    print('COLLAPSED' if collapse else 'PASS', args.name, flush=True)


if __name__ == '__main__':
    sys.exit(main())
