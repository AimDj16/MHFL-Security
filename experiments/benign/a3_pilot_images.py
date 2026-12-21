"""Image A3 sigma pilot on qualification seeds 17 and 29. One trajectory per run.

Cells are the clean pair and the three sigma multipliers (HOMO, FedAvg, width 8, 30% of
clients). Seeds 42 and 211 are refused. Attacked cells refuse to start until the clean
reference for the dataset is registered in IMG-A3-PILOT-v1.json. Reuses the frozen 192-round
worker and the existing fixed-sigma image A3; nothing in them is edited.
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import tempfile
from pathlib import Path

REGISTRY = Path(__file__).resolve().parents[2]/'configs/studies/images/IMG-A3-PILOT-v1.json'
FED_PIN = '6e49f2cc529520fed37ecca4af634550af3148ca'
SEEDS = (17, 29)
CELLS = ('clean', 'm0.25', 'm0.5', 'm1.0')


def load_registration(path=REGISTRY):
    reg = json.loads(Path(path).read_text(encoding='utf8'))
    expected = dict(id='IMG-A3-PILOT-v1', domain='images', seeds=list(SEEDS), mode='HOMO',
                    method='FedAvg', width=8, compromised_client_percent=30, rounds=192,
                    cells=list(CELLS), multipliers=[0.25, 0.5, 1.0],
                    datasets=['cifar10', 'fashion-mnist'])
    if any(reg.get(k) != v for k, v in expected.items()):
        raise ValueError('Registration does not match the frozen pilot design')
    if set(reg['seeds']) & {42, 211} or set(reg['confirmatory_seeds_never_used']) != {42, 211}:
        raise ValueError('Confirmatory seeds must never enter the pilot')
    return reg


def case_name(dataset, seed, cell):
    suffix = 'clean' if cell == 'clean' else f'A3-30-{cell}'
    return f'{dataset}-{seed}-HOMO-FedAvg-w8-{suffix}'


def sigma_for(reg, dataset, cell):
    """Absolute sigma for an attacked cell, or None for the clean cell."""
    if cell not in CELLS:
        raise ValueError('Unknown cell: '+str(cell))
    if cell == 'clean':
        return None
    reference = reg['reference_by_dataset'].get(dataset)
    if reference is None or not reg.get('reference_rule') or not reg.get('reference_window'):
        raise ValueError('Sigma reference for '+dataset+' is not registered yet')
    if not isinstance(reference, (int, float)) or isinstance(reference, bool) or not reference > 0:
        raise ValueError('Invalid sigma reference')
    from unified_attacks import calibrate_sigma
    return calibrate_sigma([float(reference)], float(cell[1:]))


def working_output(out, preflight):
    """Folder the data preparation may write into. The data preparation writes its partition
    manifest into the output folder, so it must exist first. A preflight uses a throwaway folder."""
    if preflight:
        return Path(tempfile.mkdtemp(prefix='a3pilot-preflight-')), True
    Path(out).mkdir(exist_ok=True)
    return Path(out), False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo', 'root', 'out'):
        parser.add_argument('--'+name, required=True, type=Path)
    parser.add_argument('--dataset', required=True, choices=('cifar10', 'fashion-mnist'))
    parser.add_argument('--seed', required=True, type=int)
    parser.add_argument('--cell', required=True, choices=CELLS)
    parser.add_argument('--preflight', action='store_true',
                        help='Prepare data and the attack assignment, print them and stop. No training.')
    args = parser.parse_args()
    if args.seed not in SEEDS:
        parser.error('Pilot seeds are 17 and 29 only')
    reg = load_registration()
    try:
        sigma = sigma_for(reg, args.dataset, args.cell)
    except ValueError as error:
        parser.error(str(error))
    name = case_name(args.dataset, args.seed, args.cell)
    if args.out.name != 'A3-PILOT-IMG-'+name:
        parser.error('Output directory must be A3-PILOT-IMG-'+name)

    import torch
    import fedagghub
    import image_fl as f
    import image_e60a
    import night192 as night
    from image_attacks import ImageAttack
    from image_e60a import immutable, prepare

    if f.git(args.repo, 'rev-parse', 'HEAD') != f.DH:
        parser.error('Wrong DataHub revision')
    if os.environ.get('A1_FED_PIN') != FED_PIN:
        parser.error('Use the launcher with the pinned image FedAggHub revision')
    if torch.cuda.device_count() != 1:
        parser.error('Expected one CUDA GPU')
    if shutil.disk_usage(args.out.parent).free < 6*1024**3:
        parser.error('Need at least 6 GiB free for new results')
    folder, doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    here = Path(__file__).resolve().parents[2]
    if f.git(here, 'status', '--porcelain', '--untracked-files=no'):
        parser.error('Use a clean MHFL-Security checkout')
    image_e60a.SEEDS = SEEDS  # partition and initialisation for the qualification seeds
    final_out = args.out
    args.out, scratch = working_output(args.out, args.preflight)
    registration_sha256 = hashlib.sha256(REGISTRY.read_bytes()).hexdigest()
    host = platform.node().upper()
    env = dict(registration=reg['id'], registration_sha256=registration_sha256, hostname=host,
               dataset=args.dataset, seed=args.seed, cell=args.cell, sigma=sigma, width=8,
               mode='HOMO', method='FedAvg', rounds=192, seeds=[args.seed], clients=30,
               batch=64, epochs=2, percent=30, split_seed=6001, split=[90, 5, 5],
               datahub=f.DH, handoff=f.LOCK, torch=str(torch.__version__),
               fedagghub=fedagghub.__version__, fedagghub_commit=FED_PIN,
               gpu=torch.cuda.get_device_name(0), commit=f.git(here, 'rev-parse', 'HEAD'),
               pilot=True, reserved_test_accessed=False)
    cpu, marks = prepare(args, folder, doc, args.dataset, None)
    mark, widths, groups = night.ownership(args.dataset, args.seed, 'HOMO', cpu[1], marks[args.seed], 8)
    attack = None if sigma is None else ImageAttack(
        dict(kind='A3', percent=30, sigma=sigma, mode='additive'),
        mark['owner'], mark['matching_strata'], cpu[1], args.seed)
    if args.preflight:
        print('PREFLIGHT OK', name, 'clients', len(widths), 'sigma', sigma,
              'members', None if attack is None else list(attack.members), flush=True)
        shutil.rmtree(args.out)
        return
    target = args.out.with_suffix('.zip')
    immutable(args.out/'run.json', env)
    if target.exists():
        if not (args.out/'complete.json').exists():
            raise ValueError('Archive exists without complete source')
        night.archive(args.out, target)
        return
    immutable(args.out/'development.json', dict(labels=cpu[3], flags=cpu[4]))
    data = tuple(torch.tensor(a, device='cuda') for a in cpu[:3])+cpu[3:]
    summaries, metrics, classes = [], [], []
    path = args.out/name
    history = night.trajectory(path, args.seed, data, mark, widths, groups, env, attack=attack)
    night.summarise(path, history, cpu[3], cpu[4], groups,
                    dict(dataset=args.dataset, seed=args.seed, mode='HOMO', method='FedAvg',
                         representative='clean' if attack is None else 'A3', percent=30, cell=args.cell),
                    summaries, metrics, classes)
    if len(list(args.out.glob('*/round-*.npz'))) != 193:
        raise ValueError('Incomplete pilot trajectory')
    for key, rows in (('summary', summaries), ('metrics', metrics), ('per_class', classes)):
        f.write(args.out/(key+'.csv'), rows)
    immutable(args.out/'complete.json', dict(cases=[name], rounds=192, checkpoints=193,
              registration_sha256=registration_sha256))
    night.archive(args.out, target)


if __name__ == '__main__':
    main()
