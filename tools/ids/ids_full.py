"""Every registered H1 and H2 contrast in full, and question A4: do they depend on rounds 65-96?

  python ids_full.py [FOLDER or ids-clients.zip] [OUTPUT.md]

H1: HM - HOM and HSM - HS for HeteroFL, FedRolex, ClusterFedAvg. H2: FedDF and DC-FL minus ClusterFedAvg, in HM and in HSM.
All attacks and shares, clear or not. Collapsed runs: smallest and largest difference (IDS-COLLAPSE-v1).
A4 repeats every contrast, HS - HOM and the combined effect included, in rounds 33-64 and 89-96. A check only: a result that is
clear only in a check window is counted but never used.
"""
import collections
import statistics as st
import sys
from pathlib import Path

import ids_rounds as r

CELLS = [f'{a}-{p}' for a in ('sign_flip', 'label_random', 'label_toward_benign') for p in (30, 20, 10)]
CELLS += ['boosted_target-30', 'label_targeted-30', 'gaussian-30']
WINDOWS = {'65-96': r.IMPACT, '33-64': range(33, 65), '89-96': range(89, 97)}
SERVER = ('DCFL-S4', 'FedDF')
CONTRASTS = [('H1 HM - HOM', r.MIXED, lambda m: {('HM', m): 1, ('HOMO', 'FedAvg'): -1}),
             ('H1 HSM - HS', r.MIXED, lambda m: {('HSM', m): 1, ('HS', 'FedAvg'): -1}),
             ('H2 HM', SERVER, lambda m: {('HM', m): 1, ('HM', 'ClusterFedAvg'): -1}),
             ('H2 HSM', SERVER, lambda m: {('HSM', m): 1, ('HSM', 'ClusterFedAvg'): -1}),
             ('HS - HOM', ('FedAvg',), lambda m: {('HS', 'FedAvg'): 1, ('HOMO', 'FedAvg'): -1}),
             ('combined', r.MIXED, lambda m: {('HSM', m): 1, ('HS', 'FedAvg'): -1, ('HM', m): -1, ('HOMO', 'FedAvg'): 1})]
CLEAR = ('MORE', 'LESS')


def values(runs, d, cell, terms, window=r.IMPACT, bound=None):
    """One value per seed. bound: None, 'low' (smallest possible difference) or 'high' (largest)."""
    other = dict(low='high', high='low').get(bound)
    out = []
    for s in r.SEEDS:
        x = [runs.damage(d, s, c, m, cell, window, fill=bound if w > 0 else other) for (c, m), w in terms.items()]
        out.append(None if None in x else sum(w * v for w, v in zip(terms.values(), x)))
    return out


def stays(x):
    """In how many of the five leave-one-out repeats a clear result stays clear."""
    if r.verdict(x) not in CLEAR:
        return ''
    kept = 0
    for i in range(5):
        _, low, high = r.interval(x[:i] + x[i + 1:])
        kept += low > 0 if r.verdict(x) == 'MORE' else high < 0
    return f'{kept} of 5'


def unstable(d, name, method):
    """5G-NIDD seed with an unstable clean model in one of the two arms (IDS-ANALYSIS-v1)."""
    if d != '5g-nidd':
        return None
    return {'H1 HM - HOM': 509, 'H2 HM': 509, 'H2 HSM': 42}.get(name, 42 if (name, method) == ('H1 HSM - HS', 'ClusterFedAvg') else None)


def number(v):
    return f'{v:.1f}'.replace('-0.0', '0.0')


def row(first, x, more=''):
    got = [v for v in x if v is not None]
    if len(got) == 5:
        mean, low, high = r.interval(x)
        middle = f'{mean:+.1f} [{number(low)}, {number(high)}]'
        word = {'MORE': '**more**', 'LESS': '**less**'}.get(r.verdict(x), 'no clear direction')
    else:
        middle, word = f'{len(got)} seeds, no interval', 'collapsed runs'
    return f"| {first} | {middle} | {', '.join('-' if v is None else number(v) for v in x)} | {word} | {stays(x)} | {more} |"


