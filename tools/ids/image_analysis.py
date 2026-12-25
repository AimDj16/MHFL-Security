"""Registered analysis of the image grid (IMG-POLICY-v1.1), from the img-results.zip written by image_read.py.

  python image_analysis.py [img-results.zip] [--out FOLDER]

Written and pushed before any damage of the image grid was read (progress and collapse lists were known). Measures, windows, signs and wording are those
registered for images; where the IDS analysis chose something later, the same definition is used here and called exploratory.
Damage = attacked against clean in the same seed, percentage points, positive = harm, rounds 65-96, sizes first, then seeds.
  main measure  macro-F1 drop; for the targeted and the boosted flip the rise of the source-to-target rate
  clear         all five seeds agree in sign and the 95 percent t interval excludes zero (no significance test)
  strength      a clear result repeated without each seed: strong 5 of 5, moderate 3 or 4, weak 0 to 2
  collapsed     two values, IMAGE192_POLICY_v1.1: the smallest and the largest difference. The low value carries the last score
                forward, the high value is macro-F1 zero (or every source image called the target). Never dropped silently
  weak model    a size whose clean macro-F1 in rounds 65-96 is below 30 percent in any seed. It stays in every average; the
                contrast is repeated without that size
Writes img-summary.txt and img-contrasts.csv.
"""
import argparse
import csv
import io
import json
import statistics as st
import sys
from pathlib import Path
from zipfile import ZipFile

CONFIG = Path(__file__).resolve().parents[2] / 'configs/studies/images'
SEEDS, SIZES, DATASETS = (42, 211, 307, 509, 701), ('small', 'medium', 'large'), ('cifar10', 'fashion-mnist')
SHARED, SERVER = ('HeteroFL', 'FedRolex', 'ClusterFedAvg'), ('FedDF', 'DCFL-S4')
IMPACT, LATER = range(65, 97), range(161, 193)
MAIN = ('label_random-30', 'sign_flip-30', 'label_targeted-30', 'gaussian-30')          # the four main attacks of policy v1.1
SHARES = ('label_random-20', 'label_random-10', 'sign_flip-20', 'sign_flip-10')
CELLS = (*MAIN, *SHARES, 'boosted_target-30')
T95 = {4: 3.182, 5: 2.776}
WEAK, GROWN = 30., 10.
SERIES = ('f1', 'st', 'sr', 'norm')


def targeted(cell):
    return cell.startswith(('label_targeted', 'boosted_target'))


class Runs:
    def __init__(self, path):
        with ZipFile(path) as z:
            rows = csv.reader(io.StringIO(z.read('img-rounds.csv').decode('utf-8'), newline=''))
            head = next(rows)
            first = {s: head.index(f'{s}_000') for s in SERIES}
            self.v = {(r[0], int(r[1]), *r[2:6]): dict(last=int(r[6]), **{s: [float(x) if x else None for x in r[a:a + 193]] for s, a in first.items()})
                      for r in rows}
            self.runs = {(r['dataset'], int(r['seed']), r['condition'], r['method'], r['cell']): r
                         for r in csv.DictReader(io.StringIO(z.read('img-runs.csv').decode('utf-8'), newline=''))}

    def level(self, d, seed, condition, method, cell, size, window=IMPACT, series='f1', fill=None):
        """Window mean in percent. FedAvg stands for the FedAvg run of that size. None: missing, or collapsed and no fill."""
        got = self.v.get((d, seed, condition, f'FedAvg-{size.title()}' if method == 'FedAvg' else method, cell, size))
        if got is None or (got['last'] < max(window) and fill is None):
            return None
        gone = got[series][got['last']] if fill == 'low' else 100. if series == 'st' else 0.
        return st.fmean(got[series][r] if r <= got['last'] else gone for r in window)

    def damage(self, d, seed, condition, method, cell, sizes=SIZES, window=IMPACT, series=None, fill=None, relative=False):
        series, out = series or ('st' if targeted(cell) else 'f1'), []
        for size in sizes:
            hit = self.level(d, seed, condition, method, cell, size, window, series, fill)
            clean = self.level(d, seed, condition, method, 'clean', size, window, series)
            if hit is None or clean is None:
                return None
            out.append(hit - clean if series == 'st' else 100 * (clean - hit) / clean if relative else clean - hit)
        return st.fmean(out)

    def gap(self, d, seed, condition, method, cell):
        """Damage of the worst size minus damage of the best size (exploratory, as for IDS)."""
        x = [self.damage(d, seed, condition, method, cell, (s,)) for s in SIZES]
        return None if None in x else max(x) - min(x)

    def weak(self, d, condition, method, size):
        x = [self.level(d, s, condition, method, 'clean', size) for s in SEEDS]
        return any(v is not None and v < WEAK for v in x)


