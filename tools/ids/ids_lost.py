"""Question F4: which classes are lost, and are they the rare ones? Exploratory.

  python ids_lost.py [FOLDER]      default: MHFL-IDS-ANALYSIS in the user folder; needs ids-clients.zip and ids-deep.zip

Definitions, fixed and pushed before this tool was run on the results (owner, 24 December 2026). They use the training rows only.
Known before: ICMPFlood under random flip, the attacked classes of the targeted flips and the classes behind the collapses. So F4 stays exploratory.
  share     the class's part of all training rows of the 30 clients. The same in every seed and split.
  rare      share below 2 %. Both datasets have a gap there: 5G-NIDD 0.1 0.8 1.3 1.6 1.6 | 6.0 ..., ToN-IoT 0.5 | 9.4 ...
  owned     attackers hold more than half of the class's rows among the clients that train the model:
            all 30 for FedAvg, the ten of the size for ClusterFedAvg. The methods that share or distil are given with both counts.
  lost      recall in rounds 65-96 falls by at least 50 points against the run's own clean model, same seed, method and size.
            Precision is always given too. A class with a clean recall below 50 cannot be lost: it is counted as not learned.
Two reasons for a lost class are kept apart:
  rarity     rare minus common classes, both not owned. With IID data attackers own the same part of every class, so only rarity can differ.
  ownership  owned minus not owned, inside the common classes and inside the rare classes.
Measure for both: mean fall in recall over the size models and classes of a run; then the seeds (n = 5). A seed without such a class is left out.
Main attacks: sign flip and random flip, which name no class. The targeted flips name their class and are listed apart.
"""
import csv
import io
import statistics as st
import sys
from pathlib import Path
from zipfile import ZipFile

import ids_full as f
import ids_onset as o
import ids_rounds as r

RARE, OWNED, LOST = 2.0, 50.0, 50.0
SPLIT = {'HOMO': 'IID', 'HM': 'IID', 'HS': 'non-IID', 'HSM': 'non-IID'}
METHODS = ('ClusterFedAvg', 'HeteroFL', 'FedRolex', 'FedDF', 'DCFL-S4')
CONFIGS = (('HOMO', 'FedAvg'), ('HM', 'ClusterFedAvg'), ('HS', 'FedAvg'), ('HSM', 'ClusterFedAvg'))
UNNAMED = tuple(c for c in f.CELLS if c.startswith(('sign_flip', 'label_random')))


def rows(path, part):
    with ZipFile(path) as z:
        name = next(n for n in z.namelist() if part in n)
        yield from csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8'))


class Classes:
    def __init__(self, clients, deep):
        self.table, self.count = {}, {}
        for x in rows(deep, 'classes'):
            m = 'FedAvg' if x['condition'] in ('HOMO', 'HS') else x['method']
            k = (x['dataset'], int(x['seed']), x['condition'], m, x['cell'], x['size'])
            self.table.setdefault(k, {})[x['class']] = {n: float(x[n]) if x[n] not in ('', 'nan') else None for n in ('recall', 'precision')}
        for x in rows(clients, 'ids-rows'):
            k = (x['dataset'], int(x['seed']), x['split'], x['class'])
            self.count.setdefault(k, []).append((x['size'], float(x['attacks_from'] or 'inf'), int(x['rows'])))

    def classes(self, d):
        """Every class of a dataset, the rarest first."""
        return sorted({k[3] for k in self.count if k[0] == d}, key=lambda c: self.share(d, c))

    def share(self, d, c):
        s = r.SEEDS[0]
        n = {k[3]: sum(v[2] for v in x) for k, x in self.count.items() if k[:3] == (d, s, 'IID')}
        return 100 * n[c] / sum(n.values())

    def group(self, d, seed, condition, c, size=None):
        """[(client size, attacks from, rows)] of the clients that train the model. SIZE None: all 30."""
        return [v for v in self.count[d, seed, SPLIT[condition], c] if size in (None, v[0])]

    def owned(self, d, seed, condition, c, percent, size=None):
        """Part of the class's rows held by attackers, in %. None: the group has no row of it."""
        g = self.group(d, seed, condition, c, size)
        n = sum(v[2] for v in g)
        return 100 * sum(v[2] for v in g if v[1] <= percent) / n if n else None

    def fall(self, d, seed, condition, method, cell, size, c, measure='recall'):
        a, b = (self.table.get((d, seed, condition, method, x, size)) for x in ('clean', cell))
        return None if a is None or b is None or None in (a[c][measure], b[c][measure]) else a[c][measure] - b[c][measure]


