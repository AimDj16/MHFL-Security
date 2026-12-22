"""Image attack-strength pilot (IMG-PILOT-v2): one PC's list of trajectories, resumable.

  image_pilot.py queue --pc PC17 --repo HUB --root DATA --work FOLDER [--cloud C] [--backup B]
  image_pilot.py one   --dataset cifar10 --seed 17 --cell sign_flip --repo HUB --root DATA --out FOLDER

Reuses the frozen 192-round worker and data preparation. Pilot seeds only.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from image_attacks import ImageAttack

REGISTRY = Path(__file__).resolve().parents[2] / 'configs/studies/images/IMG-PILOT-v2.json'
FED_PIN = '6e49f2cc529520fed37ecca4af634550af3148ca'
WIDTH, PERCENT = 8, 30


class SignFlip(ImageAttack):
    """Same members as A1 to A3. Submits base - (local - base) while the window is open.

    The frozen worker replaces submissions only for kind A3, so this is built as one; the manifest says sign_flip.
    """

    def __init__(self, percent, owner, strata, labels, seed):
        super().__init__(dict(kind='A3', percent=percent, sigma=1.0, mode='additive'), owner, strata, labels, seed)
        self.config = dict(kind='sign_flip', percent=percent)

    def submission(self, base, local, client, round_index):
        if client not in self.members or round_index >= 96:
            return local
        if round_index < 0 or set(base) != set(local):
            raise ValueError('Invalid contribution')
        out = {}
        for k in sorted(local):
            a, b = np.asarray(local[k]), np.asarray(base[k])
            if a.shape != b.shape or not np.issubdtype(a.dtype, np.floating):
                raise ValueError('Invalid contribution tensor')
            out[k] = (b - (a - b)).astype(a.dtype)
            if not np.isfinite(out[k]).all():
                raise ValueError('Nonfinite contribution')
        return out


def load_registration(path=REGISTRY):
    reg = json.loads(Path(path).read_text(encoding='utf8'))
    if reg['id'] != 'IMG-PILOT-v2' or reg['seeds'] != [17, 29] or set(reg['seeds']) & set(reg['confirmatory_seeds_never_used']):
        raise ValueError('Registration does not match the pilot design')
    return reg


def build(reg, dataset, seed, cell, owner, strata, labels, classes):
    if cell == 'clean':
        return None
    if cell == 'sign_flip':
        return SignFlip(PERCENT, owner, strata, labels, seed)
    if cell == 'label_random':
        config = dict(kind='A1', percent=PERCENT, fraction=1.0)
    elif cell == 'label_targeted':
        e = reg['events'][dataset]
        if classes[e['source']] != e['source_name'] or classes[e['target']] != e['target_name']:
            raise ValueError('Registered event does not match the class names')
        config = dict(kind='A2', percent=PERCENT, fraction=1.0, source=e['source'], target=e['target'])
    else:
        m = re.fullmatch(r'gaussian-m(1|4|16|64)', cell)
        if not m:
            raise ValueError('Unknown cell: ' + cell)
        config = dict(kind='A3', percent=PERCENT, mode='additive',
                      sigma=int(m[1]) * reg['sigma_reference_width_8'][dataset])
    return ImageAttack(config, owner, strata, labels, seed)


def name_of(dataset, seed, cell):
    return f'IMG-PILOT-{dataset}-{seed}-HOMO-FedAvg-w{WIDTH}-{cell}'


def round_rows(history, event):
    rows = []
    for h in history:
        m = h['models'][str(WIDTH)]['primary'] if str(WIDTH) in h['models'] else h['models'][WIDTH]['primary']
        cm = np.asarray(m['confusion'], float)
        s, t = event['source'], event['target']
        rows.append(dict(round=h['round'], macro_f1=m['macro_f1'], accuracy=m['accuracy'],
                         source_recall=cm[s, s] / cm[s].sum(), source_to_target=cm[s, t] / cm[s].sum()))
    return rows


def one(args):
    import torch
    import fedagghub
    import image_e60a
    import image_fl as f
    import night192 as night
    reg = load_registration()
    name = name_of(args.dataset, args.seed, args.cell)
    if args.seed not in reg['seeds'] or args.out.name != name:
        raise SystemExit('Pilot seeds only, and the output folder must be ' + name)
    if f.git(args.repo, 'rev-parse', 'HEAD') != f.DH or os.environ.get('A1_FED_PIN') != FED_PIN:
        raise SystemExit('Wrong DataHub or FedAggHub revision')
    if torch.cuda.device_count() != 1:
        raise SystemExit('Expected one CUDA GPU')
    folder, doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    image_e60a.SEEDS = tuple(reg['seeds'])
    args.out.mkdir(exist_ok=True)
    env = dict(registration=reg['id'], dataset=args.dataset, seed=args.seed, cell=args.cell, width=WIDTH, mode='HOMO',
               method='FedAvg', rounds=192, seeds=[args.seed], clients=30, batch=64, epochs=2, percent=PERCENT,
               split_seed=6001, split=[90, 5, 5], datahub=f.DH, handoff=f.LOCK, torch=str(torch.__version__),
               fedagghub=fedagghub.__version__, fedagghub_commit=FED_PIN, gpu=torch.cuda.get_device_name(0),
               pilot=True, reserved_test_accessed=False)
    cpu, marks = image_e60a.prepare(args, folder, doc, args.dataset, None)
    classes = json.loads((args.out / f'{args.dataset}-adapter.json').read_text())['classes']
    mark, widths, groups = night.ownership(args.dataset, args.seed, 'HOMO', cpu[1], marks[args.seed], WIDTH)
    attack = build(reg, args.dataset, args.seed, args.cell, mark['owner'], mark['matching_strata'], cpu[1], classes)
    data = tuple(torch.tensor(a, device='cuda') for a in cpu[:3]) + cpu[3:]
    history = night.trajectory(args.out / 'run', args.seed, data, mark, widths, groups, env, attack=attack)
    summaries, metrics, classes_rows = [], [], []
    night.summarise(args.out / 'run', history, cpu[3], cpu[4], groups, dict(dataset=args.dataset, seed=args.seed, cell=args.cell),
                    summaries, metrics, classes_rows)
    for key, rows in (('summary', summaries), ('metrics', metrics), ('per_class', classes_rows),
                      ('rounds', round_rows(history, reg['events'][args.dataset]))):
        with (args.out / f'{key}.csv').open('w', newline='') as h:
            w = csv.DictWriter(h, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    image_e60a.immutable(args.out / 'run.json', env)
    seal(args.out)
    print('PASS', name, flush=True)


def seal(folder):
    """Full archive, and a results-only one without checkpoints."""
    from ids_grid import sha
    for end, keep in (('.zip', lambda p: True), ('-results.zip', lambda p: p.suffix != '.npz')):
        target = folder.with_name(folder.name + end)
        part = folder.with_name(folder.name + end + '.partial')
        with ZipFile(part, 'w', ZIP_DEFLATED, compresslevel=1) as z:
            for p in sorted(folder.rglob('*')):
                if p.is_file() and p.suffix not in ('.partial', '.part') and keep(p):
                    z.write(p, p.relative_to(folder).as_posix())
        with ZipFile(part) as z:
            if z.testzip() is not None:
                raise ValueError('Bad archive')
        os.replace(part, target)
        Path(str(target) + '.sha256').write_text(sha(target) + '\n')


def queue(args, launch=None):
    from ids_grid import copy_checked, finished, stay_awake, write_status
    dataset, seed, cells = load_registration()['assignment'][args.pc]
    args.work.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.work).free < 15e9:
        raise SystemExit('Need at least 15 GB free')

    def launched(cell, out):
        log = out.with_name(out.name + '.log')
        with log.open('a', encoding='utf-8') as f:
            return subprocess.call([sys.executable, '-B', '-u', __file__, 'one', '--dataset', dataset, '--seed', str(seed),
                                    '--cell', cell, '--repo', str(args.repo), '--root', str(args.root), '--out', str(out)],
                                   stdout=f, stderr=subprocess.STDOUT, cwd=Path(__file__).parent), log
    launch = launch or launched
    failures, copies, minutes = {}, {}, {}
    names = {c: name_of(dataset, seed, c) for c in cells}
    state = lambda now: dict(share=args.pc, total=len(cells), finished=sum(finished(args.work, n) for n in names.values()),
                             current=now, failures=failures, copy_problems=copies, minutes=minutes, locked=0)
    print(f'{args.pc}: {dataset} seed {seed}: ' + ', '.join(cells), flush=True)
    stay_awake(True)
    try:
        for attempt in (1, 2):
            for cell in cells:
                name, out = names[cell], args.work / names[cell]
                if attempt == 2 and name not in failures:
                    continue
                if not finished(args.work, name):
                    write_status(args.work, args.cloud, args.pc, state(name))
                    print(f'{datetime.now():%H:%M:%S} START {name}', flush=True)
                    tick = time.time()
                    code, log = launch(cell, out)
                    if code or not finished(args.work, name):
                        lines = log.read_text(encoding='utf-8', errors='replace').strip().splitlines() if log.exists() else []
                        failures[name] = lines[-1][:300] if lines else f'exit code {code}'
                        print(f'{datetime.now():%H:%M:%S} FAILED {name}: {failures[name]}', flush=True)
                        continue
                    failures.pop(name, None)
                    minutes[name] = round((time.time() - tick) / 60, 1)
                    print(f'{datetime.now():%H:%M:%S} DONE {name} {minutes[name]} min', flush=True)
                for end, base in (('.zip', args.backup), ('-results.zip', args.cloud)):
                    if base is not None:
                        try:
                            copy_checked(args.work / (name + end), Path(base) / f'{dataset}-{seed}')
                        except OSError as e:
                            copies[name] = [str(e)]
                            print('  COPY PROBLEM (run is safe here):', e, flush=True)
            if not failures:
                break
    finally:
        stay_awake(False)
        write_status(args.work, args.cloud, args.pc, state(None))
    print(f'{args.pc}: {len(cells) - len(failures)}/{len(cells)} finished', flush=True)
    return 1 if failures else 0


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=('queue', 'one'))
    p.add_argument('--pc')
    p.add_argument('--dataset', choices=('cifar10', 'fashion-mnist'))
    p.add_argument('--seed', type=int)
    p.add_argument('--cell')
    for n in ('repo', 'root', 'out', 'work', 'cloud', 'backup'):
        p.add_argument('--' + n, type=Path)
    args = p.parse_args(argv)
    return one(args) if args.action == 'one' else queue(args)


if __name__ == '__main__':
    sys.exit(main())
