"""Question C4: do data heterogeneity and mixed model sizes add up? Registered secondary.

  python ids_combined.py [FOLDER or ids-clients.zip]      default: MHFL-IDS-ANALYSIS in the user folder

Combined effect = (HSM - HS) - (HM - HOM) of the damage, per seed. Zero: the two kinds simply add up.
Prints for every attack and share: each method and their average, in percentage points and relative to the clean score;
both kinds against neither; the ToN-IoT cells with collapsed runs, counted low and high; how many clear results luck would
give; and which averaged conclusions depend on FedRolex.
"""
import sys
from pathlib import Path

import ids_rounds as r

MAIN = ('sign_flip', 'label_random', 'label_toward_benign')
CELLS = [f'{a}-{p}' for a in MAIN for p in (10, 20, 30)] + ['boosted_target-30', 'label_targeted-30', 'gaussian-30']
ROWS = [(m, (m,)) for m in r.MIXED] + [('average of the three', r.MIXED)]
UNSTABLE = {42: 'Medium in HSM ClusterFedAvg', 509: 'Small in HOM and in HM ClusterFedAvg'}      # 5G-NIDD, IDS-ANALYSIS-v1


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path.home() / 'MHFL-IDS-ANALYSIS'
    runs = r.Runs(path / 'ids-clients.zip' if path.is_dir() else path)
    print('Columns: mean [95 % interval] in pp | seeds', ' '.join(map(str, r.SEEDS)), '| direction | mean relative to the clean score, direction')
    single = []
    for d in r.DATASETS:
        for cell in CELLS:
            print(f'\n{d} {cell}: combined effect')
            for name, methods in ROWS:
                x, share = (runs.contrast('combined', d, cell, methods, relative=q) for q in (False, True))
                single += [x] * (len(methods) == 1)
                print(f'  {name:22}{r.text(x)}' + ('' if None in x else f' | relative {r.interval(share)[0]:6.1f} %, {r.verdict(share)}'))
            print(f"  {'both against neither':22}{r.text(runs.contrast('HSM-HOM', d, cell))}")

    print('\n5G-NIDD, clear combined effects without the seed that has an unstable clean model')
    for cell in CELLS:
        for name, methods in ROWS:
            x = runs.contrast('combined', '5g-nidd', cell, methods)
            if r.verdict(x) in ('MORE', 'LESS'):
                kept = {s: [v for t, v in zip(r.SEEDS, x) if t != s] for s in UNSTABLE}
                print(f'  {cell:24}{name:22}{r.interval(x)[0]:6.1f} | ' + ' | '.join(f'without {s}: {r.interval(v)[0]:6.1f}' for s, v in kept.items()))

    print('\nToN-IoT, sign flip, collapsed runs counted low (last score carried forward) and high (macro-F1 zero)')
    for cell in ('sign_flip-20', 'sign_flip-30'):
        for m in r.MIXED:
            for sizes, label in ((r.SIZES, 'all sizes'), (('large',), 'Large only')):
                for fill in ('low', 'high'):
                    x = runs.contrast('combined', 'ton-iot', cell, (m,), sizes=sizes, fill=fill)
                    print(f'  {cell} {m:14}{label:11}{fill:5}', 'Small and Medium were not scored' if None in x else r.text(x))

    n, clear, mean, counts = r.luck(single)
    print(f'\nLuck: {clear} of {n} complete contrasts are clear. Flipping the sign of whole seeds gives {mean:.1f} on average; all 32: {counts}')

    print('\nAveraged conclusions that change when FedRolex is left out')
    total = same = 0
    for kind in ('HM-HOM', 'HSM-HS', 'combined'):
        for d in r.DATASETS:
            for cell in CELLS:
                x, y, z = (runs.contrast(kind, d, cell, m) for m in (r.MIXED, ('HeteroFL', 'ClusterFedAvg'), ('FedRolex',)))
                if None in x:
                    continue
                total += 1
                if r.verdict(x) == r.verdict(y):
                    same += 1
                    continue
                for label, v in (('with', x), ('without', y), ('alone', z)):
                    print(f"  {f'{kind} {d} {cell}' if label == 'with' else '':44}{label:8}{r.text(v)}")
    print(f'  {same} of {total} averaged comparisons keep their verdict')
    return 0


if __name__ == '__main__':
    sys.exit(main())
