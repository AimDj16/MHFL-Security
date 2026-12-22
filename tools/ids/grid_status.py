"""Read-only: progress of the IDS grid from the status files each PC writes to OneDrive.

Usage:  python -B -E -s grid_status.py "<OneDrive>/PhD/MHFL-Security/E6-IDS/Grid-v1"
"""
import json
import sys
from datetime import datetime
from pathlib import Path


def summary(folder, now=None):
    now = now or datetime.now()
    lines, finished, total = [], 0, 0
    for p in sorted((Path(folder) / 'status').glob('PC??.json')):
        s = json.loads(p.read_text())
        age = (now - datetime.fromisoformat(s['updated'])).total_seconds() / 60
        minutes = sorted(s['minutes'].values())
        finished, total = finished + s['finished'], total + s['total']
        state = 'stopped' if s['current'] is None else f"running {s['current'][8:]}"
        lines.append(f"{s['pc']} {s['finished']:>3}/{s['total']:<3} failed {len(s['failures'])} copy problems "
                     f"{len(s['copy_problems'])} median {minutes[len(minutes) // 2] if minutes else 0:.1f} min, "
                     f"updated {age:.0f} min ago, {state}")
        lines += [f'     FAILED {k}: {v}' for k, v in s['failures'].items()]
    return lines + [f'TOTAL {finished}/{total}']


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print('\n'.join(summary(sys.argv[1])))