def contrast(runs, d, cell, terms, fill=None, **how):
    """One value per seed. terms: (weight, condition, method). fill='low' gives the smallest difference, 'high' the largest."""
    other, out = dict(low='high', high='low'), []
    for s in SEEDS:
        x = [(w, runs.damage(d, s, c, m, cell, fill=fill and (fill if w > 0 else other[fill]), **how)) for w, c, m in terms]
        out.append(None if any(v is None for _, v in x) else sum(w * v for w, v in x))
    return out


def interval(x):
    mean, half = st.fmean(x), T95[len(x)] * st.stdev(x) / len(x) ** .5
    return mean, mean - half, mean + half


def clear(x):
    _, low, high = interval(x)
    return (min(x) > 0 and low > 0) or (max(x) < 0 and high < 0)


def strength(x):
    kept = sum(clear(x[:i] + x[i + 1:]) for i in range(5))
    return f"{'strong' if kept == 5 else 'moderate' if kept > 2 else 'weak'} {kept}/5"


def verdict(x):
    if None in x:
        return 'incomplete'
    return ('MORE, ' if x[0] > 0 else 'LESS, ') + strength(x) if clear(x) else 'no clear direction'


def text(x):
    seeds, kept = ' '.join('     -' if v is None else f'{v:6.1f}' for v in x), [v for v in x if v is not None]
    if len(kept) < 5:
        return f"{f'{st.fmean(kept):6.1f}' if kept else '     -'} {f'{len(kept)} seeds only':17} | {seeds} | {verdict(x)}"
    mean, low, high = interval(x)
    return f'{mean:6.1f} [{low:6.1f}, {high:6.1f}] | {seeds} | {verdict(x)}'


H1 = {c: {m: [(1, c, m), (-1, b, 'FedAvg')] for m in SHARED} for c, b in (('HM', 'HOMO'), ('HSM', 'HS'))}
H2 = {c: {m: [(1, c, m), (-1, c, 'ClusterFedAvg')] for m in SERVER} for c in ('HM', 'HSM')}
DATA = [(1, 'HS', 'FedAvg'), (-1, 'HOMO', 'FedAvg')]
BOTH = {m: [(1, 'HSM', m), (-1, 'HS', 'FedAvg'), (-1, 'HM', m), (1, 'HOMO', 'FedAvg')] for m in SHARED}


def strong_sizes(runs, d, terms):
    """The sizes that are not weak in any arm of the contrast."""
    return tuple(s for s in SIZES if not any(runs.weak(d, c, m, s) for _, c, m in terms))


def lines(runs, name, d, cell, terms, found, label):
    """The contrast, and where needed its two values with collapsed runs and its value without weak sizes."""
    x = contrast(runs, d, cell, terms)
    out = [f'{d:14}{cell:19}{name:24}' + text(x)]
    found.append([label, name, d, cell, 'main measure', *x, verdict(x)])
    if None in x:
        both = [contrast(runs, d, cell, terms, fill) for fill in ('low', 'high')]
        if not any(None in y for y in both):
            for word, y in zip(('smallest', 'largest'), both):
                out.append(f"{'':33}{'  ' + word:24}" + text(y))
                found.append([label, name, d, cell, word, *y, verdict(y)])
            if st.fmean(both[0]) * st.fmean(both[1]) < 0:
                out.append(f"{'':33}  direction undecided: it depends on how collapsed runs are counted")
    kept = strong_sizes(runs, d, terms)
    if len(kept) < 3 and kept:
        y = contrast(runs, d, cell, terms, sizes=kept)
        out.append(f"{'':33}{'  only ' + '+'.join(kept):24}" + text(y))
        found.append([label, name, d, cell, 'without weak sizes', *y, verdict(y)])
    elif not kept:
        out.append(f"{'':33}  every size is weak in one of the two arms")
    return out


def exploded(runs, key):
    """First size whose received model is GROWN times longer than in the clean run of the same round, until the stop."""
    d, s, c, m, _ = key
    first = {}
    for size in SIZES:
        a, b = runs.v.get((*key, size)), runs.v.get((d, s, c, m, 'clean', size))
        if a is None or b is None:
            continue
        over = [a['norm'][r] > GROWN * b['norm'][r] for r in range(1, a['last'] + 1)]
        if over and over[-1]:
            first[size] = len(over) - over[::-1].index(False) + 1 if False in over else 1
    return first


