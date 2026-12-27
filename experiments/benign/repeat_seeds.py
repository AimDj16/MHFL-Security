"""Five new seeds for the runs behind messages 1 to 5 (REPEAT-v1). Shared by the IDS grid and the image grid."""
import json
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[2] / 'configs/studies/REPEAT-v1.json'
SERVER = ('FedDF', 'DCFL-S4')


def load(path=CONFIG):
    reg = json.loads(Path(path).read_text(encoding='utf-8'))
    if reg['id'] != 'REPEAT-v1' or reg['seeds'] != [1009, 1013, 1019, 1021, 1031]:
        raise ValueError('Registration does not match the repeat')
    return reg


SEEDS = tuple(load()['seeds'])


def blocks():
    """(condition, method, cells): the clean run first, so that a block starts with its own control."""
    return [(c, m, list(cells)) for c, methods, cells in load()['blocks'] for m in methods]


def ids_rows(pcs):
    """Whole blocks on one PC. Each dataset is shared out by itself, server methods count three times a run."""
    where, load_of = {}, {}
    for d in ('ton-iot', '5g-nidd'):
        todo = [(d, s, c, m, cells) for s in SEEDS for c, m, cells in blocks()]
        weight = lambda b: len(b[4]) * (3 if b[3] in SERVER else 1)
        mine = dict.fromkeys(pcs, 0)
        for b in sorted(todo, key=weight, reverse=True):          # stable: seeds stay in order
            pc = min(pcs, key=lambda p: (mine[p], load_of.get(p, 0), pcs.index(p)))
            where[b[:4]] = pc
            mine[pc] += weight(b)
            load_of[pc] = load_of.get(pc, 0) + weight(b)
    return [dict(pc=where[d, s, c, m], dataset=d, seed=s, condition=c, method='FedAvg' if m == 'FedAvg-Large' else m, cell=x)
            for s in SEEDS for d in ('5g-nidd', 'ton-iot') for c, m, cells in blocks() for x in cells]
