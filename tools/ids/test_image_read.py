import contextlib
import csv
import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_analysis as a  # noqa: E402
import image_read as x  # noqa: E402

REG = x.g.load_registration()
STRATA = [i % 3 for i in range(30)]
COUNTS = [[135] * 10 for _ in range(30)]


def matrix(right, moved, s, t):
    """Ten classes of 100 images: `right` correct in each, the errors go to the next class; the source loses `moved` to the target."""
    cm = [[0] * 10 for _ in range(10)]
    for i in range(10):
        cm[i][i] = right
        cm[i][(i + 1) % 10] = 100 - right
    cm[s] = [0] * 10
    cm[s][s], cm[s][t] = 100 - moved, moved
    return cm


def make(root, r, right=lambda n, w: 90, moved=lambda n, w: 5, stop=None, members=None, norm=lambda n, w: 20., tail=''):
    """A result file with the fields the image worker writes."""
    e = REG['events'][r['dataset']]
    w0 = x.g.WIDTH.get(r['method'], 0)
    widths = [w0] * 30 if w0 else [(4, 8, 16)[s] for s in STRATA]
    kind, _, percent = r['cell'].partition('-')
    if members is None:
        members = [] if kind == 'clean' else list(range(3 * (int(percent[:2]) // 10)))
    history = []
    for n in range((stop or 193)):
        models = {}
        for w in sorted(set(widths)):
            cm = matrix(right(n, w), moved(n, w), e['source'], e['target'])
            models[str(w)] = dict(primary=dict(confusion=cm, macro_f1=x.f1(cm)))
        history.append(dict(round=n, models=models, clients=[] if not n else [
            dict(client=i, width=w, base_l2=norm(n, w), update_l2=1. + (i in members), **({'submitted_l2': 7.} if i in members and kind == 'gaussian' else {}))
            for i, w in enumerate(widths)]))
        if r['method'] == 'DCFL-S4' and n:
            history[-1]['server'] = dict(decision=dict(teacher='large', decisions=[
                dict(source=s, action='teacher' if s == 'large' else 'accept', before=[[8, 2], [0, 10]]) for s in ('small', 'medium', 'large')]))
    folder = Path(root) / f"{r['dataset']}-{r['seed']}"
    folder.mkdir(parents=True, exist_ok=True)
    with ZipFile(folder / f'{x.g.name_of(r)}-results{tail}.zip', 'w') as z:
        z.writestr('run.json', json.dumps(dict(dataset=r['dataset'], seed=r['seed'], mode=r['condition'], cell=r['cell'], width=w0,
                                               method='FedAvg' if w0 else r['method'], reserved_test_accessed=False)))
        z.writestr('run/allocation.json', json.dumps(dict(owner=[0] * 1000, counts=COUNTS, allocation='h', matching_strata=STRATA)))
        z.writestr('sessions.jsonl', json.dumps(dict(commit='64fd8183', pc='PC01')) + '\n')
        z.writestr('rounds.csv', 'x' + tail)
        z.writestr('history.json.gz', gzip.compress(json.dumps(history).encode()))
        if kind != 'clean':
            z.writestr('run/attack.json', json.dumps(dict(members=members, affected_positions={'0': dict(count=100)} if 'label' in kind else {})))
        if stop:
            z.writestr('collapse.json', json.dumps(dict(round=stop, reason='Nonfinite aggregate')))


def row(method, cell, condition='HM', seed=42, dataset='cifar10'):
    return dict(dataset=dataset, seed=seed, condition=condition, method=method, cell=cell)


def read_all(root, rows):
    said = io.StringIO()
    with mock.patch.object(x.g, 'plan', lambda reg: rows), contextlib.redirect_stdout(said):
        assert x.main(['--grid', str(root), '--out', str(root / 'out')]) == 0
    return said.getvalue()


def table(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


class Read(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name)

    def test_known_answers(self):
        cells = ['clean', 'label_random-10', 'label_random-20', 'label_random-30', 'gaussian-30', 'label_random-10-large']
        rows = [row('DCFL-S4', c) for c in cells]
        for r in rows[:-1]:
            make(self.t, r, moved=lambda n, w: 5 if r['cell'] == 'clean' else 25)
        make(self.t, rows[-1], members=[2, 5, 8])
        self.assertIn('6 runs read, 0 not finished yet, 0 collapsed', read_all(self.t, rows))
        got = table(self.t / 'out/img-rounds.csv')
        self.assertEqual([(g['cell'], g['size']) for g in got[:4]], [('clean', 'small'), ('clean', 'medium'), ('clean', 'large'), ('label_random-10', 'small')])
        self.assertEqual((got[0]['st_065'], got[3]['st_192'], got[3]['sr_100'], got[0]['norm_000'], got[0]['norm_001']), ('5.0', '25.0', '75.0', '', '20.0'))
        runs = table(self.t / 'out/img-runs.csv')
        self.assertEqual((runs[3]['attackers'], runs[3]['poisoned_rows_pct'], runs[3]['sent_honest_large'], runs[3]['sent_attackers_large']), ('9', '10.0', '1.0', '2.0'))
        self.assertEqual((runs[4]['sent_attackers_small'], runs[4]['teacher_large_impact'], runs[4]['accept_small_later']), ('7.0', '1.0', '1.0'))
        owners = table(self.t / 'out/img-rows.csv')
        self.assertEqual(len(owners), 300)
        self.assertEqual([owners[10 * i]['attacks_from'] for i in (0, 3, 6, 9)], ['10', '20', '30', ''])
        self.assertEqual({r['class'] for r in owners}, set(x.CLASSES['cifar10']))
        source = next(c for c in table(self.t / 'out/img-classes.csv') if c['cell'] == 'label_random-30' and c['class'] == 'automobile')
        self.assertEqual(source['recall'], '75.0')

    def test_unfinished_blocks_are_read_again_and_finished_ones_are_not(self):
        rows = [row('HeteroFL', c) for c in ('clean', 'sign_flip-30')]
        make(self.t, rows[0])
        self.assertIn('1 runs read, 1 not finished yet', read_all(self.t, rows))
        make(self.t, rows[1], stop=40)
        self.assertIn('2 runs read, 0 not finished yet, 1 collapsed', read_all(self.t, rows))
        for p in (self.t / 'cifar10-42').iterdir():
            p.unlink()
        self.assertIn('2 runs read, 0 not finished yet, 1 collapsed', read_all(self.t, rows))
        got = table(self.t / 'out/img-rounds.csv')[-1]
        self.assertEqual((got['last_round'], got['f1_039'] != '', got['f1_040']), ('39', True, ''))

    def test_second_copies_and_wrong_files(self):
        rows = [row('HeteroFL', 'clean')]
        make(self.t, rows[0])
        make(self.t, row('HeteroFL', 'label_random-10-large'), members=[2, 5, 8])
        self.assertEqual(len(x.find(self.t / 'cifar10-42', 'IMG-GRID-cifar10-42-HM-HeteroFL-label_random-10')), 0)
        make(self.t, rows[0], tail='-0123456789ab')
        self.assertIn('TWO COPIES DIFFER, please tell me: IMG-GRID-cifar10-42-HM-HeteroFL-clean', read_all(self.t, rows))
        p = self.t / 'cifar10-42/IMG-GRID-cifar10-42-HM-HeteroFL-clean-results.zip'
        with self.assertRaisesRegex(ValueError, 'another run'):
            x.read(p, row('FedDF', 'clean'), REG['events']['cifar10'])


class Analysis(unittest.TestCase):
    """Every arm of every contrast gets its own damage, so a wrong arm, sign, size, window or measure shows."""

    LOSS = {('HOMO', 'FedAvg'): 4, ('HS', 'FedAvg'): 10, ('HM', 'HeteroFL'): 7, ('HM', 'ClusterFedAvg'): 5, ('HM', 'FedDF'): 2,
            ('HSM', 'HeteroFL'): 16, ('HSM', 'ClusterFedAvg'): 30, ('HSM', 'FedDF'): 29}

    def grid(self, t, cell, stop=()):
        rows = []
        for seed in a.SEEDS:
            for (c, m), loss in self.LOSS.items():
                for name in ([f'FedAvg-{s.title()}' for s in a.SIZES] if m == 'FedAvg' else [m]):
                    for this in ('clean', cell):
                        r = row(name, this, c, seed)
                        rows.append(r)
                        hurt = 0 if this == 'clean' else loss
                        extra = {4: -2, 8: 0, 16: 2}                 # Large loses more than Small
                        change = lambda n, w, h=hurt: h and (h + extra[w] if 65 <= n <= 96 else 1 if n > 160 else 50)
                        moved = (lambda n, w: 5 + change(n, w)) if a.targeted(cell) else (lambda n, w: 5)
                        right = (lambda n, w: 90) if a.targeted(cell) else (lambda n, w: 90 - change(n, w))
                        dead = (seed, c, m) in stop and this != 'clean'
                        make(t, r, right, moved, stop=70 if dead else None,
                             norm=(lambda n, w: 20. if n < 60 or w < 16 else 1e4) if dead else (lambda n, w: 20.))
        read_all(t, rows)
        return a.Runs(t / 'out/img-results.zip')

    def test_contrasts_on_the_targeted_flip(self):
        with tempfile.TemporaryDirectory() as t:
            runs = self.grid(Path(t), 'label_targeted-30')
            get = lambda terms, **how: a.contrast(runs, 'cifar10', 'label_targeted-30', terms, **how)
            for terms, want in ((a.DATA, 6), (a.H1['HM']['HeteroFL'], 3), (a.H1['HSM']['ClusterFedAvg'], 20),
                                (a.H2['HM']['FedDF'], -3), (a.H2['HSM']['FedDF'], -1), (a.BOTH['HeteroFL'], 3)):
                for v in get(terms):
                    self.assertAlmostEqual(v, want, 6)
            self.assertAlmostEqual(runs.damage('cifar10', 42, 'HSM', 'HeteroFL', 'label_targeted-30', ('large',)), 18)
            self.assertAlmostEqual(runs.damage('cifar10', 42, 'HSM', 'HeteroFL', 'label_targeted-30', window=a.LATER), 1)
            self.assertAlmostEqual(runs.gap('cifar10', 42, 'HSM', 'HeteroFL', 'label_targeted-30'), 4)

    def test_collapse_gives_two_values_and_the_first_size(self):
        with tempfile.TemporaryDirectory() as t:
            runs = self.grid(Path(t), 'sign_flip-30', stop={(701, 'HSM', 'ClusterFedAvg')})
            terms = a.H1['HSM']['ClusterFedAvg']
            x = a.contrast(runs, 'cifar10', 'sign_flip-30', terms)
            self.assertIsNone(x[4])
            low, high = (a.contrast(runs, 'cifar10', 'sign_flip-30', terms, fill) for fill in ('low', 'high'))
            self.assertAlmostEqual(low[0], high[0])
            self.assertAlmostEqual(low[4], x[0], 0)
            clean = runs.level('cifar10', 701, 'HSM', 'ClusterFedAvg', 'clean', 'small')
            self.assertGreater(high[4], clean - 40)
            turned = a.contrast(runs, 'cifar10', 'sign_flip-30', a.H2['HSM']['FedDF'], 'low')
            self.assertLess(turned[4], -40)                          # FedDF minus a collapsed run: the smallest difference
            key = 'cifar10', 701, 'HSM', 'ClusterFedAvg', 'sign_flip-30'
            self.assertEqual(a.exploded(runs, key), {'large': 60})
            page, found = a.report(runs, 1720)
            self.assertIn('seed 701: 1 of 3 read runs collapsed. Predicted: at least one, Large first', page)
            self.assertIn('1 collapsed runs', page)
            self.assertTrue(all(len(f) == 11 for f in found))

    def test_wording(self):
        self.assertEqual(a.verdict([5, 5.1, 5.2, 4.9, 5]), 'MORE, strong 5/5')
        self.assertEqual(a.verdict([-5, -5.1, -5.2, -4.9, -5]), 'LESS, strong 5/5')
        self.assertEqual(a.verdict([5, 5, 5, 5, -.1]), 'no clear direction')
        self.assertEqual(a.verdict([1, 1, 1, 1, 30]), 'no clear direction')
        self.assertEqual(a.verdict([1, None, 1, 1, 1]), 'incomplete')


if __name__ == '__main__':
    unittest.main()