def report(runs):
    out = ['# Every registered H1 and H2 contrast', '', 'Written by `tools/ids/ids_full.py`. Damage difference in pp, rounds 65-96. '
           'Main setting: 30 %, HM. Everything else is registered secondary. The two flips to Benign use evasion, all others macro-F1.',
           '"Stays clear": repeats without one seed in which a clear result stays clear. DC-FL is our own method.', '']
    for name, methods, make in CONTRASTS[:4]:
        for d in r.DATASETS:
            out += [f"## {name}, {dict(zip(r.DATASETS, ('5G-NIDD', 'ToN-IoT')))[d]}", '',
                    '| Attack | Method | Mean [95 % interval] | Seeds 42, 211, 307, 509, 701 | Direction | Stays clear | Mean without the unstable seed |',
                    '|---|---|---|---|---|---|---|']
            for cell in CELLS:
                for m in methods:
                    label = f"{cell.replace('-', ' ')} % | {m.replace('DCFL-S4', 'DC-FL')}"
                    x, seed = values(runs, d, cell, make(m)), unstable(d, name, m)
                    out.append(row(label, x, f'{number(st.fmean(v for s, v in zip(r.SEEDS, x) if s != seed))} (without {seed})' if seed else ''))
                    if None in x:
                        for bound, word in (('low', 'smallest'), ('high', 'largest')):
                            y = values(runs, d, cell, make(m), bound=bound)
                            out.append(f'| {label}, {word} | not available: Small and Medium not scored | | | | |' if None in y else row(f'{label}, {word}', y))
            out.append('')
    return '\n'.join(out)


def windows(runs):
    """[(name, method, dataset, cell, {window: five values})] for every contrast."""
    return [(name, m, d, cell, {w: values(runs, d, cell, make(m), v) for w, v in WINDOWS.items()})
            for name, methods, make in CONTRASTS for m in methods for d in r.DATASETS for cell in CELLS]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    if len(argv) > 1:
        Path(argv[1]).write_text(report(runs), encoding='utf-8')
    table = [q for q in windows(runs) if None not in q[4]['65-96']]
    clear = [q for q in table if r.verdict(q[4]['65-96']) in CLEAR]
    print(f'{len(table)} complete contrasts, {len(clear)} clear in rounds 65-96')
    for w in ('33-64', '89-96'):
        same, turned, opposite = collections.Counter(), [], 0
        for name, m, d, cell, x in clear:
            strength = 'strong' if stays(x['65-96'])[0] == '5' else 'moderate' if stays(x['65-96'])[0] in '34' else 'weak'
            same[strength, r.verdict(x[w]) == r.verdict(x['65-96'])] += 1
            if st.fmean(x[w]) * st.fmean(x['65-96']) < 0:
                turned.append(f"{name} {m} {d} {cell} ({st.fmean(x['65-96']):+.1f} to {st.fmean(x[w]):+.1f})")
            opposite += {r.verdict(x[w]), r.verdict(x['65-96'])} == set(CLEAR)
        only = sum(r.verdict(x[w]) in CLEAR for *_, x in table if r.verdict(x['65-96']) not in CLEAR)
        print(f'\nRounds {w}: still clear', {k: f'{same[k, True]} of {same[k, True] + same[k, False]}' for k in ('strong', 'moderate', 'weak')})
        print(f'  clear in the opposite direction: {opposite}; clear only here: {only}; mean changes sign: {turned}')
    print('\nEvery clear contrast: mean in rounds 65-96 | 33-64 | 89-96 (* clear)')
    for name, m, d, cell, x in clear:
        print(f"  {name:12}{m:14}{d:8}{cell:24}{stays(x['65-96']):8}" + ' | '.join(f"{st.fmean(v):+6.1f}{'*' if r.verdict(v) in CLEAR else ' '}" for v in x.values()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