def prediction(runs):
    """IMG-COLLAPSE-PREDICTION-v1, as written on 24 December before seeds 509 and 701 had started."""
    stopped = [k for k, r in runs.runs.items() if r['collapse_round']]
    out = [f'{len(stopped)} collapsed runs']
    for k in sorted(stopped):
        first = exploded(runs, k)
        order = ', '.join(f'{s} from round {r}' for s, r in sorted(first.items(), key=lambda v: v[1])) or 'no size passed the limit'
        out.append(f"  {' '.join(map(str, k)):52} round {runs.runs[k]['collapse_round']:>3}   {order}")
    out.append('Sign flip 30 percent, HSM, ten runs per seed (five methods, two datasets):')
    said = {42: 'not predicted, values known before', 211: 'not predicted, values known before', 307: 'none (not a blind prediction)',
            509: 'open', 701: 'at least one, Large first'}
    for s in SEEDS:
        done = [k for k in runs.runs if k[1:3] == (s, 'HSM') and k[4] == 'sign_flip-30']
        out.append(f'  seed {s}: {sum(k in stopped for k in done)} of {len(done)} read runs collapsed. Predicted: {said[s]}')
    done = [k for k in runs.runs if k[2] == 'HS' and k[4] == 'sign_flip-30']
    out.append(f'  same-size FedAvg (HS), all seeds: {sum(k in stopped for k in done)} of {len(done)} collapsed. Predicted: none')
    return out + [f'"From round" is exploratory: the model that clients receive is more than {GROWN:.0f} times longer than in the clean run.']


def luck(table):
    """Clear contrasts, and how many stay clear on average when whole seeds change sign (32 patterns, as for IDS)."""
    full, n = [x for x in table if None not in x], 0
    for k in range(32):
        n += sum(clear([v * (-1 if k >> i & 1 else 1) for i, v in enumerate(x)]) for x in full)
    return f'{sum(map(clear, full))} of {len(full)} complete contrasts clear, about {n / 32:.1f} expected by luck' if full else 'nothing complete'


