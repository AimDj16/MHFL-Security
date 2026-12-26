"""The image runs in the form the IDS tools read, so that the same code and the same definitions are used for both domains.

  with images(path) as runs:      runs is an ids_rounds.Runs; inside the block every IDS tool sees the image datasets and cells

What changes inside the block, and nothing else:
  datasets   cifar10, fashion-mnist
  cells      random flip and sign flip at 30, 20, 10 %, targeted flip and Gaussian noise at 30 %. The boosted flip is left out until it is complete
  measure    the "evasion" of the IDS tools becomes the source-to-target rate, used for the targeted (and the boosted) flip; macro-F1 for all others
  residual   rounds 161-192 instead of 225-256 (registered for images)
FedAvg-Large is called FedAvg, as in the IDS files. HOM is HOMO.
"""
import contextlib
import csv
import io
from zipfile import ZipFile

import ids_full as f
import ids_rounds as r

DATASETS = ('cifar10', 'fashion-mnist')
CELLS = ['sign_flip-30', 'sign_flip-20', 'sign_flip-10', 'label_random-30', 'label_random-20', 'label_random-10', 'label_targeted-30', 'gaussian-30']
MAIN = ('label_random-30', 'sign_flip-30', 'label_targeted-30', 'gaussian-30')
RESIDUAL = range(161, 193)
LAST = 192
NAMES = {'cifar10': 'CIFAR-10', 'fashion-mnist': 'Fashion-MNIST'}


def targeted(cell):
    return cell.startswith(('label_targeted', 'boosted_target'))


class Images(r.Runs):
    def __init__(self, path):
        self.v = {}
        with ZipFile(path) as z:
            lines = csv.reader(io.StringIO(z.read('img-rounds.csv').decode('utf-8'), newline=''))
        head = next(lines)
        first = head.index('f1_000'), head.index('st_000')
        for q in lines:
            method = 'FedAvg' if q[3] == 'FedAvg-Large' else q[3]
            f1, st = ([None if x == '' else float(x) for x in q[a:a + LAST + 1]] for a in first)
            self.v[q[0], int(q[1]), q[2], method, q[4], q[5]] = int(q[6]), f1, st


@contextlib.contextmanager
def images(path):
    saved = r.DATASETS, r.evasion, f.CELLS
    r.DATASETS, r.evasion, f.CELLS = DATASETS, targeted, CELLS
    try:
        yield Images(path) if path else None
    finally:
        r.DATASETS, r.evasion, f.CELLS = saved
