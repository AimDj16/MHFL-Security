"""Read-only: is a PC slow, or does it have the slower jobs?  Usage: python -B grid_speed.py GRID_FOLDER

Run times come from the status files. The same dataset and method cost the same work in HM and HSM (or HOMO and HS),
so each run is compared with the median of that kind of run on other PCs. 1.0 is normal, 2.0 is twice as slow.
"""
import collections
import json
import re
import statistics as st
import sys
from pathlib import Path

NAME = re.compile(r'(?:IDS-ATK|IMG-GRID|IMG-PILOT)-(5g-nidd|ton-iot|cifar10|fashion-mnist)-(\d+)-(HOMO|HSM|HS|HM)-(.+)')
CELL = re.compile(r'-(clean|label_\w+|sign_flip|gaussian)(-.*)?$')


def kind(name):
    m = NAME.fullmatch(name)
    return (m[1], CELL.sub('', m[4])) if m else None


def table(statuses):
    runs = collections.defaultdict(lambda: collections.defaultdict(list))
    for pc, minutes in statuses.items():
        for name, t in minutes.items():
            if kind(name):
                runs[kind(name)][pc].append(t)
    ratios = collections.defaultdict(list)
    for by in runs.values():
        for pc, values in by.items():
            others = [st.median(v) for p, v in by.items() if p != pc]
            if others:
                ratios[pc] += [t / st.median(others) for t in values]
    lines = ['Minutes per run, by kind of job:']
    for k, by in sorted(runs.items(), key=lambda v: (v[0][0], st.median(sum(v[1].values(), [])))):
        lines.append(f'  {k[0]:<14}{k[1]:<16}{st.median(sum(by.values(), [])):6.1f}   '
                     + ', '.join(f'{p} {st.median(v):.1f} ({len(v)})' for p, v in sorted(by.items())))
    lines.append('Each PC against other PCs on the same kind of job:')
    for pc in sorted(statuses):
        r = ratios[pc]
        lines.append(f'  {pc}  ' + (f'{st.median(r):.2f}x over {len(r)} runs' + ('  <-- slow PC' if st.median(r) > 1.4 else '')
                                    if r else 'nothing to compare with yet'))
    return lines


def main(folder):
    found = {p.stem: json.loads(p.read_text())['minutes'] for p in sorted((Path(folder) / 'status').glob('PC??.json'))}
    print('\n'.join(table(found)))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
