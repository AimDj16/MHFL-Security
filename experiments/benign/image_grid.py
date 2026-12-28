"""Image grid (IMG-GRID-v1): the list of runs and a resumable runner for one PC.

  image_grid.py plan                      print every run as CSV
  image_grid.py run --pc PC17 --repo HUB --root DATA --work FOLDER [--cloud C] [--backup B] [--limit N] [--dry-run]

Seeds are completed in order, FedRolex last in each seed, then the boosted targeted flip, then the placement test. A PC does its own share of
a phase, then helps with unstarted runs of that phase. Claims are empty files in OneDrive. OneDrive can lag, so two PCs
may repeat a run; that costs time but no correctness. Without OneDrive a PC does only its own share.
"""
import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import placement
import repeat_seeds
from ids_grid import copy_checked, sha, stay_awake

CONFIG = Path(__file__).resolve().parents[2] / 'configs/studies/images'
PCS = [f'PC{n:02}' for n in range(1, 25)]
WIDTH = {'FedAvg-Small': 4, 'FedAvg-Medium': 8, 'FedAvg-Large': 16}
CELLS = ['clean', 'label_random-30', 'sign_flip-30', 'label_targeted-30', 'label_random-20', 'sign_flip-20',
         'label_random-10', 'sign_flip-10', 'gaussian-30']
PLACED = [f'{k}-10-{w}' for k in ('label_random', 'sign_flip') for w in ('large', 'small')]
BOOSTED = ['boosted_target-30']
CELL = re.compile(r'(label_random|sign_flip|label_targeted|gaussian|boosted_target)-(10|20|30)(?:-(large|small|high|none))?')
STALE = timedelta(hours=5)
MAX_CLAIMS = 3
MIN_FREE_GB = 12


def load_registration(path=CONFIG / 'IMG-GRID-v1.json'):
    reg = json.loads(Path(path).read_text(encoding='utf8'))
    if reg['id'] != 'IMG-GRID-v1' or reg['seeds'] != [42, 211, 307, 509, 701]:
        raise ValueError('Registration does not match the grid')
    m = reg['gaussian_multiplier']
    if m is not None and (isinstance(m, bool) or m not in (.25, .5, 1, 4, 16, 64)):
        raise ValueError('The Gaussian multiplier is not a pilot level')
    return reg


def sigma_reference():
    return json.loads((CONFIG / 'IMG-SIGMA-PER-WIDTH-v1.json').read_text(encoding='utf8'))['reference_by_dataset_and_width']


def parse(cell):
    m = CELL.fullmatch(cell)
    if not m or (m[3] and cell not in PLACED + placement.cells('images')) or (not m[3] and cell not in CELLS + BOOSTED):
        raise ValueError('Unknown cell: ' + cell)
    return m[1], int(m[2]), m[3]


def name_of(r):
    return f"IMG-GRID-{r['dataset']}-{r['seed']}-{r['condition']}-{r['method']}-{r['cell']}"


def locked(reg, r):
    return r['cell'].startswith('gaussian') and reg['gaussian_multiplier'] is None


def plan(reg, part='main'):
    configs = [(c, m) for c, ms in reg['configurations'].items() for m in ms]
    block = lambda d, s, c, m, cells: [dict(dataset=d, seed=s, condition=c, method=m, cell=x) for x in cells]
    phases = []
    if part == 'place':         # PLACE-v1: own block first, then help the others
        return placement.image_rows()
    if part == 'repeat':        # REPEAT-v1: one phase per new seed, no FedRolex
        phases = [[r for c, m, cells in repeat_seeds.blocks() for d in reg['datasets'] for r in block(d, s, c, m, cells)]
                  for s in repeat_seeds.SEEDS]
        return deal(phases)
    for s in reg['seeds']:
        for last in (False, True):
            phases.append([r for c, m in configs if (m == 'FedRolex') == last for d in reg['datasets']
                           for r in block(d, s, c, m, CELLS)])
    for s in reg['seeds']:
        phases.append([r for c, m in configs for d in reg['datasets'] for r in block(d, s, c, m, BOOSTED)])
    for s in reg['seeds']:
        phases.append([r for m in ('HeteroFL', 'ClusterFedAvg', 'FedRolex') for d in reg['datasets']
                       for r in block(d, s, 'HM', m, PLACED)])
    return deal(phases)


