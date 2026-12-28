"""Confirmatory IDS grid: which runs belong to which PC, and a resumable runner for one PC.

A block is one (dataset, seed, condition, method): its clean control and all its attacked cells, always on one PC.
Seeds are finished in order, so an interrupted grid still leaves complete seeds. Each PC runs one 5G-NIDD block and
one ToN-IoT block per seed, and the configuration it gets moves with the seed, so no configuration depends on one PC.

  ids_grid.py plan                         print the whole plan as CSV
  ids_grid.py run --pc PC01 --root R --cloud C --backup B [--as PC05] [--limit N] [--workers 2] [--dry-run]

Clean controls may run at any time. Attacked cells run only once confirmatory execution is authorised in
IDS-ATTACKS-v1.json, and Gaussian cells also need the registered multiplier. A failed cell is logged and the runner
goes on; the same command later retries it and skips everything finished.
"""
import argparse
import csv
import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import ids_attacked as ia
import placement
import repeat_seeds

DESIGN = Path(__file__).resolve().parents[2] / 'configs/studies/ids/IDS-GRID-v1.json'
PCS = [f'PC{n:02}' for n in range(1, 17)]
HETEROGENEOUS = ('HeteroFL', 'FedRolex', 'ClusterFedAvg', 'FedDF', 'DCFL-S4')
CONFIGS = ([(c, m) for c in ('HOMO', 'HS') for m in ('FedAvg-Small', 'FedAvg-Medium', 'FedAvg')]
           + [(c, m) for c in ('HM', 'HSM') for m in HETEROGENEOUS])
DOSED = ('label_random', 'label_toward_benign', 'sign_flip')  # harmful on the pilot seeds: full dose response
NULLS = ('label_targeted', 'gaussian')                        # harmless on the pilot seeds: one cell each
CELLS = (['clean'] + [f'{k}-30' for k in DOSED + NULLS] + [f'{k}-{p}' for p in (20, 10) for k in DOSED])
BOOSTED = ['boosted_target-30']                               # IDS-BOOST-v1: a separate small grid, --part boost
HTTPFLOOD = ['label_httpflood-30', 'boosted_httpflood-30']      # IDS-HTTPFLOOD-v1: 5G-NIDD only, --part http
LABEL_FREE = ['clean', 'label_random-30', 'label_toward_benign-30', 'sign_flip-30']  # IDS-DCFL-V0-v1, --part dcfl
FOLDERS = {'main': 'IDS-GRID-v1', 'boost': 'IDS-BOOST-v1', 'dcfl': 'IDS-DCFL-V0-v1', 'http': 'IDS-HTTPFLOOD-v1',
           'repeat': 'IDS-REPEAT-v1', 'place': 'IDS-PLACE-v1'}
SIZE_GB = {'5g-nidd': 0.03, 'ton-iot': 0.30}  # one finished run: folder plus full archive


def plan(reg, part='main'):
    if part == 'dcfl':
        # DC-FL without validation runs on the PC that ran the matching DCFL-S4 block, with its own clean run.
        return [dict(r, method='DCFL-V0') for r in plan(reg) if r['method'] == 'DCFL-S4' and r['cell'] in LABEL_FREE]
    if part == 'repeat':
        return repeat_seeds.ids_rows(PCS)
    if part == 'place':
        return placement.ids_rows()
    if part == 'http':
        # Same PC and same clean runs as the main grid.
        return [dict(r, cell=c) for r in plan(reg) if r['dataset'] == '5g-nidd' and r['cell'] == 'clean' for c in HTTPFLOOD]
    cells = {'main': CELLS, 'boost': BOOSTED}[part]
    rows = []
    for step, seed in enumerate(reg['confirmatory_seeds']):
        for n, pc in enumerate(PCS):
            for d, shift in (('5g-nidd', 0), ('ton-iot', 8)):
                condition, method = CONFIGS[(n + shift + 5 * step) % len(CONFIGS)]
                rows += [dict(pc=pc, dataset=d, seed=seed, condition=condition, method=method, cell=c) for c in cells]
    return rows


def name_of(row):
    return ia.case_name(row['dataset'], row['seed'], row['condition'], row['method'], row['cell'])


def locked(reg, row):
    try:
        ia.check_allowed(reg, row['seed'], row['cell'], row['condition'], row['method'])
    except ValueError as reason:
        return str(reason)
    return None


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def finished(work, name):
    return all((work / f'{name}{end}').exists() for end in ('.zip', '.zip.sha256', '-results.zip', '-results.zip.sha256'))


def copy_checked(source, folder):
    """Copy with its .sha256; never replaces a different file."""
    want = Path(str(source) + '.sha256').read_text().strip()
    target = Path(folder) / source.name
    if target.exists():
        if sha(target) == want:
            return
        target = target.with_name(f'{target.stem}-{want[:12]}{target.suffix}')
        if target.exists() and sha(target) == want:
            return
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + '.partial')
    shutil.copyfile(source, part)
    if sha(part) != want:
        part.unlink()
        raise OSError(f'Copy differs from the source: {target}')
    os.replace(part, target)
    Path(str(target) + '.sha256').write_text(want + '\n')


def deliver(work, name, row, cloud, backup):
    """Full archive to the backup drive, results only to OneDrive. A problem here never stops the grid."""
    problems = []
    for source, base in ((work / f'{name}.zip', backup), (work / f'{name}-results.zip', cloud)):
        if base is None:
            continue
        try:
            copy_checked(source, Path(base) / f"{row['dataset']}-{row['seed']}")
        except OSError as e:
            problems.append(f'{base}: {e}')
    return problems


