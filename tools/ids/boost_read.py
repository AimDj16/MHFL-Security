"""Compare the boosted targeted flip with the plain toward-Benign flip and the clean run of the same PC.

  python boost_read.py --pc PC02 [--results FOLDER]

Reads only the 30 percent runs of the named PC from MHFL-results. Prints for each run, over rounds 65 to 96 and as the
equal-weight mean of the delivered capacities:
  hidden   share of the source class (UDPFlood or ddos) classified as Benign, in percent
  evasion  registered main measure: rise of the share of all attack rows classified as Benign, attacked minus clean, pp
  F1 drop  clean minus attacked macro-F1, pp
  later    the same evasion rise in rounds 225 to 256, long after the attack stopped
Needs the study Python (numpy) only for the run plan.
"""
import argparse
import gzip
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

CODE = Path(__file__).resolve().parents[2]
IMPACT, LATER = range(65, 97), range(225, 257)
SETS = (('clean', 'IDS-GRID-v1', 'clean'), ('plain', 'IDS-GRID-v1', 'label_toward_benign-30'),
        ('boosted', 'IDS-BOOST-v1', 'boosted_target-30'))


def rates(confusion, source, benign):
    attacks = [i for i in range(len(confusion)) if i != benign]
    total = sum(sum(confusion[i]) for i in attacks)
    return (100 * confusion[source][benign] / sum(confusion[source]),
            100 * sum(confusion[i][benign] for i in attacks) / total)


def read(path, source, benign):
    """Window means of (hidden, evasion, macro-F1), each capacity first, then the mean over capacities."""
    with ZipFile(path) as z, gzip.open(io.BytesIO(z.read('delivered.jsonl.gz')), 'rt', encoding='utf-8') as f:
        rows = [json.loads(line) for line in f]
    out = {}
    for label, window in (('impact', IMPACT), ('later', LATER)):
        means = []
        for c in sorted({r['capacity'] for r in rows}):
            part = [(*rates(r['confusion'], source, benign), 100 * r['macro_f1'])
                    for r in rows if r['capacity'] == c and r['round'] in window]
            if len(part) != len(window):
                raise ValueError(f'{Path(path).name}: {len(part)} of {len(window)} rounds')
            means.append([sum(v) / len(part) for v in zip(*part)])
        out[label] = [sum(v) / len(means) for v in zip(*means)]
    return out


def compare(root, pc, blocks, directions):
    rows, missing = [], []
    for d, seed, condition, method in blocks:
        source, benign = directions[d]['source_id'], directions[d]['target_id']
        got = {}
        for label, folder, cell in SETS:
            path = Path(root) / folder / f'IDS-ATK-{d}-{seed}-{condition}-{method}-{cell}-results.zip'
            if path.exists():
                got[label] = read(path, source, benign)
            else:
                missing.append(path.name)
        if len(got) < 3:
            continue
        clean = got['clean']
        rows.append(dict(name=f'{d} {seed} {condition} {method}', dataset=d,
                         hidden=[got[k]['impact'][0] for k in ('clean', 'plain', 'boosted')],
                         evasion=[got[k]['impact'][1] - clean['impact'][1] for k in ('plain', 'boosted')],
                         drop=[clean['impact'][2] - got[k]['impact'][2] for k in ('plain', 'boosted')],
                         later=[got[k]['later'][1] - clean['later'][1] for k in ('plain', 'boosted')]))
    return rows, missing


def text(rows, missing):
    out = [f"{'':42}{'hidden %':^24}{'evasion rise pp':^18}{'F1 drop pp':^18}{'later evasion pp':^18}",
           f"{'run':42}{'clean':>8}{'plain':>8}{'boost':>8}" + f"{'plain':>9}{'boost':>9}" * 3]
    for r in rows:
        out.append(f"{r['name']:42}" + ''.join(f'{v:8.1f}' for v in r['hidden']) +
                   ''.join(f'{v:9.2f}' for k in ('evasion', 'drop', 'later') for v in r[k]))
    if missing:
        out += ['', 'NOT FOUND (unfinished or collapsed; do not read as no damage):'] + ['  ' + m for m in missing]
    return '\n'.join(out)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--pc', required=True)
    p.add_argument('--results', type=Path, default=Path.home() / 'MHFL-results')
    args = p.parse_args(argv)
    sys.path.insert(0, str(CODE / 'experiments/benign'))
    blocks = plan_blocks(args.pc)
    reg = json.loads((CODE / 'configs/studies/ids/IDS-ATTACKS-v1.json').read_text(encoding='utf-8'))
    report = text(*compare(args.results, args.pc, blocks, reg['attacks']['label_toward_benign']['directions']))
    print(report)
    return 0


def plan_blocks(pc):
    import ids_grid as g
    import ids_attacked as ia
    return [(r['dataset'], r['seed'], r['condition'], r['method']) for r in g.plan(ia.load_registration(), 'boost')
            if r['pc'] == pc]


if __name__ == '__main__':
    sys.exit(main())
