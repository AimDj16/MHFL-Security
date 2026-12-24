"""Question F3: is a client hurt because of its size or because of its data? Exploratory.

  python ids_who.py [FOLDER]      default: MHFL-IDS-ANALYSIS in the user folder; needs ids-clients.zip and ids-deep.zip

Damage of a client = accuracy of the received model on the client's own rows, clean minus attacked, rounds 65-96, same seed, method and size.
This is accuracy, not macro-F1. Only the 21 honest clients count. Clients are averaged inside a run; the seed is the unit.
HOM and HS: every client was scored with all three sizes, so size and data are crossed.
  same client, two sizes = how much the damage of one client differs between two sizes (mean absolute difference)
  same size, two clients = how much the damage of two clients differs at one size
HM and HSM: every client has one size, so only two clients of the same size and of different sizes can be compared.
To cross them anyway, the damage is predicted: share of each class in the client's rows x recall that the model of that size lost.
The prediction is used only where its mean error against the measured damage is at most 2 points in every seed. ToN-IoT passes (except FedDF, sign flip 20 %), 5G-NIDD in HSM does not.
In HSM a size also means a group of ten clients that train together, so "size" there is size and group in one.
"""
import csv
import io
import itertools
import statistics as st
import sys
from pathlib import Path
from zipfile import ZipFile

import ids_full as f
import ids_onset as o
import ids_rounds as r

FIELD, LIMIT = 'accuracy_65_96', 2.0
METHODS = ('ClusterFedAvg', 'HeteroFL', 'FedRolex', 'FedDF', 'DCFL-S4')
SPLIT = {'HOMO': 'IID', 'HM': 'IID', 'HS': 'non-IID', 'HSM': 'non-IID'}


def rows(path, part):
    with ZipFile(path) as z:
        name = next(n for n in z.namelist() if part in n)
        yield from csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8'))


def family(x):
    return 'FedAvg' if x['condition'] in ('HOMO', 'HS') else x['method']


class Clients:
    def __init__(self, clients, deep):
        self.accuracy, self.recall, self.share = {}, {}, {}
        for x in rows(clients, 'ids-clients'):
            self.accuracy.setdefault((x['dataset'], int(x['seed']), x['condition'], family(x), x['cell'], x['size']), {})[int(x['client'])] = float(x[FIELD])
        for x in rows(clients, 'ids-rows'):
            self.share.setdefault((x['dataset'], int(x['seed']), x['split'], int(x['client'])), {})[x['class']] = float(x['rows'])
        for x in rows(deep, 'classes'):
            self.recall.setdefault((x['dataset'], int(x['seed']), x['condition'], family(x), x['cell'], x['size']), {})[x['class']] = float(x['recall'])

    def damage(self, d, seed, condition, method, cell):
        """{size: {client: damage}}. None: collapsed."""
        k = (d, seed, condition, method)
        if any((*k, c, z) not in self.accuracy for c in ('clean', cell) for z in r.SIZES):
            return None
        return {z: {i: v - self.accuracy[(*k, cell, z)][i] for i, v in self.accuracy[(*k, 'clean', z)].items()} for z in r.SIZES}

    def predicted(self, d, seed, condition, method, cell):
        """The same for every honest client with every size: rows per class x recall lost."""
        k, real = (d, seed, condition, method), self.damage(d, seed, condition, method, cell)
        if real is None:
            return None
        out = {}
        for z in r.SIZES:
            clean, hit = self.recall[(*k, 'clean', z)], self.recall[(*k, cell, z)]
            out[z] = {}
            for i in sorted(set().union(*real.values())):
                n = self.share[d, seed, SPLIT[condition], i]
                out[z][i] = sum(v * (clean[c] - hit[c]) for c, v in n.items() if v) / sum(n.values())
        return out


def apart(values):
    return st.fmean(abs(a - b) for a, b in itertools.combinations(values, 2))