def report(runs, planned):
    out, found = ['IMAGE GRID, REGISTERED ANALYSIS (IMG-POLICY-v1.1). Percentage points, positive = more damage.', ''], []
    out += [f'{len(runs.runs)} of {planned} runs read.']
    for s in SEEDS:
        out.append(f'  seed {s}: {sum(k[1] == s and k[4] in ("clean", *MAIN, *SHARES) for k in runs.runs)} of 288 main runs')
    out += ['', '=== COLLAPSED RUNS AND THE PREDICTION ===', *prediction(runs)]
    arms = [('HOMO', 'FedAvg'), ('HS', 'FedAvg')] + [(c, m) for c in ('HM', 'HSM') for m in (*SHARED, *SERVER)]
    out += ['', '=== CLEAN macro-F1, rounds 65-96: mean of the seeds, (lowest seed) ===', f"{'':36}{'small':>16}{'medium':>16}{'large':>16}"]
    for d in DATASETS:
        for c, m in arms:
            line = f'{d:14}{c:6}{m:16}'
            for size in SIZES:
                x = [v for s in SEEDS if (v := runs.level(d, s, c, m, 'clean', size)) is not None]
                line += f"{f'{st.fmean(x):.1f} ({min(x):.1f})' + ('*' if min(x) < WEAK else ' ') if x else '-':>16}"
            out.append(line)
    out.append('* weak model: below 30 percent in at least one seed. Small damage there is no robustness.')
    for title, how in (('DAMAGE in the main measure, mean of the sizes', {}), ('DAMAGE as percent of the clean macro-F1', dict(series='f1', relative=True)),
                       ('DAMAGE LEFT in rounds 161-192, main measure', dict(window=LATER))):
        out += ['', f'=== {title}. Mean of the finished seeds, (number of seeds if not five) ===', f"{'':36}" + ''.join(f'{c:>19}' for c in CELLS)]
        for d in DATASETS:
            for c, m in arms:
                line = f'{d:14}{c:6}{m:16}'
                for cell in CELLS:
                    x = [v for s in SEEDS if (v := runs.damage(d, s, c, m, cell, **how)) is not None]
                    line += f"{f'{st.fmean(x):.1f}' + ('' if len(x) == 5 else f' ({len(x)})') if x else '-':>19}"
                out.append(line)
    head = f"{'':57}{'mean and 95% interval':25}  {' '.join(f'{s:>6}' for s in SEEDS)}"
    parts = [(f'H1, {c}: mixed sizes minus FedAvg of the same sizes ({w})', {m: t for m, t in H1[c].items()}, f'H1 {c}') for c, w in (('HM', 'MAIN'), ('HSM', 'secondary'))]
    parts += [(f'H2, {c}: server training minus ClusterFedAvg ({w})', H2[c], f'H2 {c}') for c, w in (('HM', 'MAIN'), ('HSM', 'secondary'))]
    parts += [('Non-IID minus IID data, FedAvg (secondary)', {'HS - HOM': DATA}, 'data'), ('Both kinds together minus their sum (secondary)', BOTH, 'combined')]
    tally = {}
    for title, methods, label in parts:
        out += ['', f'=== {title} ===', head]
        for cell in CELLS:
            for d in DATASETS:
                for m, terms in methods.items():
                    out += lines(runs, m, d, cell, terms, found, label)
                    if cell in MAIN:
                        tally.setdefault(label, []).append(contrast(runs, d, cell, terms))
    out += ['', '=== HOW MANY ARE CLEAR, the four main attacks at 30 percent ===']
    out += [f'{k:10}' + luck(v) for k, v in tally.items()] + [f"{'main H1+H2':10} " + luck(tally['H1 HM'] + tally['H2 HM'])]
    out += ['', '=== DO THE FIVE IDS MESSAGES HOLD? The same comparisons as in IDS_SUMMARY.md ===', head]
    spread = lambda d, c, m, cell: [runs.gap(d, s, c, m, cell) for s in SEEDS]
    minus = lambda a, b: [None if None in p else p[0] - p[1] for p in zip(a, b)]
    for d in DATASETS:
        rows = [('1 data, sign flip 30', contrast(runs, d, 'sign_flip-30', DATA))]
        rows += [(f'2 {m}, {cell[:-3]}', contrast(runs, d, cell, H1['HM'][m])) for cell in MAIN[:3] for m in SHARED]
        rows += [(f'3 ClusterFedAvg HSM-HS, sign flip {p}', contrast(runs, d, f'sign_flip-{p}', H1['HSM']['ClusterFedAvg'])) for p in (30, 20)]
        rows += [(f'4 size gap, sign flip {p}', minus(spread(d, 'HSM', 'ClusterFedAvg', f'sign_flip-{p}'), spread(d, 'HS', 'FedAvg', f'sign_flip-{p}'))) for p in (30, 20)]
        rows += [(f'4 left 161-192, sign flip {p}', contrast(runs, d, f'sign_flip-{p}', H1['HSM']['ClusterFedAvg'], window=LATER)) for p in (30, 20)]
        rows += [(f'5 {m}, random flip 30', contrast(runs, d, 'label_random-30', H2['HM'][m])) for m in SERVER]
        for name, x in rows:
            out.append(f'{d:14}{name:43}' + text(x))
            found.append(['message', name, d, '', '', *x, verdict(x)])
    out += ['', '=== PLACEMENT TEST (supplementary): three attackers, all Large or all Small, HM ===', head]
    for d in DATASETS:
        for m in ('HeteroFL', 'ClusterFedAvg', 'FedRolex'):
            for kind in ('label_random', 'sign_flip'):
                got = {w: [runs.damage(d, s, 'HM', m, f'{kind}-10{w}') for s in SEEDS] for w in ('-large', '-small', '')}
                for name, x in (('all Large - all Small', minus(got['-large'], got['-small'])), ('all Large - balanced', minus(got['-large'], got[''])),
                                ('all Small - balanced', minus(got['-small'], got['']))):
                    out.append(f"{d:14}{f'{m} {kind}, {name}':52}" + text(x))
                    found.append(['placement', f'{m} {name}', d, kind, '', *x, verdict(x)])
    out += ['', '=== BOOSTED minus plain targeted flip (supplementary), rise of the source-to-target rate ===', head]
    for d in DATASETS:
        for c, m in arms:
            x = minus(*([runs.damage(d, s, c, m, cell) for s in SEEDS] for cell in ('boosted_target-30', 'label_targeted-30')))
            out.append(f"{d:14}{c + ' ' + m:43}" + text(x))
            found.append(['boosted - plain', m, d, c, '', *x, verdict(x)])
    return '\n'.join(out) + '\n', found


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('file', type=Path, nargs='?', default=Path.home() / 'MHFL-IMAGE-ANALYSIS/img-results.zip')
    p.add_argument('--out', type=Path)
    args = p.parse_args(argv)
    out = args.out or args.file.parent
    planned = json.loads((CONFIG / 'IMG-GRID-v1.json').read_text(encoding='utf8'))['runs']['total']
    page, found = report(Runs(args.file), planned)
    (out / 'img-summary.txt').write_text(page, encoding='utf-8')
    with (out / 'img-contrasts.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['group', 'contrast', 'dataset', 'cell', 'version', *(f'seed_{s}' for s in SEEDS), 'direction'])
        w.writerows(found)
    print('Written:', out / 'img-summary.txt', 'and', out / 'img-contrasts.csv')
    return 0


if __name__ == '__main__':
    sys.exit(main())
