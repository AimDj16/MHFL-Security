import contextlib
import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_read as ir  # noqa: E402
import place_read_images as x  # noqa: E402

import image_grid_worker as worker  # noqa: E402

HARM = {'high': 40, 'none': 2, '30': 20, '10': 8}
EVENTS = ir.g.load_registration()['events']


def write(cloud, part, d, s, c, harm, attack, stop=None, tail=''):
    e, name = EVENTS[d], ir.g.name_of(x.row(d, s, c))
    kind = c.split('-')[0]
    hit, to = (e['source'], e['target']) if kind == x.FLIP else (ir.CLASSES[d].index(x.REG['untargeted_class'][d]), 9 if d == 'fashion-mnist' else 6)
    history = []
    for r in range(stop or 193):
        cm = [[1000 * (i == j) for j in range(10)] for i in range(10)]
        h = round(10 * harm) if r <= 96 else 0
        cm[hit][hit], cm[hit][to] = 1000 - h, h
        history.append(dict(round=r, clients=[], models={'8': dict(primary=dict(confusion=cm, macro_f1=ir.f1(cm)))}))
    folder = cloud / 'E6-Images' / part / f'{d}-{s}'
    folder.mkdir(parents=True, exist_ok=True)
    with ZipFile(folder / f'{name}-results{tail}.zip', 'w') as z:
        z.writestr('run.json', json.dumps(dict(dataset=d, seed=s, mode='HS', cell=c, width=8, method='FedAvg', reserved_test_accessed=False)))
        z.writestr('run/allocation.json', json.dumps(dict(owner=[0] * 100, counts=[], allocation='h', matching_strata=[])))
        z.writestr('sessions.jsonl', json.dumps(dict(commit='3faa0460', pc='PC01')) + '\n')
        z.writestr('rounds.csv', 'x' + tail)
        z.writestr('history.json.gz', gzip.compress(json.dumps(history).encode(), 1))
        if attack:
            z.writestr('run/attack.json', json.dumps(attack))
        if stop:
            z.writestr('collapse.json', json.dumps(dict(round=stop, reason='Nonfinite aggregate')))


def build(cloud, skip=(), shift=0, stop=None):
    for part, cells in (('Grid-v1', x.OLD), ('Place-v1', x.NEW)):
        for d in x.IMAGES:
            for s in x.SEEDS:
                for c in cells:
                    if (part, d, s, c) in skip:
                        continue
                    base, arm = x.placement.split(c)
                    kind = base.split('-')[0]
                    harm = (shift if part == 'Place-v1' else 0) if c == 'clean' else HARM[arm or c.split('-')[1]] + (s % 7) / 10
                    attack = None if c == 'clean' else dict(members=[1, 2, 3], config={})
                    if arm:
                        key = 'targeted_high_mean_pct' if kind == x.FLIP else 'untargeted_high_mean_pct'
                        share = x.REG['share_of_the_class_held'][key][d] / 100 if arm == 'high' else 0
                        attack['config'] = dict(placement=arm, class_share=share,
                                                class_id=ir.CLASSES[d].index(x.placement.class_of(d, kind)))
                    write(cloud, part, d, s, c, harm, attack, 40 if (part, d, s, c) == stop else None)


def run(extra=None, **k):
    with tempfile.TemporaryDirectory() as t:
        build(Path(t), **k)
        if extra:
            extra(Path(t))
        out = io.StringIO()
        known = dict.fromkeys(x.KNOWN, 20 + sum(s % 7 for s in x.SEEDS) / 50)
        with mock.patch.object(x, 'KNOWN', known), contextlib.redirect_stdout(out):
            code = x.main(['--cloud', t, '--out', str(Path(t) / 'o')])
        return code, out.getvalue()


class PlaceImages(unittest.TestCase):
    def test_all_true(self):
        code, page = run()
        self.assertEqual(code, 0, page)
        self.assertIn('60 of 60', page)
        self.assertIn('10 of 10 clean runs give the same', page)
        self.assertEqual(page.count('| CONFIRMED'), 10, page)
        self.assertIn('+38.0 [ +38.0,  +38.0]', page)
        self.assertIn('+20.0 [ +20.0,  +20.0]', page)

    def test_stays_closed(self):
        first = ('Place-v1', 'cifar10', 307, 'sign_flip-10-none')
        other = lambda t: write(t, 'Place-v1', 'cifar10', 42, 'clean', 0, None, tail='-0123456789ab')
        for k, words in ((dict(skip=[first]), 'not there yet: cifar10 307 sign_flip-10-none'), (dict(shift=1), 'clean run cifar10 42 is not the same'),
                         (dict(stop=first), 'collapsed in round 40'), (dict(extra=other), 'copies of Place-v1 cifar10 42 clean differ')):
            code, page = run(**k)
            self.assertEqual(code, 1)
            self.assertIn(words, page)
            self.assertNotIn('P1', page)

    def test_real_worker_writes_the_fields_that_are_checked(self):
        rng = np.random.default_rng(0)
        owner, labels = np.repeat(np.arange(30), 100), rng.integers(0, 10, 3000)
        for d in x.IMAGES:
            for name in (x.REG['untargeted_class'][d], x.REG['targeted_source'][d]):
                i = ir.CLASSES[d].index(name)
                labels[(owner >= 20) & (labels == i)] = (i + 5) % 10 if (i + 5) % 10 not in (0, 1, 2) else 9
            for c in x.NEW[1:]:
                a = worker.build(ir.g.load_registration(), d, 42, c, dict(owner=owner.tolist(), matching_strata=[i % 3 for i in range(30)]),
                                 [8] * 30, labels, ir.CLASSES[d]).manifest()
                self.assertEqual((a['config']['placement'], len(a['members'])), (c.rsplit('-', 1)[1], 3))
                self.assertIn('class_id', a['config'])
                self.assertEqual(a['config']['class_share'] == 0, c.endswith('none'))


if __name__ == '__main__':
    unittest.main()
