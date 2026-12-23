"""The joined worker against both frozen workers, on synthetic images and a stand-in for DataHub's random crops."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
import torch

import image_fl as f
import image_grid as grid
import image_grid_worker as w
import kd192
import night192 as night
import night192_kd as night_kd
from image_attacks import ImageAttack

SEED = 42
NAMES = ['airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck']


def step(nets, opt, x, y, ix, aug):
    opt.zero_grad()
    loss = torch.nn.functional.cross_entropy(nets[0](x[ix[0]]).reshape(-1, 10), y[ix[0]])
    loss.backward()
    opt.step()
    return loss.detach()[None]


C7 = SimpleNamespace(draws=lambda s, r, n, side: torch.zeros(len(s), n, 3), step=step,
                     optimiser=lambda nets, k: torch.optim.SGD(nets[0].parameters(), lr=.05, momentum=.9))
N = 600
RNG = np.random.default_rng(0)
Y = RNG.permutation(np.arange(N) % 10)
X = (RNG.normal(size=(N, 3, 32, 32)) + Y[:, None, None, None] * .1).astype('f4')
OWNER = np.arange(N) % 30
STRATA = np.random.default_rng([SEED, 90]).permutation(np.repeat(np.arange(3), 10))
KD, VAL = torch.tensor(X[:32]), torch.tensor(X[32:64])


def setting(method):
    mark = dict(owner=OWNER, matching_strata=STRATA, calibration_positions=np.arange(64))
    mode, width = ('HOMO', 8) if method == 'FedAvg' else ('HM', 0)
    return night.ownership('cifar10', SEED, mode, Y, mark, width)


def data():
    return torch.tensor(X), torch.tensor(Y), torch.tensor(X[:40]), Y[:40].copy(), np.zeros(40, bool)


def server(method):
    if method not in w.SERVER:
        return None
    return kd192.ImageServer(method, SEED, KD, *((VAL, torch.tensor(Y[32:64])) if method == 'DCFL-S4' else (None, None)))


def attack(cell, method, multiplier=16):
    reg = dict(grid.load_registration(), gaussian_multiplier=multiplier)
    mark, widths, _ = setting(method)
    return w.build(reg, 'cifar10', SEED, cell, mark, widths, Y, NAMES)


def joined(folder, method, limit=2, cell='clean', **extra):
    mark, widths, groups = setting(method)
    return w.trajectory(Path(folder) / 'run', SEED, data(), mark, widths, groups, dict(method=method), limit,
                        attack=attack(cell, method), server=server(method), **extra)


def tensors(folder, r=2):
    z = night.load(Path(folder) / f'run/round-{r:03}.npz')
    z.pop('record')
    return z


class Joined(unittest.TestCase):
    def setUp(self):
        for patch in (mock.patch.object(f, 'c7', C7, create=True), contextlib.redirect_stdout(io.StringIO())):
            patch.__enter__()
            self.addCleanup(patch.__exit__, None, None, None)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.t = Path(folder.name)
        torch.manual_seed(0)

    def same(self, a, b, r=2):
        a, b = tensors(a, r), tensors(b, r)
        self.assertEqual(set(a), set(b))
        self.assertEqual(night.signature(a), night.signature(b))

    def folder(self, name):
        (self.t / name).mkdir()
        return self.t / name

    def test_equals_the_frozen_attack_worker(self):
        for method, cells in (('FedAvg', ('clean', 'label_random-30', 'sign_flip-30')), ('HeteroFL', ('clean', 'sign_flip-20')),
                              ('FedRolex', ('label_random-10',)), ('ClusterFedAvg', ('clean', 'label_targeted-30'))):
            for cell in cells:
                with self.subTest(method=method, cell=cell):
                    a, b = self.folder(f'a-{method}-{cell}'), self.folder(f'b-{method}-{cell}')
                    mark, widths, groups = setting(method)
                    old = night.trajectory(b / 'run', SEED, data(), mark, widths, groups, dict(method=method), 2,
                                           attack=attack(cell, method))
                    new = joined(a, method, cell=cell)
                    self.same(a, b)
                    drop = lambda h: [{k: v for k, v in r.items() if k != 'seconds'} for r in h]
                    self.assertEqual(night.encode(drop(old)), night.encode(drop(new)))

    def test_equals_the_frozen_server_worker_when_clean(self):
        for method in w.SERVER:
            with self.subTest(method=method):
                a, b = self.folder('a' + method), self.folder('b' + method)
                mark, widths, groups = setting(method)
                night_kd.trajectory(b / 'run', SEED, data(), mark, widths, groups, dict(method=method), 2, server=server(method))
                history = joined(a, method)
                self.same(a, b)
                self.assertTrue(history[1]['server'])

    def test_attacks_reach_the_server_methods(self):
        for method in w.SERVER:
            mark, widths, groups = setting(method)
            reference = self.folder('clean' + method)
            joined(reference, method, 1)
            for cell in ('label_random-30', 'sign_flip-30', 'gaussian-30'):
                with self.subTest(method=method, cell=cell):
                    a = self.folder(method + cell)
                    seen, real = [], server(method)

                    def spy(state, groups, rows, ids, r):
                        seen.append({i: v for i, (v, _) in rows.items()})
                        return real(state, groups, rows, ids, r)
                    att = attack(cell, method)
                    h = w.trajectory(a / 'run', SEED, data(), mark, widths, groups, dict(method=method), 1, attack=att, server=spy)
                    self.assertFalse(night.signature(tensors(a, 1)) == night.signature(tensors(reference, 1)))
                    changed = [i for i, c in enumerate(h[1]['clients']) if c.get('submitted_l2', c['update_l2']) != c['update_l2']]
                    if cell == 'gaussian-30':
                        self.assertEqual(tuple(changed), att.members)
                    if cell == 'sign_flip-30':  # the server receives base - (local - base) from members only
                        clean = []
                        cs = server(method)
                        w.trajectory(self.folder('x' + method) / 'run', SEED, data(), mark, widths, groups, dict(method=method), 1,
                                     server=lambda s, g, rows, i, r: (clean.append((s, {k: v for k, (v, _) in rows.items()})),
                                                                      cs(s, g, rows, i, r))[1])
                        base, local = clean[0]
                        for i in range(30):
                            for k, v in local[i].items():
                                b = base[widths[i]][k]
                                want = b - (v - b) if i in att.members else v
                                np.testing.assert_array_equal(seen[0][i][k], want)
        a = attack('label_random-30', 'FedDF')
        self.assertEqual(int((a.labels != Y).sum()), 9 * 20)

    def test_interrupted_run_continues_to_the_same_result(self):
        for method, cell in (('FedDF', 'sign_flip-30'), ('DCFL-S4', 'label_random-30')):
            with self.subTest(method=method):
                a, b = self.folder('one' + method), self.folder('two' + method)
                joined(a, method, 2, cell)
                joined(b, method, 1, cell)
                joined(b, method, 2, cell)
                self.same(a, b)

    def test_noise_follows_the_client_width(self):
        ref = grid.sigma_reference()['cifar10']
        a = attack('gaussian-30', 'HeteroFL')
        _, widths, _ = setting('HeteroFL')
        one = attack('gaussian-30', 'FedAvg')
        old = ImageAttack(dict(kind='A3', percent=30, mode='additive', sigma=16 * ref['8']), OWNER, STRATA, Y, SEED)
        zero = {'k': np.zeros((200, 200), 'f4')}
        for i in a.members:
            self.assertAlmostEqual(float(a.submission(zero, zero, i, 5)['k'].std()) / (16 * ref[str(widths[i])]), 1, delta=.03)
            np.testing.assert_array_equal(one.submission(zero, zero, i, 5)['k'], old.submission(zero, zero, i, 5)['k'])
        self.assertEqual({widths[i] for i in a.members}, {4, 8, 16})
        self.assertIs(a.submission(zero, zero, a.members[0], 96), zero)

    def test_boosted_target_is_the_targeted_flip_with_a_larger_change(self):
        plain, a = attack('label_targeted-30', 'HeteroFL'), attack('boosted_target-30', 'HeteroFL')
        self.assertEqual(a.members, plain.members)
        np.testing.assert_array_equal(a.labels, plain.labels)
        zero, one = {'k': np.zeros(3, 'f4')}, {'k': np.ones(3, 'f4')}
        for i in range(30):
            sent = a.submission(zero, one, i, 95)
            if i in a.members:
                np.testing.assert_allclose(sent['k'], 100 / 30, rtol=1e-6)
            else:
                self.assertIs(sent, one)
        self.assertIs(a.submission(zero, one, a.members[0], 96), one)
        self.assertEqual(a.manifest()['config']['boost_factor'], 100 / 30)
        for method in ('ClusterFedAvg', 'DCFL-S4'):
            x, y = self.folder('p' + method), self.folder('q' + method)
            joined(x, method, 1, 'label_targeted-30')
            h = joined(y, method, 1, 'boosted_target-30')
            self.assertNotEqual(night.signature(tensors(x, 1)), night.signature(tensors(y, 1)))
            for i, c in enumerate(h[1]['clients']):
                want = 100 / 30 if i in a.members else 1
                self.assertAlmostEqual(c['submitted_l2'] / c['update_l2'], want, places=4)

    def test_placement_uses_three_clients_of_one_size(self):
        balanced = attack('label_random-10', 'HeteroFL')
        for kind in ('label_random', 'sign_flip'):
            for where, group in (('small', 0), ('large', 2)):
                a = attack(f'{kind}-10-{where}', 'HeteroFL')
                self.assertEqual([int(STRATA[i]) for i in a.members], [group] * 3)
                self.assertEqual(a.manifest()['config']['percent'], 10)
                self.assertEqual(len(set(a.members) & set(balanced.members)), 1)  # the same first client of that size
                if kind == 'label_random':
                    changed = np.flatnonzero(a.labels != Y)
                    self.assertEqual(set(OWNER[changed]), set(a.members))
                    self.assertEqual(len(changed), 3 * 20)
                    i = next(iter(set(a.members) & set(balanced.members)))
                    np.testing.assert_array_equal(a.labels[OWNER == i], balanced.labels[OWNER == i])
                else:
                    z = {'k': np.ones(3, 'f4')}
                    self.assertEqual({i for i in range(30) if a.submission(z, z, i, 0) is not z}, set(a.members))

    def test_collapse_needs_two_stops_in_the_same_round(self):
        class Blow(w.SignFlip):
            at = 1

            def submission(self, base, local, client, r):
                out = super().submission(base, local, client, r)
                return {k: v * np.float32(np.nan) for k, v in out.items()} if r == self.at and client in self.members else out
        mark, widths, groups = setting('HeteroFL')
        a = Blow(30, OWNER, STRATA, Y, SEED)
        run = self.folder('blow') / 'run'
        go = lambda: w.trajectory(run, SEED, data(), mark, widths, groups, dict(method='HeteroFL'), 3, attack=a)
        history, record = w.with_collapse(go, run)
        self.assertEqual((record['round'], record['last_measured_round'], len(history)), (2, 1, 2))
        rows = w.round_rows(history, dict(source=1, target=9))
        self.assertEqual([(r['round'], r['width']) for r in rows], [(r, u) for r in (0, 1) for u in (4, 8, 16)])
        for stops in ([w.Collapse(3, 'x'), None], [w.Collapse(3, 'x'), w.Collapse(4, 'x')]):
            with self.assertRaises(RuntimeError):
                w.with_collapse(mock.Mock(side_effect=stops), run)

    def test_positions_mark_the_view_used_in_the_grid(self):
        mark, widths, groups = setting('FedRolex')
        run = self.folder('rolex') / 'run'
        h = w.trajectory(run, SEED, data(), mark, widths, groups, dict(method='FedRolex'), 1)
        (run / 'round-000.npz').rename(run / 'round-192.npz')
        (run / 'round-001.npz').rename(run / 'round-096.npz')
        with mock.patch.object(night, 'evaluate', wraps=night.evaluate) as ev:
            rows = w.positions(run, data(), mark, widths, SEED)
        self.assertEqual((len(rows), ev.call_count), (384, 384))
        first = [r for r in rows if r['round'] == 192 and r['phase'] == 0]
        self.assertTrue(all(r['used'] for r in first))
        self.assertEqual([r['macro_f1'] for r in first], [h[0]['models'][str(u)]['primary']['macro_f1'] for u in (4, 8, 16)])

    def test_archives_can_be_sealed_again_and_results_hold_no_checkpoints(self):
        out = self.folder('IMG')
        (out / 'run').mkdir()
        (out / 'run/round-000.npz').write_bytes(b'x')
        for n in ('rounds.csv', 'cifar10-partition.json'):
            (out / n).write_text('x')
        for _ in range(2):
            w.seal(out)
        with w.ZipFile(self.t / 'IMG-results.zip') as z:
            self.assertEqual(z.namelist(), ['rounds.csv'])
        with w.ZipFile(self.t / 'IMG.zip') as z:
            self.assertEqual(len(z.namelist()), 3)
        self.assertTrue(grid.finished(self.t, 'IMG'))


if __name__ == '__main__':
    unittest.main()
