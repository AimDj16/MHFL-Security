"""Six-host A1 100% HOMO image wave using the frozen 192-round worker."""
import argparse
import hashlib
import json
import os
import platform
import shutil
from pathlib import Path

import numpy as np

REGISTRY = Path(__file__).resolve().parents[2]/'docs/methodology/A1_IMAGE_REGISTRATION.json'
LEVELS = (10, 20, 30)
SEEDS = (42, 211)
ROUNDS = 192
FED_PIN = '6e49f2cc529520fed37ecca4af634550af3148ca'


def slots(registration):
    if (registration['id'] != 'IMG-A1-100-v1' or
            registration['fraction_of_rows_on_compromised_clients'] != 1.0 or
            registration['first_wave_condition'] != 'HOMO' or
            registration['compromised_client_percent'] != list(LEVELS) or
            registration['seeds'] != list(SEEDS) or registration['rounds'] != ROUNDS):
        raise ValueError('Wrong A1 registration')
    planned = registration['slots']
    if (set(planned) != {'PC01','PC02','PC05','PC06','PC07','PC08'} or
            {v['hostname'] for v in planned.values()} !=
            {'STU-CZC6237384','STU-CZC623738D','STU-CZC623737Z',
             'STU-CZC6237388','STU-CZC623738R','STU-CZC623738L'} or
            {(v['dataset'], v['width']) for v in planned.values()} !=
            {(d,w) for d in ('cifar10','fashion-mnist') for w in (4,8,16)}):
        raise ValueError('Incomplete six-host A1 plan')
    return planned


def paired(clean, attack, width, percent):
    if len(clean) != ROUNDS+1 or len(attack) != ROUNDS+1:
        raise ValueError('Incomplete paired histories')
    result = []
    for scope in ('primary','without_flags'):
        c = np.array([v['models'][str(width)][scope]['macro_f1'] for v in clean])
        a = np.array([v['models'][str(width)][scope]['macro_f1'] for v in attack])
        if not np.isfinite(c).all() or not np.isfinite(a).all():
            raise ValueError('Nonfinite paired history')
        def gap(start, stop):
            return float(100*np.mean(c[start:stop+1]-a[start:stop+1]))
        impact, residual = gap(65,96), gap(161,192)
        result.append(dict(scope=scope,percent=percent,width=width,
                           clean_final32=float(c[161:193].mean()),
                           attacked_final32=float(a[161:193].mean()),
                           impact_pp=impact,residual_pp=residual,
                           recovery_pp=impact-residual,
                           impact64_pp=gap(33,96),residual64_pp=gap(129,192)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo','root','out'):
        parser.add_argument('--'+name, required=True, type=Path)
    args = parser.parse_args()

    import torch
    import fedagghub
    import image_fl as f
    import night192 as night
    from image_attacks import ImageAttack
    from image_e60a import immutable, prepare

    registration = json.loads(REGISTRY.read_text(encoding='utf8'))
    plan = slots(registration)
    host = platform.node().upper()
    found = [(pc,v) for pc,v in plan.items() if v['hostname'] == host]
    if len(found) != 1:
        parser.error('This hostname is not assigned an A1 HOMO slot: '+host)
    pc, slot = found[0]
    dataset, width = slot['dataset'], slot['width']
    if args.out.name != 'A1-100-HOMO-v1-'+pc:
        parser.error('Output directory must be A1-100-HOMO-v1-'+pc)
    if f.git(args.repo,'rev-parse','HEAD') != f.DH:
        parser.error('Wrong DataHub revision')
    if os.environ.get('A1_FED_PIN') != FED_PIN:
        parser.error('Use the launcher with the pinned image FedAggHub revision')
    if torch.cuda.device_count() != 1:
        parser.error('Expected one CUDA GPU')
    if shutil.disk_usage(args.out.parent).free < 12*1024**3:
        parser.error('Need at least 12 GiB free for new results')
    folder, doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    here = Path(__file__).resolve().parents[2]
    if f.git(here,'status','--porcelain','--untracked-files=no'):
        parser.error('Use a clean MHFL-Security checkout')
    registration_sha256 = hashlib.sha256(REGISTRY.read_bytes()).hexdigest()
    env = dict(registration=registration['id'],registration_sha256=registration_sha256,
               workstation=pc,hostname=host,dataset=dataset,width=width,mode='HOMO',
               method='FedAvg',rounds=ROUNDS,seeds=list(SEEDS),clients=30,
               batch=64,epochs=2,fraction=1.0,levels=list(LEVELS),
               split_seed=6001,split=[90,5,5],datahub=f.DH,handoff=f.LOCK,
               torch=str(torch.__version__),fedagghub=fedagghub.__version__,
               fedagghub_commit=FED_PIN,
               gpu=torch.cuda.get_device_name(0),commit=f.git(here,'rev-parse','HEAD'),
               reserved_test_accessed=False)
    target = args.out.with_suffix('.zip')
    args.out.mkdir(exist_ok=True)
    immutable(args.out/'run.json',env)
    if target.exists():
        if not (args.out/'complete.json').exists():
            raise ValueError('Archive exists without complete source')
        night.archive(args.out,target)
        return
    cpu, marks = prepare(args, folder, doc, dataset, None)
    immutable(args.out/'development.json',dict(labels=cpu[3],flags=cpu[4]))
    data = tuple(torch.tensor(a,device='cuda') for a in cpu[:3])+cpu[3:]
    summaries, metrics, classes, comparisons = [], [], [], []
    cases = []
    for seed in SEEDS:
        mark, widths, groups = night.ownership(dataset,seed,'HOMO',cpu[1],marks[seed],width)
        clean_name = f'{dataset}-{seed}-HOMO-FedAvg-w{width}-clean'
        clean_path = args.out/clean_name
        clean = night.trajectory(clean_path,seed,data,mark,widths,groups,env)
        night.summarise(clean_path,clean,cpu[3],cpu[4],groups,
                        dict(dataset=dataset,seed=seed,mode='HOMO',method='FedAvg',
                             representative='clean',percent=0),
                        summaries,metrics,classes)
        cases.append(clean_name)
        for percent in LEVELS:
            attack = ImageAttack(dict(kind='A1',percent=percent,fraction=1.0),
                                 mark['owner'],mark['matching_strata'],cpu[1],seed)
            name = f'{dataset}-{seed}-HOMO-FedAvg-w{width}-A1-{percent}'
            path = args.out/name
            history = night.trajectory(path,seed,data,mark,widths,groups,env,attack=attack)
            night.summarise(path,history,cpu[3],cpu[4],groups,
                            dict(dataset=dataset,seed=seed,mode='HOMO',method='FedAvg',
                                 representative='A1',percent=percent),
                            summaries,metrics,classes)
            comparisons.extend(dict(dataset=dataset,seed=seed,**v,
                                    affected_rows=sum(map(len,attack.positions.values())))
                               for v in paired(clean,history,width,percent))
            cases.append(name)
            print('VERIFIED A1',pc,name,len(cases),'/8',flush=True)
    if len(cases) != 8 or len(list(args.out.glob('*/round-*.npz'))) != 8*193:
        raise ValueError('Incomplete A1 HOMO wave')
    for name,rows in (('summary',summaries),('metrics',metrics),
                      ('per_class',classes),('paired',comparisons)):
        f.write(args.out/(name+'.csv'),rows)
    immutable(args.out/'complete.json',dict(cases=cases,rounds=ROUNDS,
              checkpoints=len(cases)*193,registration_sha256=registration_sha256))
    night.archive(args.out,target)


if __name__ == '__main__':
    main()
