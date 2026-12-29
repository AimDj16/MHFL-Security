"""How long is the update of an attacker compared with an honest one? IDS, targeted flips, FedAvg. Reads saved files, trains nothing.

  python update_size.py [--e6 FOLDER] [--out FOLDER]

Same measure as for the images (TARGETED_ALL_DATASETS.md): in each run, mean length of what the attackers sent divided by the mean length
of the honest updates, rounds 65-96. Exploratory. 5G-NIDD: HTTPFlood to Benign. ToN-IoT: ddos to normal. Plain and boosted, HOMO and HS,
three FedAvg sizes, five seeds: 120 runs. Also: how often a random attacker sent a longer update than a random honest client in the same
round (50 % = no difference). Writes update-size.txt and update-size.csv.
"""
import argparse
import csv
import json
import statistics as st
import sys
from pathlib import Path
from zipfile import ZipFile

SEEDS, METHODS, ROUNDS = (42, 211, 307, 509, 701), ('FedAvg-Small', 'FedAvg-Medium', 'FedAvg'), range(65, 97)
CELLS = {('5g-nidd', 'plain'): ('HttpFlood-v1', 'label_httpflood-30'), ('5g-nidd', 'boosted'): ('HttpFlood-v1', 'boosted_httpflood-30'),
         ('ton-iot', 'plain'): ('Grid-v1', 'label_toward_benign-30'), ('ton-iot', 'boosted'): ('Boost-v1', 'boosted_target-30')}
FACTOR = 100 / 30


def path_of(e6, part, d, s, c, m, cell):
    return Path(e6) / part / f'{d}-{s}' / f'IDS-ATK-{d}-{s}-{c}-{m}-{cell}-results.zip'


def measure(path, boosted):
    with ZipFile(path) as z:
        history = {h['round']: h['clients'] for h in json.loads(z.read('history.json'))}
        members = set(json.loads(z.read('manifest.json'))['attack']['members'])
        files = {n.rsplit('/', 1)[-1]: n for n in z.namelist()}
        ratio, longer = [[], []], []
        for r in ROUNDS:
            sent = {c['client']: c['l2'] for c in history[r]}
            changed = {q['client']: q['sent_l2'] for q in json.loads(z.read(files[f'attack-r{r:03}.json']))['submissions']}
            if set(changed) != (members if boosted else set()):
                raise ValueError(f'{path.name}, round {r}: unexpected changed updates')
            if any(abs(v / sent[i] - FACTOR) > .001 for i, v in changed.items() if sent[i] > 0):
                raise ValueError(f'{path.name}, round {r}: the boost is not {FACTOR:.2f}')
            sent.update(changed)
            bad, good = [v for i, v in sent.items() if i in members], [v for i, v in sent.items() if i not in members]
            if (len(bad), len(good)) != (9, 21):
                raise ValueError(f'{path.name}, round {r}: not 9 attackers and 21 honest clients')
            ratio[0] += bad
            ratio[1] += good
            longer.append(100 * st.fmean((a > b) + .5 * (a == b) for a in bad for b in good))
    return st.fmean(ratio[0]) / st.fmean(ratio[1]), st.fmean(longer)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--e6', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IDS-ANALYSIS')
    args = p.parse_args(argv)
    jobs = [(d, a, c, m, s, path_of(args.e6, part, d, s, c, m, cell))
            for (d, a), (part, cell) in CELLS.items() for c in ('HOMO', 'HS') for m in METHODS for s in SEEDS]
    gone = [j[-1].name for j in jobs if not j[-1].exists()]
    if gone:
        raise SystemExit(f'{len(gone)} of {len(jobs)} runs are not in OneDrive here, for example {gone[0]}')
    rows = []
    for n, (d, a, c, m, s, path) in enumerate(jobs, 1):
        ratio, longer = measure(path, a == 'boosted')
        rows.append(dict(dataset=d, attack=a, condition=c, method=m, seed=s, ratio=round(ratio, 4), attacker_longer_pct=round(longer, 2)))
        if n % 20 == 0:
            print(f'{n} of {len(jobs)} runs read', flush=True)
    out = [f'{len(rows)} of {len(jobs)} runs read', '', 'Attacker update length / honest update length, rounds 65-96, 15 runs per line (3 sizes x 5 seeds)', '',
           f"{'':26}{'mean':>7}{'lowest':>8}{'highest':>9}   attacker longer than honest"]
    for d, a in CELLS:
        for c in ('HOMO', 'HS'):
            q = [r for r in rows if (r['dataset'], r['attack'], r['condition']) == (d, a, c)]
            x, y = [r['ratio'] for r in q], [r['attacker_longer_pct'] for r in q]
            out.append(f'{d:9}{a:9}{c:8}{st.fmean(x):7.2f}{min(x):8.2f}{max(x):9.2f}   {st.fmean(y):5.1f} % ({min(y):.1f} to {max(y):.1f})')
    text = '\n'.join(out) + '\n'
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / 'update-size.txt').write_text(text, encoding='utf-8')
    with (args.out / 'update-size.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print('\n' + text + '\nSend me this text. Also saved in ' + str(args.out / 'update-size.txt'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