def write_status(work, cloud, pc, state):
    text = json.dumps(dict(state, pc=pc, updated=datetime.now().isoformat(timespec='seconds')), indent=1)
    for base in (work, cloud):
        if base is not None:
            try:
                (Path(base) / 'status').mkdir(parents=True, exist_ok=True)
                (Path(base) / 'status' / f'{pc}.json').write_text(text)
            except OSError:
                pass


def stay_awake(on):
    if os.name == 'nt':
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x1 if on else 0))


def worker(args, row, out):
    command = [sys.executable, '-B', '-u', str(Path(__file__).with_name('ids_attacked.py')), '--root', str(args.root),
               '--out', str(out), '--dataset', row['dataset'], '--seed', str(row['seed']), '--condition', row['condition'],
               '--method', row['method'], '--cell', row['cell']]
    log = out.with_name(out.name + '.log')
    with log.open('a', encoding='utf-8') as f:
        return subprocess.call(command, stdout=f, stderr=subprocess.STDOUT, cwd=Path(__file__).parent), log


def run(args, reg, work, launch=worker):
    mine = [r for r in plan(reg, getattr(args, 'part', 'main')) if r['pc'] == (args.take or args.pc)]
    waiting = [r for r in mine if locked(reg, r)]
    todo = [r for r in mine if not locked(reg, r)]
    left = [r for r in todo if not finished(work, name_of(r))]
    print(f"{args.pc} runs the share of {args.take or args.pc}: {len(todo) - len(left)} finished, {len(left)} to run, "
          f"{len(waiting)} locked")
    for reason in sorted({locked(reg, r) for r in waiting}):
        print('  LOCKED:', reason)
    done = len(todo) - len(left)
    if args.limit:
        left = left[:args.limit]
    need = sum(SIZE_GB[r['dataset']] for r in left)
    work.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(work).free / 1e9
    print(f'Disk: about {need:.0f} GB needed, {free:.0f} GB free')
    if args.dry_run:
        for r in left:
            print('  ', name_of(r))
        return 0
    if free < need + 10:
        raise SystemExit('NOT STARTED: too little free disk space')
    failures, copies, times = {}, {}, {}
    state = lambda current: dict(share=args.take or args.pc, total=len(todo), finished=done, current=current,
                                 failures=failures, copy_problems=copies, minutes=times, locked=len(waiting))
    # Retry copies that an earlier session could not make.
    for r in todo:
        if finished(work, name_of(r)):
            problem = deliver(work, name_of(r), r, args.cloud, args.backup)
            if problem:
                copies[name_of(r)] = problem
    guard, running = threading.Lock(), []

    def one(r):
        nonlocal done
        name = name_of(r)
        with guard:
            if stop.is_set() or finished(work, name):
                return
            running.append(name)
            write_status(work, args.cloud, args.pc, state(', '.join(running)))
            print(f"{datetime.now():%H:%M:%S} START {name}", flush=True)
        tick = time.time()
        try:
            code, log = launch(args, r, work / name)
            ok = code == 0 and finished(work, name)
            problem = deliver(work, name, r, args.cloud, args.backup) if ok else []
        except Exception as e:  # one broken run must never end the night
            ok, problem, code, log = False, [], repr(e), None
        with guard:
            running.remove(name)
            if ok:
                failures.pop(name, None)
                done += 1
                times[name] = round((time.time() - tick) / 60, 2)
                if problem:
                    copies[name] = problem
                    print('  COPY PROBLEM (run is safe here):', '; '.join(problem), flush=True)
                print(f"{datetime.now():%H:%M:%S} DONE {name} {times[name]} min  [{done}/{len(todo)}]", flush=True)
            else:
                lines = log.read_text(encoding='utf-8', errors='replace').strip().splitlines() if log and log.exists() else []
                failures[name] = lines[-1][:300] if lines else f'exit code {code}'
                print(f"{datetime.now():%H:%M:%S} FAILED {name}: {failures[name]}", flush=True)
            write_status(work, args.cloud, args.pc, state(', '.join(running) or None))

    stop = threading.Event()
    begun = time.time()
    stay_awake(True)
    try:
        for attempt in (1, 2):
            batch = [r for r in left if attempt == 1 or name_of(r) in failures]
            with ThreadPoolExecutor(args.workers) as pool:
                jobs = [pool.submit(one, r) for r in batch]
                try:
                    for job in jobs:
                        job.result()
                except KeyboardInterrupt:
                    stop.set()
                    raise
            if not failures:
                break
    finally:
        stay_awake(False)
        write_status(work, args.cloud, args.pc, state(None))
    if times:
        print(f'{len(times)} runs in {(time.time() - begun) / 60:.1f} min with {args.workers} at a time: '
              f'{(time.time() - begun) / 60 / len(times):.2f} min per run')
    print(f'{args.pc}: {done}/{len(todo)} finished, {len(failures)} failed, {len(copies)} copy problems')
    return 1 if failures else 0


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=('plan', 'run'))
    p.add_argument('--pc', choices=PCS)
    p.add_argument('--part', choices=tuple(FOLDERS), default='main')
    p.add_argument('--as', dest='take', choices=PCS, help='run the share of another PC')
    p.add_argument('--root', type=Path)
    p.add_argument('--cloud', type=Path)
    p.add_argument('--backup', type=Path)
    p.add_argument('--limit', type=int)
    p.add_argument('--workers', type=int, default=1, choices=(1, 2, 3, 4), help='runs at the same time on the GPU')
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args(argv)
    reg = ia.load_registration()
    if args.action == 'plan':
        rows = plan(reg, args.part)
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        return 0
    if not args.pc or not args.root:
        p.error('run needs --pc and --root')
    return run(args, reg, args.root / FOLDERS[args.part])


if __name__ == '__main__':
    sys.exit(main())
