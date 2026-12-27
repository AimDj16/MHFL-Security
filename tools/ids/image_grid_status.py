"""Read-only: progress of the image grid, from file names and status files in OneDrive. Shows no scores.

Usage:  python -B image_grid_status.py [GRID_FOLDER] [--compare] [--repeat]

--repeat shows the five new seeds (REPEAT-v1, folder Repeat-v1).
--compare opens runs that two PCs have finished and checks that both give the same round table.
"""
import collections
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'experiments/benign'))
import image_grid as g  # noqa: E402

DEFAULT = Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-Images/Grid-v1'


def summary(folder, now=None, part='main'):
    now, reg = now or datetime.now(), g.load_registration()
    rows = g.plan(reg, part)
    done, _ = g.Cloud(folder, 'PC01').read(rows)
    lines = []
    titles = [(f'Seed {s}', lambda r, s=s: r['seed'] == s) for s in g.repeat_seeds.SEEDS] if part == 'repeat' else \
        [(f'Seed {s}', lambda r, s=s: r['seed'] == s and r['cell'] in g.CELLS) for s in reg['seeds']] + \
        [('Boosted target', lambda r: r['cell'] in g.BOOSTED), ('Placement test', lambda r: r['cell'] in g.PLACED)]
    for title, test in titles:
        part = [r for r in rows if test(r)]
        lines.append(f"{title:<15}{sum(g.name_of(r) in done for r in part):>4}/{len(part)}"
                     f"{'  (Gaussian runs locked)' if any(g.locked(reg, r) for r in part) else ''}")
    lines.append(f'{"TOTAL":<15}{sum(g.name_of(r) in done for r in rows):>4}/{len(rows)}')
    collapsed, minutes = set(), []
    for p in sorted((Path(folder) / 'status').glob('PC??.json')):
        s = json.loads(p.read_text())
        age = (now - datetime.fromisoformat(s['updated'])).total_seconds() / 60
        collapsed |= set(s['collapsed'])
        minutes += s['minutes'].values()
        limit = 150
        what = 'stopped' if s['current'] is None else 'running ' + s['current'][9:]
        lines.append(f"{s['pc']} {s['finished_here']:>3} done, updated {age:.0f} min ago, {what}"
                     f"{'  <-- CHECK THIS PC' if s['current'] is None or age > limit else ''}")
        lines += [f'     FAILED {k[9:]}: {v}' for k, v in s['failures'].items()]
        lines += [f'     COPY PROBLEM {k[9:]}' for k in s['copy_problems']]
    if minutes:
        lines.append(f'Median {sorted(minutes)[len(minutes) // 2]:.0f} min per run')
    return lines + [f'COLLAPSED (kept as a result): {n[9:]}' for n in sorted(collapsed)]


def compare(folder):
    copies = collections.defaultdict(list)
    for p in Path(folder).glob('*/IMG-GRID-*-results*.zip'):
        copies[re.sub(r'-results(-[0-9a-f]{12})?\.zip$', '', p.name)].append(p)
    out, bad = [], 0
    for name, paths in sorted(copies.items()):
        if len(paths) > 1:
            tables = set()
            for p in paths:
                with ZipFile(p) as z:
                    tables.add(z.read('rounds.csv'))
            bad += len(tables) > 1
            out.append(f"{'IDENTICAL' if len(tables) == 1 else 'DIFFERENT'} {name} ({len(paths)} copies)")
    return out + [f'{len(out)} runs done twice, {bad} different']


if __name__ == '__main__':
    part = 'repeat' if '--repeat' in sys.argv else 'main'
    args = [a for a in sys.argv[1:] if a not in ('--compare', '--repeat')]
    if len(args) > 1:
        raise SystemExit(__doc__)
    target = Path(args[0]) if args else DEFAULT.with_name('Repeat-v1') if part == 'repeat' else DEFAULT
    print('\n'.join(compare(target) if '--compare' in sys.argv else summary(target, part=part)))