def crossed(x):
    """(same client two sizes, same size two clients) when every client has every size."""
    clients = list(x[r.SIZES[0]])
    return st.fmean(apart([x[z][i] for z in r.SIZES]) for i in clients), st.fmean(apart(list(x[z].values())) for z in r.SIZES)


def parts(x):
    """Share of the variation in %: the client, the size, the rest (which client with which size)."""
    clients = list(x[r.SIZES[0]])
    total = st.fmean(x[z][i] for z in r.SIZES for i in clients)
    every = sum((x[z][i] - total) ** 2 for z in r.SIZES for i in clients)
    client = len(r.SIZES) * sum((st.fmean(x[z][i] for z in r.SIZES) - total) ** 2 for i in clients)
    size = len(clients) * sum((st.fmean(x[z].values()) - total) ** 2 for z in r.SIZES)
    return tuple(100 * v / every for v in (client, size, every - client - size))


def nested(x):
    """(two clients of the same size, two clients of different sizes) when every client has one size."""
    p = [(z, v) for z in r.SIZES for v in x[z].values()]
    pairs = list(itertools.combinations(p, 2))
    return st.fmean(abs(a[1] - b[1]) for a, b in pairs if a[0] == b[0]), st.fmean(abs(a[1] - b[1]) for a, b in pairs if a[0] != b[0])


def error(real, guess):
    return st.fmean(abs(v - guess[z][i]) for z in r.SIZES for i, v in real[z].items())


def seeds(data, d, condition, method, cell, how, predicted=False):
    """HOW applied to every seed: list of five results, None for a collapsed run."""
    x = [(data.predicted if predicted else data.damage)(d, s, condition, method, cell) for s in r.SEEDS]
    return [None if v is None else how(v) for v in x]


def errors(data, d, condition, method, cell):
    x = [(data.damage(d, s, condition, method, cell), data.predicted(d, s, condition, method, cell)) for s in r.SEEDS]
    return [None if a is None else error(a, b) for a, b in x]


def column(x, i):
    return [None if v is None else v[i] for v in x]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    data = Clients(path / 'ids-clients.zip', path / 'ids-deep.zip')
    show = lambda name, x: print(f'    {name:44}', r.text(x), f.stays(x))
    whole = lambda x, i: ' '.join('-' if v is None else f'{v[i]:.0f}' for v in x)
    for c in ('HOMO', 'HS'):
        for cell in f.CELLS:
            for d in r.DATASETS:
                x, p = seeds(data, d, c, 'FedAvg', cell, crossed), seeds(data, d, c, 'FedAvg', cell, parts)
                print(f'{c} FedAvg {cell} {d}  (variation: client {whole(p, 0)} | size {whole(p, 1)} | rest {whole(p, 2)} %)')
                show('same client, two sizes', column(x, 0))
                show('same size, two clients', column(x, 1))
                show('clients minus sizes', o.minus(column(x, 1), column(x, 0)))
    for c in ('HM', 'HSM'):
        for cell in f.CELLS:
            for d in r.DATASETS:
                for m in METHODS:
                    x, e = seeds(data, d, c, m, cell, nested), errors(data, d, c, m, cell)
                    print(f'{c} {m} {cell} {d}')
                    show('two clients of the same size', column(x, 0))
                    show('two clients of different sizes', column(x, 1))
                    show('different minus same', o.minus(column(x, 1), column(x, 0)))
                    print('    error of the prediction', ' '.join('-' if v is None else f'{v:.1f}' for v in e))
                    if max(v for v in e if v is not None) <= LIMIT:
                        x, p = seeds(data, d, c, m, cell, crossed, True), seeds(data, d, c, m, cell, parts, True)
                        print(f'    PREDICTED, every client with every size (variation: client {whole(p, 0)} | size {whole(p, 1)} | rest {whole(p, 2)} %)')
                        show('same client, two sizes', column(x, 0))
                        show('same size, two clients', column(x, 1))
                        show('clients minus sizes', o.minus(column(x, 1), column(x, 0)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