def deal(phases):
    rows = []
    for n, phase in enumerate(phases):
        for i, r in enumerate(phase):
            # Contiguous shares keep a clean run and its attacks mostly together; the start moves with the phase.
            rows.append(dict(r, phase=n, pc=PCS[(i * len(PCS) // len(phase) + 7 * n) % len(PCS)]))
    return rows


def finished(work, name):
    return all((work / (name + e)).exists() for e in ('.zip', '.zip.sha256', '-results.zip', '-results.zip.sha256'))


def names_in(folder):
    try:
        return [p.name for p in Path(folder).iterdir()]
    except OSError:
        return []


class Cloud:
    """Finished runs and claims, read from file names only so that OneDrive need not download anything."""

    def __init__(self, base, pc, now=lambda: datetime.now(timezone.utc)):
        self.base, self.pc, self.now = Path(base) if base else None, pc, now

    def read(self, rows):
        done, claims = set(), {}
        if self.base:
            for sub in {f"{r['dataset']}-{r['seed']}" for r in rows}:
                done |= {m[1] for n in names_in(self.base / sub)
                         if (m := re.fullmatch(r'(IMG-GRID-.+?)-results(?:-[0-9a-f]{12})?\.zip', n))}
            for n in names_in(self.base / 'claims'):
                if m := re.fullmatch(r'(IMG-GRID-.+)--(PC\d\d)--(\d{8}T\d{6})\.claim', n):
                    when = datetime.strptime(m[3], '%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc)
                    claims.setdefault(m[1], {})[m[2]] = max(when, claims.get(m[1], {}).get(m[2], when))
        return done, claims

    def claim(self, name):
        if self.base:
            try:
                (self.base / 'claims').mkdir(parents=True, exist_ok=True)
                (self.base / 'claims' / f'{name}--{self.pc}--{self.now():%Y%m%dT%H%M%S}.claim').touch()
            except OSError as e:
                print('  Claim not written:', e, flush=True)


def choose(rows, pc, work, done, claims, given_up, now, shared):
    """Next run: something this PC left unfinished, then its own share, then help. Earlier phases always first."""
    def free(r, own):
        name = name_of(r)
        if name in done or name in given_up or finished(work, name):
            return False
        other = {p: t for p, t in claims.get(name, {}).items() if p != pc}
        if any(now - t < STALE for t in other.values()):
            return False
        return own or len(other) < MAX_CLAIMS
    # A run already started here and not finished elsewhere continues, unless another PC has taken it over.
    for r in rows:
        if (work / name_of(r) / 'run').is_dir() and free(r, True):
            return r
    for phase in sorted({r['phase'] for r in rows}):
        part = [r for r in rows if r['phase'] == phase]
        mine = [r for r in part if r['pc'] == pc and free(r, True)]
        if mine:
            return mine[0]
        if shared:
            left = {}
            for r in part:
                if r['pc'] != pc and free(r, False):
                    left.setdefault(r['pc'], []).append(r)
            if left:
                # Take a run from the end of the longest remaining share. Among equal shares the PC number decides
                # which share and how far from its end, so helpers that start together spread out.
                turn, longest = PCS.index(pc), max(map(len, left.values()))
                owners = sorted(p for p in left if len(left[p]) == longest)
                return left[owners[turn % len(owners)]][-1 - (turn // len(owners)) % longest]
    return None


def deliver(work, r, cloud, backup):
    """Results to OneDrive, full archive to D:. Loose checkpoints go only after the D: copy matches the archive."""
    name, problems = name_of(r), []
    sub = f"{r['dataset']}-{r['seed']}"
    for end, base in (('-results.zip', cloud), ('.zip', backup)):
        if base is None:
            continue
        try:
            copy_checked(work / (name + end), Path(base) / sub)
            if end == '.zip' and (work / name / 'run').is_dir():
                for p in (work / name / 'run').glob('round-*.npz'):
                    p.unlink()
        except OSError as e:
            problems.append(f'{base}: {e}')
    return problems


def write_status(args, state):
    text = json.dumps(dict(state, pc=args.pc, updated=datetime.now().isoformat(timespec='seconds')), indent=1)
    for base in (args.work, args.cloud):
        if base is not None:
            try:
                (Path(base) / 'status').mkdir(parents=True, exist_ok=True)
                (Path(base) / 'status' / f'{args.pc}.json').write_text(text)
            except OSError:
                pass


def launch_worker(args, r, out):
    log = out.with_name(out.name + '.log')
    command = [sys.executable, '-B', '-u', str(Path(__file__).with_name('image_grid_worker.py')), '--name', name_of(r),
               '--pc', args.pc, '--repo', str(args.repo), '--root', str(args.root), '--out', str(out)]
    with log.open('a', encoding='utf-8') as f:
        return subprocess.call(command, stdout=f, stderr=subprocess.STDOUT, cwd=Path(__file__).parent), log


def run(args, reg, launch=launch_worker, free_gb=lambda p: shutil.disk_usage(p).free / 1e9):
    every = plan(reg, getattr(args, 'part', 'main'))
    rows = [r for r in every if not locked(reg, r)]
    waiting = len(every) - len(rows)
    args.work.mkdir(parents=True, exist_ok=True)
    cloud = Cloud(args.cloud, args.pc)
    failures, given_up, copies, minutes, collapsed, count = {}, set(), {}, {}, [], 0
    started = time.time()

    def state(current):
        return dict(current=current, finished_here=sum(finished(args.work, name_of(r)) for r in rows),
                    failures=failures, copy_problems=copies, minutes=minutes, collapsed=collapsed, locked=waiting)
    print(f'{args.pc}: {len(rows)} runs in the grid, {waiting} locked, {free_gb(args.work):.0f} GB free', flush=True)
    if args.dry_run:
        done, claims = cloud.read(rows)
        for r in [r for r in rows if r['pc'] == args.pc][:15]:
            print('  ', 'done ' if name_of(r) in done or finished(args.work, name_of(r)) else 'to do', name_of(r))
        return 0
    for r in rows:  # copies that an earlier session could not make
        if finished(args.work, name_of(r)) and (problem := deliver(args.work, r, args.cloud, args.backup)):
            copies[name_of(r)] = problem
    stay_awake(True)
    try:
        while not args.limit or count < args.limit:
            if free_gb(args.work) < MIN_FREE_GB:
                print(f'STOPPED: less than {MIN_FREE_GB} GB free on this PC', flush=True)
                break
            done, claims = cloud.read(rows)
            r = choose(rows, args.pc, args.work, done, claims, given_up, cloud.now(), args.cloud is not None)
            if r is None:
                break
            name, out, tick = name_of(r), args.work / name_of(r), time.time()
            cloud.claim(name)
            write_status(args, state(name))
            print(f"{datetime.now():%H:%M:%S} START {name}{'' if r['pc'] == args.pc else ' (helping ' + r['pc'] + ')'}", flush=True)
            code, log = launch(args, r, out)
            count += 1
            if code or not finished(args.work, name):
                lines = log.read_text(encoding='utf-8', errors='replace').strip().splitlines() if log.exists() else []
                failures[name] = (lines[-1][:300] if lines else f'exit code {code}')
                print(f'{datetime.now():%H:%M:%S} FAILED {name}: {failures[name]}', flush=True)
                key = name + '#2'
                given_up.add(name if key in given_up else key)  # one retry, then leave it
                continue
            failures.pop(name, None)
            minutes[name] = round((time.time() - tick) / 60, 1)
            if (out / 'collapse.json').exists():
                collapsed.append(name)
            if problem := deliver(args.work, r, args.cloud, args.backup):
                copies[name] = problem
                print('  COPY PROBLEM (run is safe here):', '; '.join(problem), flush=True)
            print(f"{datetime.now():%H:%M:%S} {'COLLAPSED (kept as a result)' if name in collapsed else 'DONE'} {name} "
                  f'{minutes[name]} min', flush=True)
    finally:
        stay_awake(False)
        write_status(args, state(None))
    print(f'{args.pc}: {len(minutes)} runs in {(time.time() - started) / 3600:.1f} h, {len(failures)} failed, '
          f'{len(collapsed)} collapsed, {len(copies)} copy problems', flush=True)
    return 1 if failures else 0


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=('plan', 'run'))
    p.add_argument('--pc', choices=PCS)
    for n in ('repo', 'root', 'work', 'cloud', 'backup'):
        p.add_argument('--' + n, type=Path)
    p.add_argument('--limit', type=int, default=0)
    p.add_argument('--part', choices=('main', 'repeat', 'place'), default='main')
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args(argv)
    reg = load_registration()
    if args.action == 'plan':
        rows = plan(reg, args.part)
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        return 0
    if not args.pc or not args.work:
        p.error('run needs --pc and --work')
    return run(args, reg)


if __name__ == '__main__':
    sys.exit(main())
