"""IDS attacked-run worker: one trajectory per call (FedAvg, HeteroFL and FedRolex).

Adds the unified attacks to the frozen clean IDS training code without modifying any of it:
* label attacks swap the label array the clients train on, only while the attack window is open;
* Gaussian and sign-flip attacks replace an attacked client's submitted weights just before
  aggregation, only while the window is open.
With ``--cell clean`` the call is exactly the clean call (same arguments, no wrapper), so a clean
control is produced by the same code path as an attacked run.

The clean archive came from PC02's software; this worker does not demand those versions. It records
its own environment and reports agreement with the archive as a measured difference.
Heavy modules (torch, fedagghub, the clean training stack) are imported only inside ``run_case``.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np

import placement
import repeat_seeds
from boosting import Boosted
from unified_attacks import UnifiedAttack, study_spec, AttackSpec

REGISTRATION = Path(__file__).resolve().parents[2] / 'configs/studies/ids/IDS-ATTACKS-v1.json'
CONDITIONS = ('HOMO', 'HS', 'HM', 'HSM')
KINDS = ('label_random', 'label_targeted', 'label_toward_benign', 'sign_flip', 'gaussian', 'boosted_target',
         'label_httpflood', 'boosted_httpflood')
TARGETED = ('label_targeted', 'label_toward_benign', 'boosted_target', 'label_httpflood', 'boosted_httpflood')
IMPLEMENTED = ('FedAvg', 'HeteroFL', 'FedRolex')
TIER = ('ClusterFedAvg', 'FedDF', 'DCFL-S4', 'DCFL-V0')
# Homogeneous FedAvg references: every client trains the full model of one capacity.
HOMOGENEOUS = {'FedAvg': ('large', 1), 'FedAvg-Medium': ('medium', 2), 'FedAvg-Small': ('small', 4)}
CAPACITIES = ('small', 'medium', 'large')
NOT_STATE = {'record', 'cpu', 'gpu'}


def fail(text):
    raise ValueError(text)


def load_registration(path=REGISTRATION):
    reg = json.loads(Path(path).read_text(encoding='utf-8'))
    if reg.get('id') != 'IDS-ATTACKS-v1' or reg.get('domain') != 'ids':
        fail('Not the IDS attack registration')
    if set(reg['confirmatory_seeds']) & set(reg['pilot_seeds']):
        fail('Pilot seeds must never overlap the confirmatory seeds')
    if reg['rounds'] != 256 or reg['poison_round_index_window'] != [0, 96] or reg['label_flip_fraction'] != 1.0:
        fail('Registration changed from the frozen design')
    if len(reg['inputs']) != 5:
        fail('Expected five pinned input files')
    return reg


def parse_cell(cell):
    """'clean', 'label_random-30', 'label_targeted-30', 'label_toward_benign-30', 'sign_flip-30' or 'gaussian-30-m0.25'."""
    if cell == 'clean':
        return None, None, None
    cell, arm = placement.split(cell)
    if arm and cell not in {placement.split(c)[0] for c in placement.load()['cells']['ids']}:
        fail('Unknown placement cell: ' + cell)
    match = re.fullmatch(r'(label_random|label_targeted|label_toward_benign|sign_flip|boosted_target|label_httpflood|boosted_httpflood)-(10|20|30)|gaussian-(10|20|30)(?:-m(0\.25|0\.5|1\.0|4|8|16|32|64))?', cell)
    if not match:
        fail('Unknown cell: ' + cell)
    if match.group(1):
        return match.group(1), int(match.group(2)), None
    return 'gaussian', int(match.group(3)), None if match.group(4) is None else float(match.group(4))


def check_allowed(reg, seed, cell, condition, method):
    kind, percent, multiplier = parse_cell(cell)
    pilot, confirmatory = seed in reg['pilot_seeds'], seed in (*reg['confirmatory_seeds'], *repeat_seeds.SEEDS)
    if not (pilot or confirmatory):
        fail('Seed is neither a pilot nor a confirmatory seed')
    if condition not in CONDITIONS:
        fail('Unknown condition')
    allowed = {'HOMO': tuple(HOMOGENEOUS), 'HS': tuple(HOMOGENEOUS), 'HM': IMPLEMENTED[1:] + TIER, 'HSM': IMPLEMENTED[1:] + TIER}[condition]
    if method not in allowed:
        fail(f'{condition} supports {allowed} here')
    if kind is None:
        return kind, percent, multiplier
    if confirmatory and not reg['confirmatory_execution_authorised']:
        fail('Attacked confirmatory runs are not authorised yet')
    if kind == 'gaussian':
        gauss = reg['attacks']['gaussian']
        if multiplier is not None:
            if not pilot or multiplier not in gauss['pilot_multipliers']:
                fail('Only pilot seeds may use pilot multipliers; the study cell carries no suffix')
        elif gauss['sigma_multiplier'] is None:
            fail('The Gaussian multiplier is unregistered')
    return kind, percent, multiplier


def case_name(dataset, seed, condition, method, cell):
    return f'IDS-ATK-{dataset}-{seed}-{condition}-{method}-{cell}'


def strata_from_widths(widths):
    widths = np.asarray(widths)
    levels = sorted(set(widths.tolist()))
    if len(levels) != 3 or any(int((widths == w).sum()) != 10 for w in levels):
        fail('Expected three tiers of ten clients')
    return np.searchsorted(levels, widths).astype(int)


def sigma_for(reg, dataset, multiplier, width):
    """Absolute sigma for a client of this width: multiplier x the HOMO clean reference of that width."""
    gauss = reg['attacks']['gaussian']
    table = gauss['reference']['by_dataset_and_width'][dataset]
    if str(int(width)) not in table:
        fail(f'No registered Gaussian reference for {dataset} width {width}')
    chosen = gauss['sigma_multiplier'] if multiplier is None else multiplier
    if chosen is None:
        fail('No Gaussian multiplier')
    return float(chosen * table[str(int(width))])


class WidthGaussian:
    """One fixed-sigma UnifiedAttack per width; each client is attacked with the sigma of its own width.

    Members and the underlying standard-normal draws depend only on seed, round and client, so they are the
    same for every width; only sigma differs.
    """

    def __init__(self, attacks, widths):
        self.attacks, self.widths = attacks, [int(w) for w in widths]
        first = next(iter(attacks.values()))
        self.members, self.first = first.members, first
        if any(list(a.members) != list(self.members) for a in attacks.values()):
            fail('Attacked clients differ between widths')

    def active(self, index):
        return self.first.active(index)

    def training_labels(self, original, index):
        return original

    def submission(self, base, local, client, index):
        return self.attacks[self.widths[client]].submission(base, local, client, index)

    def manifest(self):
        return dict(kind='gaussian_per_width', members=list(self.members), widths=self.widths,
                    sigma_by_width={str(w): a.spec.sigma for w, a in self.attacks.items()},
                    by_width={str(w): a.manifest() for w, a in self.attacks.items()})


def direction_for(reg, dataset, kind):
    return reg['attacks'][kind]['directions'].get(dataset)


def build_attack(reg, dataset, seed, cell, widths, ids, labels, names, trained_widths=None):
    """``widths`` gives the matching strata; ``trained_widths`` the widths actually trained (default: the same)."""
    kind, percent, multiplier = parse_cell(cell)
    if kind is None:
        return None
    window = tuple(reg['poison_round_index_window'])
    fields = {}
    owner = None
    if kind.startswith('label') or kind in TARGETED:
        owner = np.full(len(labels), -1, dtype='<i4')
        for i, rows in enumerate(ids):
            owner[rows] = i
        fields = dict(n_classes=len(names), fraction=reg['label_flip_fraction'])
        if kind in TARGETED:
            d = direction_for(reg, dataset, kind)
            if names[d['source_id']] != d['source_name'] or names[d['target_id']] != d['target_name']:
                fail('Registered class direction does not match the dataset vocabulary')
            fields.update(source=d['source_id'], target=d['target_id'])
    elif kind == 'gaussian':
        trained = widths if trained_widths is None else trained_widths
        strata = strata_from_widths(widths)
        return WidthGaussian({w: UnifiedAttack(study_spec('gaussian', percent, window,
                                                          sigma=sigma_for(reg, dataset, multiplier, w)), strata, seed)
                              for w in sorted({int(w) for w in trained})}, trained)
    spec = study_spec('label_targeted' if kind in TARGETED else kind, percent, window, **fields)
    attack = UnifiedAttack(spec, strata_from_widths(widths), seed, owner=owner,
                           labels=np.asarray(labels) if owner is not None else None)
    arm = placement.split(cell)[1]
    if arm:
        if owner is None:
            owner = np.full(len(labels), -1, dtype='<i4')
            for i, rows in enumerate(ids):
                owner[rows] = i
        wanted = placement.class_of(dataset, kind)
        if list(names).count(wanted) != 1:
            fail('Placement class is not in the dataset vocabulary')
        return placement.apply_ids(attack, owner, labels, list(names).index(wanted), arm)
    return Boosted(attack) if kind.startswith('boosted_') else attack


def delta_l2(local, base):
    return float(np.sqrt(sum(np.square(local[k].astype(float) - base[k]).sum() for k in local)))


class AttackHook:
    """Wraps a round planner: swaps training labels and corrupts submissions while the window is open."""

    def __init__(self, attack, y_clean, y_work, folder):
        self.attack, self.y_clean, self.y_work, self.folder = attack, y_clean, y_work, Path(folder)

    def wrap(self, planner):
        def prepare(state, r, widths):
            groups, bases, aggregate = planner(state, r, widths)
            index = r - 1
            self.y_work[:] = self.attack.training_labels(self.y_clean, index)

            def submit(rows, ids):
                out, stats = [], []
                for i, before, after, local, t in rows:
                    sent = self.attack.submission(bases[widths[i]], local, i, index)
                    if sent is not local:
                        base = bases[widths[i]]
                        stats.append(dict(client=i, honest_l2=delta_l2(local, base), sent_l2=delta_l2(sent, base)))
                    out.append((i, before, after, sent, t))
                self.write(r, stats)
                return aggregate(out, ids)
            return groups, bases, submit
        return prepare

    def write(self, r, stats):
        path = self.folder / f'attack-r{r:03}.json'
        tmp = path.with_suffix('.part')
        tmp.write_text(json.dumps(dict(round=r, active=self.attack.active(r - 1), submissions=stats),
                                  sort_keys=True), encoding='utf8')
        os.replace(tmp, path)


def train_arguments(attack, planner, y_clean, folder):
    """Arguments that differ from the clean call. No attack: nothing differs."""
    if attack is None:
        return y_clean, ({} if planner is None else dict(planner=planner)), None
    from clean_matrix import round_plan
    y_work = np.array(y_clean, copy=True)
    hook = AttackHook(attack, y_clean, y_work, folder)
    return y_work, dict(planner=hook.wrap(planner or round_plan)), hook


def compare_with_archive(archive, key, folder, rounds, prefix='training/'):
    """Per-round agreement of a fresh trajectory with an archived clean one (reporting only)."""
    rows = []
    with ZipFile(archive) as z:
        for r in rounds:
            name = f'{prefix}{key}/round-{r:03}.npz'
            mine = Path(folder) / f'round-{r:03}.npz'
            if name not in z.namelist() or not mine.exists():
                rows.append(dict(round=r, status='missing'))
                continue
            with np.load(io.BytesIO(z.read(name)), allow_pickle=False) as a, np.load(mine, allow_pickle=False) as b:
                keys = sorted(set(a.files) - NOT_STATE)
                if keys != sorted(set(b.files) - NOT_STATE):
                    rows.append(dict(round=r, status='different tensors'))
                    continue
                worst = max([float(np.max(np.abs(a[k].astype(float) - b[k].astype(float)))) if a[k].size else 0.0
                             for k in keys] or [0.0])
                ra, rb = json.loads(str(a['record'])), json.loads(str(b['record']))
                rows.append(dict(round=r, status='compared', max_abs_weight_difference=worst,
                                 identical=all(a[k].tobytes() == b[k].tobytes() for k in keys),
                                 macro_f1_difference=float(rb['macro_f1'] - ra['macro_f1'])))
    return rows


def delivered_metrics(method, folder, history, model, widths, measure, planner):
    """Development metrics of every model that clients receive, per round and capacity.

    FedAvg records its shared model and the tier methods record three models. HeteroFL and FedRolex record only
    the parent, so their Small, Medium and Large submodels are extracted again from each checkpoint exactly as
    the next round would dispatch them (the convention of evidence.replay).
    """
    rows = []
    for record in history:
        r = record['round']
        if method in HOMOGENEOUS:
            found = {HOMOGENEOUS[method][0]: record}
        elif method in TIER:
            found = record['tiers']
        else:
            with np.load(Path(folder) / f'round-{r:03}.npz', allow_pickle=False) as z:
                parent = {k: z[k] for k in z.files if k.endswith(('.weight', '.bias'))}
            bases = planner(parent, r + 1, widths)[1]
            found = {c: measure(model, bases[w]) for c, w in zip(CAPACITIES, sorted(bases), strict=True)}
            if method == 'HeteroFL' and not np.array_equal(found['large']['confusion'], record['confusion']):
                fail(f'Round {r}: the Large submodel does not reproduce the recorded parent')
        for capacity, m in found.items():
            rows.append(dict(round=r, capacity=capacity, **{k: m.get(k) for k in (
                'loss', 'accuracy', 'macro_f1', 'weighted_f1', 'macro_precision', 'macro_recall', 'mcc')},
                confusion=np.asarray(m['confusion']).tolist()))
    return rows


def class_rates(matrix, direction, benign):
    cm = np.asarray(matrix, dtype=float)
    attacks = np.arange(len(cm)) != benign
    rate = lambda n, d: float(n / d) if d else None  # no true rows: undefined, never zero
    out = dict(evasion=rate(cm[attacks, benign].sum(), cm[attacks].sum()),
               false_alarm=rate(cm[benign, attacks].sum(), cm[benign].sum()))
    if direction is not None:
        total = cm[direction['source_id']].sum()
        out.update(source_recall=rate(cm[direction['source_id'], direction['source_id']], total),
                   source_to_target=rate(cm[direction['source_id'], direction['target_id']], total))
    return out


def round_rows(delivered, direction, benign):
    """One row per round: the equal-weight mean over delivered capacities, then each capacity."""
    rows = {}
    for d in delivered:
        values = dict({k: d[k] for k in ('macro_f1', 'accuracy', 'loss')},
                      **class_rates(d['confusion'], direction, benign))
        rows.setdefault(d['round'], {})[d['capacity']] = values
    out = []
    for r, by in rows.items():
        mean = lambda values: None if None in values else float(np.mean(values))
        item = dict(round=r, **{k: mean([v[k] for v in by.values()]) for k in next(iter(by.values()))})
        for c in CAPACITIES:
            if c in by:
                item.update({f'{c}_{k}': v for k, v in by[c].items()})
        out.append(item)
    return out


def seal(folder, run):
    files = {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(folder.rglob('*')) if p.is_file() and p.suffix not in ('.part', '.partial')}
    # Never with_suffix here: a name such as ...-m0.25 would lose its '.25'.
    dest = folder.with_name(folder.name + '.zip')
    if dest.exists():
        fail('Archive already exists')
    tmp = folder.with_name(folder.name + '.partial')
    with ZipFile(tmp, 'w', ZIP_DEFLATED, compresslevel=1) as z:
        for name in files:
            z.write(folder / name, name)
        z.writestr('SHA256.json', json.dumps(files, sort_keys=True))
    with ZipFile(tmp) as z:
        for name, digest in files.items():
            if hashlib.sha256(z.read(name)).hexdigest() != digest:
                fail('Bad archive member ' + name)
    digest = hashlib.sha256(tmp.read_bytes()).hexdigest()
    os.replace(tmp, dest)
    Path(str(dest) + '.sha256').write_text(digest + '\n')
    results = folder.with_name(folder.name + '-results.zip')
    tmp = results.with_suffix('.partial')
    with ZipFile(tmp, 'w', ZIP_DEFLATED, compresslevel=6) as z:
        for name in files:
            if not re.fullmatch(r'round-\d+\.npz', name):
                z.write(folder / name, name)
        z.writestr('FULL-ARCHIVE.json', json.dumps(dict(name=dest.name, sha256=digest, files=files), sort_keys=True))
    os.replace(tmp, results)
    Path(str(results) + '.sha256').write_text(hashlib.sha256(results.read_bytes()).hexdigest() + '\n')
    print('PASS', run, len(files), 'files', dest, digest, flush=True)


def run_case(args, reg):
    import torch
    import client_homo as h
    import ids_matrix as m
    import clean_matrix as cm
    from client_homo import opt
    from homo_clean import save, encode

    root, out = Path(args.root).resolve(), Path(args.out).resolve()
    name = case_name(args.dataset, args.seed, args.condition, args.method, args.cell)
    if out.name != name:
        fail('Output folder must be named ' + name)
    if reg['inputs'] != h.PINS:
        fail('Registered inputs differ from the clean pipeline pins')
    kind, percent, multiplier = check_allowed(reg, args.seed, args.cell, args.condition, args.method)
    opt.configure_device('cuda')
    h.verify(root)
    env = dict(device='cuda', host=platform.node(), python=platform.python_version(), numpy=np.__version__,
               torch=str(torch.__version__), fedagghub=m.fedagghub.__version__,
               gpu=torch.cuda.get_device_name(0), rounds=args.rounds, inputs=h.PINS,
               commit=subprocess.check_output(['git', '-C', str(Path(__file__).parent), 'rev-parse', 'HEAD'],
                                              text=True).strip())
    with ExitStackZips(root) as zips:
        data = h.dataset(zips, args.dataset)
        inputs = None
        if args.method in TIER:
            import ids_tier_attacked as tier
            inputs = tier.load_library().server_inputs(zips, args.dataset, args.method)
    execute(args, reg, data, inputs, env, out)


def execute(args, reg, data, inputs, env, out):
    import torch
    import ids_matrix as m
    import clean_matrix as cm
    from homo_clean import save, encode
    d, seed, condition, method = args.dataset, args.seed, args.condition, args.method
    name = out.name
    model, state, ids, widths, mark, audit = m.setup(data, d, seed, 'HSM' if condition == 'HSM' else
                                                     'HS' if condition == 'HS' else 'HM', env, None)
    strata = widths
    key = {'HOMO': f'{d}-{seed}-IID-{m.POLICY[d]}', 'HS': f'{d}-{seed}-HS-{m.POLICY[d]}'}.get(
        condition, f'{d}-{seed}-{condition}-{method}')
    smaller = method in HOMOGENEOUS and method != 'FedAvg'
    if smaller:
        key = f"{d}-{seed}-{condition}-{method}"
    if args.archive and seed in reg['archived_clean_seeds'] and not smaller:
        with ZipFile(args.archive) as z:
            ref = json.loads(z.read(f'training/{key}/manifest.json'))
        for field in ('allocation', 'initial', 'settings', 'manifest', 'classes', 'architecture', 'policy', 'seed'):
            if ref[field] != mark[field]:
                fail(f'{key} differs from the clean archive in {field}')
        print('Setup agrees with the archive on', key, flush=True)
    planner = None
    if condition in ('HOMO', 'HS'):
        if smaller:
            # The E6.0-K rule: slice the matched full initialisation once, then train that model everywhere.
            from e60k import fedavg
            full, divisor = model.hidden[0], HOMOGENEOUS[method][1]
            state = m.planner('HeteroFL')(state, 1, widths)[1][full // divisor]
            model.hidden = tuple(v // divisor for v in model.hidden)
            planner = fedavg
            mark.update(parent_initial=mark['initial'], hidden=list(model.hidden),
                        initial=hashlib.sha256(b''.join(v.tobytes() for v in state.values())).hexdigest())
        widths = [model.hidden[0]] * 30
        mark.update(widths=widths, capacity=HOMOGENEOUS[method][0])
        if condition == 'HS':
            audit.pop('tier_counts', None)
    elif method not in TIER:
        planner = m.planner(method)
    attack = build_attack(reg, d, seed, args.cell, strata, ids, data[1], data[5],
                          trained_widths=widths)
    cell_kind = parse_cell(args.cell)[0]
    direction = direction_for(reg, d, cell_kind) if cell_kind in TARGETED else reg['attacks']['label_targeted']['directions'].get(d)
    if args.preflight and method in TIER:
        print('PREFLIGHT OK', name, 'members', None if attack is None else list(attack.members), 'tier method', flush=True)
        return
    if args.preflight:
        plan = (planner or cm.round_plan)(state, 1, widths)
        print('PREFLIGHT OK', name, 'members', None if attack is None else list(attack.members),
              'groups', sorted(plan[0]), flush=True)
        return
    mark.update(condition=condition, method=method, cell=args.cell, registration=reg['id'],
                attack=None if attack is None else attack.manifest())
    mark.pop('reference', None)
    mark.pop('reference_f1', None)
    path = out / 'manifest.json'
    if path.exists() and json.loads(path.read_text()) != json.loads(encode(mark)):
        # An unfinished run of another revision or setting is never continued. It is kept and a fresh one starts.
        aside = out.with_name(f'{out.name}.superseded-{datetime.now():%Y%m%d-%H%M%S-%f}')
        os.replace(out, aside)
        print('Unfinished run from another revision kept as', aside.name, flush=True)
    out.mkdir(exist_ok=True)
    if not path.exists():
        save(path, mark)
    save(out / 'allocation.json', audit)
    if method in TIER:
        import ids_tier_attacked as tier
        lib = tier.load_library()
        history = tier.train_tier(lib, out, model, state, ids, data[1], seed, widths, mark, method,
                                  inputs, attack, data[5], args.rounds, out.parent)
    else:
        q = out / 'qualification.json'
        if not q.exists():
            result = (cm.qualify(model, state, ids, data[1], seed, widths) if planner is None else
                      m.qualify(model, state, ids, data[1], seed, widths, planner))
            save(q, result)
        replay = json.loads(q.read_text())['replay']
        context = hashlib.sha256(encode([mark, replay]).encode()).hexdigest()
        y, kwargs, _ = train_arguments(attack, planner, data[1], out)
        history = cm.train(out, model, state, ids, y, seed, widths, replay, context, args.rounds, **kwargs)
    if len(history) != args.rounds + 1:
        fail('Incomplete trajectory')
    truth = torch.tensor(model.labels, device=model.device)
    delivered = delivered_metrics(method, out, history, model, widths,
                                  lambda net, weights: m.measure(net.restore(weights), net.dev, truth, net.k), planner)
    with gzip.open(out / 'delivered.jsonl.gz', 'wt', encoding='utf-8') as f:
        for row in delivered:
            f.write(json.dumps(row, sort_keys=True) + '\n')
    benign = reg['attacks']['label_toward_benign']['directions'][d]['target_id']
    if data[5][benign] != reg['attacks']['label_toward_benign']['directions'][d]['target_name']:
        fail('Registered benign class does not match the dataset vocabulary')
    rows = round_rows(delivered, direction, benign)
    with (out / 'rounds.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    if args.archive and seed in reg['archived_clean_seeds'] and args.cell == 'clean' and not smaller:
        probe = [r for r in (0, 1, 2, 3, 10, 32, 96, 128, 192, 256) if r <= args.rounds]
        comparison = compare_with_archive(args.archive, key, out, probe)
        save(out / 'archive-comparison.json', comparison)
        for row in comparison:
            print('ARCHIVE COMPARISON', json.dumps(row, sort_keys=True), flush=True)
    save(out / 'run.json', dict(env=env, case=name, registration=reg['id'], cell=args.cell, key=key))
    seal(out, name)


class ExitStackZips:
    """Open the four pinned input ZIPs in the order the clean pipeline expects."""

    def __init__(self, root):
        self.root = root

    def __enter__(self):
        import client_homo as h
        self.zips = [ZipFile(self.root / n) for n in h.PINS if n.endswith('.zip')]
        return self.zips

    def __exit__(self, *exc):
        for z in self.zips:
            z.close()


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--dataset', required=True, choices=('5g-nidd', 'ton-iot'))
    p.add_argument('--seed', required=True, type=int)
    p.add_argument('--condition', required=True, choices=CONDITIONS)
    p.add_argument('--method', required=True)
    p.add_argument('--cell', required=True)
    p.add_argument('--rounds', type=int, default=256)
    p.add_argument('--archive', type=Path)
    p.add_argument('--preflight', action='store_true')
    args = p.parse_args(argv)
    reg = load_registration()
    if args.rounds != reg['rounds'] and not args.preflight:
        fail('Rounds are frozen at ' + str(reg['rounds']))
    check_allowed(reg, args.seed, args.cell, args.condition, args.method)
    run_case(args, reg)


if __name__ == '__main__':
    main()