def records(data, d, condition, method, cell, seed, by_size=None):
    """One record per size model and class. None: collapsed. BY_SIZE: ownership inside the ten clients of the size (default: only ClusterFedAvg)."""
    by_size = method == 'ClusterFedAvg' if by_size is None else by_size
    out = []
    for z in r.SIZES:
        for c in data.classes(d):
            x = data.fall(d, seed, condition, method, cell, z, c)
            if x is None:
                return None
            own = data.owned(d, seed, condition, c, int(cell.rsplit('-', 1)[1]), z if by_size else None)
            clean = data.table[d, seed, condition, method, 'clean', z][c]['recall']
            out.append(dict(size=z, name=c, rare=data.share(d, c) < RARE, own=own, owned=own is not None and own > OWNED,
                            fall=x, learned=clean >= LOST, lost=clean >= LOST and x >= LOST))
    return out


def select(record, rare=None, owned=None):
    return [q for q in record if (rare is None or q['rare'] == rare) and (owned is None or q['owned'] == owned)]


def mean(data, d, condition, method, cell, rare=None, owned=None, **how):
    """Five seeds: mean fall in recall of the chosen classes. None: collapsed or no such class."""
    out = []
    for s in r.SEEDS:
        x = records(data, d, condition, method, cell, s, **how)
        v = [] if x is None else [q['fall'] for q in select(x, rare, owned)]
        out.append(st.fmean(v) if v else None)
    return out


def reasons(data, d, condition, method, cell, **how):
    m = lambda a, b: mean(data, d, condition, method, cell, a, b, **how)
    return {'rarity (both not owned)': o.minus(m(True, False), m(False, False)),
            'ownership, common classes': o.minus(m(False, True), m(False, False)),
            'ownership, rare classes': o.minus(m(True, True), m(True, False))}


def lost(data, d, condition, method, cell, rare=None, owned=None, **how):
    """(lost, learned) size models times classes over the finished seeds."""
    x = [q for s in r.SEEDS for q in select(records(data, d, condition, method, cell, s, **how) or [], rare, owned)]
    return sum(q['lost'] for q in x), sum(q['learned'] for q in x)


def values(data, d, condition, method, cell, size, c, measure):
    x = [data.table.get((d, s, condition, method, cell, size)) for s in r.SEEDS]
    return [None if v is None else v[c][measure] for v in x]


def average(x):
    got = [v for v in x if v is not None]
    return st.fmean(got) if got else float('nan')


def line(x):
    return ' '.join('-' if v is None else f'{v:.0f}' for v in x)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    data = Classes(path / 'ids-clients.zip', path / 'ids-deep.zip')
    everything = CONFIGS + tuple((c, m) for c in ('HM', 'HSM') for m in METHODS[1:])
    print('Lost of learned (size models times classes, all finished seeds), and the two reasons')
    for cell in f.CELLS:
        for d in r.DATASETS:
            for c, m in everything:
                n = {k: '%d/%d' % lost(data, d, c, m, cell, *v) for k, v in
                     {'rare': (True, False), 'rare owned': (True, True), 'common': (False, False), 'common owned': (False, True)}.items()}
                print(f'\n{cell} {d} {c} {m}: ' + ', '.join(f'{k} {v}' for k, v in n.items()))
                for k, x in reasons(data, d, c, m, cell).items():
                    if any(v is not None for v in x):
                        print(f'    {k:28}', r.text(x), f.stays(x))
    print('\nEvery class: share | clean and attacked recall, clean and attacked precision per size, five seeds')
    for cell in f.CELLS:
        for d in r.DATASETS:
            for c, m in everything:
                print(f'\n{cell} {d} {c} {m}')
                for k in data.classes(d):
                    for z in r.SIZES:
                        v = [values(data, d, c, m, q, z, k, p) for p in ('recall', 'precision') for q in ('clean', cell)]
                        own = [data.owned(d, s, c, k, int(cell[-2:]), z if m == 'ClusterFedAvg' else None) for s in r.SEEDS]
                        print(f'  {k:15}{data.share(d, k):7.3f} % {z:7}' + ' | '.join(f'{average(q):4.0f} ({line(q)})' for q in v) + f' | owned {line(own)} %')
    return 0


if __name__ == '__main__':
    sys.exit(main())
