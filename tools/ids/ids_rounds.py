"""Damage from the round-by-round file: one definition for every block of the analysis.

ids-rounds.csv is inside ids-clients.zip (ids_clients.py). Damage, measures and wording follow IDS-HYPOTHESES-v1 and
IDS-ANALYSIS-v1: the attacked run against the clean run of the same seed, condition, method and size; sizes first, then seeds.
Collapsed runs follow IDS-COLLAPSE-v1: fill='low' carries the last score forward, fill='high' counts everything as lost.
Without fill, or where a size was never scored, a collapsed run gives None.
"""
import csv
import io
import itertools
import statistics as st
from pathlib import Path
from zipfile import ZipFile

SEEDS = (42, 211, 307, 509, 701)
SIZES = ('small', 'medium', 'large')
DATASETS = ('5g-nidd', 'ton-iot')
SAME = dict(small='FedAvg-Small', medium='FedAvg-Medium', large='FedAvg')
MIXED = ('HeteroFL', 'FedRolex', 'ClusterFedAvg')
IMPACT = range(65, 97)
T95 = {4: 3.182, 5: 2.776}
KINDS = {'HS-HOM': dict(HS=1, HOMO=-1), 'HM-HOM': dict(HM=1, HOMO=-1), 'HSM-HS': dict(HSM=1, HS=-1),
         'HSM-HOM': dict(HSM=1, HOMO=-1), 'combined': dict(HSM=1, HS=-1, HM=-1, HOMO=1)}


def evasion(cell):
    return cell.startswith(('label_toward_benign', 'boosted_target'))


class Runs:
    def __init__(self, path):
        """path: ids-clients.zip or ids-rounds.csv"""
        path, self.v = Path(path), {}
        data = path.read_bytes()
        if path.suffix == '.zip':
            with ZipFile(io.BytesIO(data)) as z:
                data = z.read('ids-rounds.csv')
        lines = csv.reader(io.StringIO(data.decode('utf-8'), newline=''))
        head = next(lines)
        first = head.index('f1_000'), head.index('ev_000')
        for r in lines:
            f1, ev = ([None if x == '' else float(x) for x in r[a:a + 257]] for a in first)
            self.v[r[0], int(r[1]), *r[2:6]] = int(r[6]), f1, ev

    def level(self, d, seed, condition, method, cell, size, window=IMPACT, fill=None, by_evasion=None):
        """Window mean in percent: evasion for the two flips to Benign, macro-F1 for every other cell. FedAvg stands for its size."""
        got = self.v.get((d, seed, condition, SAME[size] if method == 'FedAvg' else method, cell, size))
        if got is None:
            return None
        ev = evasion(cell) if by_evasion is None else by_evasion
        last, values = got[0], got[2 if ev else 1]
        if last < max(window) and fill is None:
            return None
        gone = values[last] if fill == 'low' else 100. if ev else 0.
        return st.fmean(values[r] if r <= last else gone for r in window)

    def damage(self, d, seed, condition, method, cell, window=IMPACT, sizes=SIZES, fill=None, relative=False):
        """Percentage points, positive = harm. relative: percent of what the clean model had (macro-F1, or detected attacks)."""
        ev, out = evasion(cell), []
        for size in sizes:
            hit, clean = (self.level(d, seed, condition, method, c, size, window, fill, ev) for c in (cell, 'clean'))
            if hit is None or clean is None:
                return None
            loss, had = (hit - clean, 100 - clean) if ev else (clean - hit, clean)
            out.append(100 * loss / had if relative else loss)
        return st.fmean(out)

    def contrast(self, kind, d, cell, methods=MIXED, **how):
        """One value per seed. HM and HSM average the given methods, HOM and HS are FedAvg at the same sizes."""
        out = []
        for seed in SEEDS:
            total = 0.
            for condition, weight in KINDS[kind].items():
                x = [self.damage(d, seed, condition, m, cell, **how) for m in (('FedAvg',) if condition in ('HOMO', 'HS') else methods)]
                total = None if total is None or None in x else total + weight * st.fmean(x)
            out.append(total)
        return out


def interval(x):
    mean, half = st.fmean(x), T95[len(x)] * st.stdev(x) / len(x) ** .5
    return mean, mean - half, mean + half


def verdict(x):
    """Registered wording: all five seeds agree in sign and the 95 percent t interval excludes zero."""
    if None in x:
        return 'collapsed runs'
    _, low, high = interval(x)
    return 'MORE' if min(x) > 0 and low > 0 else 'LESS' if max(x) < 0 and high < 0 else 'no clear direction'


def text(x):
    seeds = ' '.join('     -' if v is None else f'{v:6.1f}' for v in x)
    kept = [v for v in x if v is not None]
    if len(kept) < 5:
        return f"{st.fmean(kept) if kept else float('nan'):6.1f} {f'{len(kept)} seeds, no interval':17} | {seeds} | {verdict(x)}"
    mean, low, high = interval(x)
    return f'{mean:6.1f} [{low:6.1f}, {high:6.1f}] | {seeds} | {verdict(x)}'


def luck(table):
    """How many complete contrasts are clear, and how many are clear when the sign of whole seeds is flipped (32 patterns).

    Flipping a seed in all contrasts at once keeps the dependence between contrasts that share runs.
    """
    full = [x for x in table if None not in x]
    count = [sum(verdict([v * s for v, s in zip(x, signs)]) in ('MORE', 'LESS') for x in full)
             for signs in itertools.product((1, -1), repeat=len(SEEDS))]
    return len(full), count[0], st.fmean(count), sorted(count, reverse=True)
