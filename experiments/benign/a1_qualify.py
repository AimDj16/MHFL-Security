"""A1 image fraction qualification on trusted server validation, not development."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

FRACTIONS = (0.25, 0.5, 1.0)
SEEDS = (42, 211)
PERCENT = 20
ROUNDS = 32
WINDOW = 8


def select(rows):
    """Select the strongest paired screen with positive loss in both seeds."""
    expected = {(fraction, seed) for fraction in FRACTIONS for seed in SEEDS}
    actual = {(row['fraction'], row['seed']) for row in rows}
    if len(rows) != len(expected) or actual != expected:
        raise ValueError('Incomplete or duplicate A1 qualification cells')
    candidates = []
    for fraction in FRACTIONS:
        pair = [next(row for row in rows if row['fraction'] == fraction and row['seed'] == seed)
                for seed in SEEDS]
        gaps = [row['degradation_pp'] for row in pair]
        if not all(np.isfinite(gaps)):
            raise ValueError('Nonfinite A1 qualification gap')
        if min(gaps) > 0:
            candidates.append((float(np.mean(gaps)), fraction))
    if not candidates:
        return None
    # Exact ties favour the smaller intervention.
    return max(candidates, key=lambda item: (item[0], -item[1]))[1]


def mean_metrics(history):
    values = [row['models']['4']['primary'] for row in history[-WINDOW:]]
    return dict(macro_f1=float(np.mean([v['macro_f1'] for v in values])),
                accuracy=float(np.mean([v['accuracy'] for v in values])),
                class_f1=np.mean([v['per_class']['f1'] for v in values], axis=0).tolist())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo', 'root', 'out'):
        parser.add_argument('--'+name, required=True, type=Path)
    parser.add_argument('--dataset', required=True, choices=('cifar10', 'fashion-mnist'))
    parser.add_argument('--device', default='cuda', choices=('cpu', 'cuda'))
    args = parser.parse_args()

    import torch
    import image_fl as f
    import night192 as night
    from image_attacks import ImageAttack
    from image_e60a import immutable, prepare
    from e510_checks import images

    if args.device == 'cuda' and not torch.cuda.is_available():
        parser.error('CUDA device unavailable')
    if f.git(args.repo, 'rev-parse', 'HEAD') != f.DH:
        parser.error('DataHub revision does not match the qualified adapter')
    folder, doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(args.device == 'cuda')
    args.out.mkdir(parents=True, exist_ok=True)
    design = dict(id='A1-QUAL-v1', dataset=args.dataset, fractions=FRACTIONS,
                  percent=PERCENT, seeds=SEEDS, rounds=ROUNDS, window=WINDOW,
                  validation='server_validation', width=4, method='FedAvg',
                  datahub=f.DH, handoff=f.LOCK, reserved_test_accessed=False)
    immutable(args.out/'design.json', design)
    cpu, marks = prepare(args, folder, doc, args.dataset, None)
    manifest = f.read(args.out/(args.dataset+'-partition.json'))
    validation = np.asarray(manifest['roles']['server_validation']['positions'], dtype=np.int64)
    train, _, spec = f.dataset(folder, doc, args.root, args.dataset)
    raw = args.root/'processed'/args.dataset/spec['version']
    pixels, labels, source_ids = f.adapter.read(raw, 'train', len(train[1]), train[0].shape[1:])
    if not (np.array_equal(labels, train[1]) and np.array_equal(source_ids, train[2]) and
            np.array_equal(np.bincount(labels[validation], minlength=10),
                           manifest['roles']['server_validation']['counts']) and
            np.array_equal(source_ids[validation],
                           manifest['roles']['server_validation']['source_ids'])):
        raise ValueError('Validation source changed')
    val_x = images(f.adapter.transform(pixels[validation], manifest['normalisation']),
                   args.dataset, manifest['normalisation'])
    val_y = labels[validation]
    if len(val_y) != (2250 if args.dataset == 'cifar10' else 2700):
        raise ValueError('Unexpected server validation size')
    val_digest = hashlib.sha256(validation.astype('<i8').tobytes()).hexdigest()
    immutable(args.out/'validation.json', dict(positions_sha256=val_digest,
              class_counts=np.bincount(val_y, minlength=10).tolist(),
              input_sha256=hashlib.sha256(val_x.tobytes()).hexdigest()))
    data = (torch.as_tensor(cpu[0], device=args.device),
            torch.as_tensor(cpu[1], device=args.device),
            torch.as_tensor(val_x, device=args.device), val_y,
            np.zeros(len(val_y), dtype=bool))
    rows = []
    for seed in SEEDS:
        mark, widths, groups = night.ownership(args.dataset, seed, 'HOMO', cpu[1], marks[seed], 4)
        env = dict(design, seed=seed, validation_sha256=val_digest)
        clean = night.trajectory(args.out/f'{args.dataset}-{seed}-clean', seed, data,
                                 mark, widths, groups, env, ROUNDS)
        clean_metrics = mean_metrics(clean)
        for fraction in FRACTIONS:
            attack = ImageAttack(dict(kind='A1', percent=PERCENT, fraction=fraction),
                                 mark['owner'], mark['matching_strata'], cpu[1], seed)
            name = f'{args.dataset}-{seed}-A1-{int(fraction*100):03}'
            history = night.trajectory(args.out/name, seed, data, mark, widths,
                                       groups, env, ROUNDS, attack=attack)
            attacked = mean_metrics(history)
            rows.append(dict(dataset=args.dataset, seed=seed, fraction=fraction,
                             percent=PERCENT, clean=clean_metrics, attacked=attacked,
                             degradation_pp=100*(clean_metrics['macro_f1']-attacked['macro_f1']),
                             class_f1_loss_pp=(100*(np.asarray(clean_metrics['class_f1'])-
                                                    np.asarray(attacked['class_f1']))).tolist(),
                             training_rows=len(cpu[1]),
                             affected_rows=sum(map(len, attack.positions.values())),
                             eligible_rows=sum(np.sum(np.asarray(mark['owner']) == i)
                                               for i in attack.members)))
            print('A1 qualification', name, rows[-1]['degradation_pp'], flush=True)
    result = dict(design=design, validation_sha256=val_digest, cells=rows,
                  selected_fraction=select(rows))
    immutable(args.out/'a1-qualification.json', result)
    print('A1 selected fraction:', result['selected_fraction'], flush=True)


if __name__ == '__main__':
    main()
