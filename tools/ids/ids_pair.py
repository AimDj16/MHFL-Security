"""5G-NIDD macro-F1 results with and without the pair UDPFlood and Benign. Correction after the freeze, 26 December 2026.

  python ids_pair.py [ids-deep.zip ids-values.csv]      default: MHFL-IDS-ANALYSIS in the user folder. Prints Markdown

Why: 98 percent of the UDPFlood rows of the development split are equal to Benign rows in every feature except Offset, which is a
position in the recording file (check_5g_pattern.py). The registered macro-F1 over nine classes stays the main number. Beside it
stands macro-F1 over the seven other classes, from recall and precision of all rows of rounds 65-96 together (ids-classes.csv).
Everything is shown, also where the second number looks better. Rows are the attacked run against its clean run of the same seed.
"""
import csv
import io
import statistics as st
import sys
from pathlib import Path
from zipfile import ZipFile

from ids_robustness import MIXED, SAME, SEEDS, SIZES, T

PAIR, SERVER = ('UDPFlood', 'Benign'), ('FedDF', 'DCFL-S4')
CELLS = {**{f'sign_flip-{p}': f'Sign flip {p} %' for p in (30, 20, 10)}, **{f'label_random-{p}': f'Random flip {p} %' for p in (30, 20, 10)},
         'gaussian-30': 'Gaussian 30 %', 'label_targeted-30': 'UDPFlood to SYNFlood 30 %',
         **{f'label_toward_benign-{p}': f'Flip to Benign {p} %' for p in (30, 20, 10)}, 'boosted_target-30': 'Boosted flip 30 %'}
DATA = {'HS - HOM': [(1, 'HS', 'FedAvg'), (-1, 'HOMO', 'FedAvg')]}
H1 = {f'{c}, {m}': [(1, c, m), (-1, b, 'FedAvg')] for c, b in (('HM', 'HOMO'), ('HSM', 'HS')) for m in MIXED}
H2 = {f'{c}, {m}': [(1, c, m), (-1, c, 'ClusterFedAvg')] for c in ('HM', 'HSM') for m in SERVER}


def scores(rows, drop=()):
    """macro-F1 in percent per (seed, condition, method, cell, size) from class recall and precision, without the dropped classes."""
    out = {}
    for r in rows:
        if r['dataset'] == '5g-nidd' and r['class'] not in drop:
            a, b = float(r['recall']), float(r['precision'])
            out.setdefault((int(r['seed']), r['condition'], r['method'], r['cell'], r['size']), []).append(2 * a * b / (a + b) if a + b else 0.)
    return {k: st.fmean(v) for k, v in out.items()}


def loss(s, seed, condition, method, cell, sizes=SIZES):
    x = []
    for size in sizes:
        m = SAME[size] if method == 'FedAvg' else method
        clean, hit = s.get((seed, condition, m, 'clean', size)), s.get((seed, condition, m, cell, size))
        if clean is None or hit is None:
            return None
        x.append(clean - hit)
    return st.fmean(x)


def contrast(s, cell, terms):
    out = []
    for seed in SEEDS:
        x = [(w, loss(s, seed, c, m, cell)) for w, c, m in terms]
        out.append(None if any(v is None for _, v in x) else sum(w * v for w, v in x))
    return out


def gap(s, cell):
    """Worst size minus best size: ClusterFedAvg in HSM against FedAvg in HS."""
    out = []
    for seed in SEEDS:
        x = [[loss(s, seed, c, m, cell, (z,)) for z in SIZES] for c, m in (('HSM', 'ClusterFedAvg'), ('HS', 'FedAvg'))]
        out.append(None if any(None in y for y in x) else (max(x[0]) - min(x[0])) - (max(x[1]) - min(x[1])))
    return out


def clear(x):
    half = T[len(x)] * st.stdev(x) / len(x) ** .5
    low, high = st.fmean(x) - half, st.fmean(x) + half
    return low, high, (min(x) > 0 and low > 0) or (max(x) < 0 and high < 0)


def text(x):
    if None in x:
        return 'collapsed runs', None
    low, high, yes = clear(x)
    line = f'{st.fmean(x):+.1f} [{low:.1f}, {high:.1f}]'
    if yes:
        kept = sum(clear(x[:i] + x[i + 1:])[2] for i in range(5))
        line = f"**{line}** {'strong' if kept == 5 else 'moderate' if kept > 2 else 'weak'} {kept}/5"
    return line + '<br>' + ' '.join(f'{v:+.1f}' for v in x), yes


def report(registered, rows):
    nine, seven = scores(rows), scores(rows, PAIR)
    out, count, moved, pooled = [], [], [], 0
    apart = max(abs(nine[k] - v) for k, v in registered.items() if k in nine)
    for title, groups in (('Non-IID against IID data, FedAvg', DATA), ('H1: mixed sizes against the same size', H1), ('H2: server training against ClusterFedAvg', H2)):
        out += [f'\n## {title}\n', '| Attack | Contrast | macro-F1, all nine classes (main number) | Without UDPFlood and Benign | Changes? |', '|---|---|---|---|---|']
        for cell, name in CELLS.items():
            for label, terms in groups.items():
                a, b = (contrast(s, cell, terms) for s in (registered, seven))
                (ta, ya), (tb, yb) = text(a), text(b)
                both, note = contrast(nine, cell, terms), '' if ya == yb else 'no longer clear' if ya else 'becomes clear'
                if ya is not None:
                    moved.append(abs(st.fmean(both) - st.fmean(a)))
                    if note and clear(both)[2] == yb:
                        note, pooled = note + ' (also with all nine classes, rounds taken together)', pooled + 1
                if ya is not None:
                    count.append((ya, yb, st.fmean(a) * st.fmean(b) < 0))
                out.append(f"| {name} | {label} | {ta} | {tb} | {note} |")
    out += ['\n## Gap between the worst and the best size, ClusterFedAvg in HSM against FedAvg in HS (exploratory)\n',
            '| Attack | All nine classes | Without UDPFlood and Benign |', '|---|---|---|']
    for cell in ('sign_flip-30', 'sign_flip-20', 'sign_flip-10', 'label_random-30'):
        out.append(f'| {CELLS[cell]} | {text(gap(registered, cell))[0]} | {text(gap(seven, cell))[0]} |')
    same = sum(a == b for a, b, _ in count)
    head = [f'{len(count)} complete contrasts: {sum(a for a, _, _ in count)} clear with the pair, {sum(b for _, b, _ in count)} without it. {same} keep their status. '
            f'{sum(t and (a or b) for a, b, t in count)} clear ones change their sign.',
            f'Check of the method: macro-F1 of all nine classes from the same table differs from the registered one by at most {max(moved):.1f} '
             f'points in a contrast and {apart:.1f} in a single model, because the registered one averages rounds and this one takes them together. '
             f'{pooled} of the {len(count) - same} changes come from that and not from the pair.']
    return '\n'.join(head + out)


def main(argv):
    base = Path.home() / 'MHFL-IDS-ANALYSIS'
    deep, values = argv or (base / 'ids-deep.zip', base / 'ids-values.csv')
    with ZipFile(deep) as z:
        rows = list(csv.DictReader(io.StringIO(z.read('ids-classes.csv').decode('utf-8'))))
    with open(values, newline='', encoding='utf-8') as f:
        registered = {(int(r['seed']), r['condition'], r['method'], r['cell'], r['size']): float(r['macro_f1_impact'])
                      for r in csv.DictReader(f) if r['dataset'] == '5g-nidd' and r['macro_f1_impact']}
    print(report(registered, rows))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1:])
