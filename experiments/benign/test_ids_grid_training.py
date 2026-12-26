"""Real CPU training of all sixteen grid configurations on a small synthetic population (needs torch and FedAggHub)."""
import contextlib
import csv
import gzip
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

import e60k
import ids_attacked as ia
import ids_grid as g
import ids_matrix as m

NAMES = ['Benign', 'ICMPFlood', 'UDPFlood', 'SYNFlood', 'HTTPFlood', 'c5', 'c6', 'c7', 'c8']
ROUNDS = 3


def population():
    rng = np.random.default_rng(5)
    centre = rng.normal(size=(9, 12)) * 2

    def draw(n):
        y = np.arange(n) % 9
        return (centre[y] + rng.normal(size=(n, 12))).astype('f4'), y.astype('i8')
    x, y = draw(5400)
    dx, dy = draw(900)
    kd, _ = draw(256)
    vx, vy = draw(180)
    data = (x, y, dx, dy, np.arange(len(y)), NAMES, 'synthetic')
    return data, (torch.from_numpy(kd), torch.from_numpy(vx), torch.from_numpy(vy))


class Training(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.data, cls.server = population()
        cls.reg = json.loads(json.dumps(ia.load_registration()))
        cls.reg['confirmatory_execution_authorised'] = True
        cls.reg['attacks']['gaussian']['sigma_multiplier'] = 1.0
        m.configure_device('cpu')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def train(self, condition, method, cell, seed=307):
        out = Path(self.tmp.name) / ia.case_name('5g-nidd', seed, condition, method, cell)
        if not Path(str(out) + '.zip').exists():
            args = SimpleNamespace(dataset='5g-nidd', seed=seed, condition=condition, method=method, cell=cell,
                                   rounds=ROUNDS, archive=None, preflight=False)
            kd, val, labels = self.server
            inputs = {'ClusterFedAvg': (None, None, None), 'FedDF': (kd, None, None)}.get(method, (kd, val, labels))
            with contextlib.redirect_stdout(io.StringIO()):
                ia.execute(args, self.reg, self.data, inputs, dict(device='cpu', host='test', rounds=ROUNDS), out)
        return out

    def test_all_configurations_record_every_delivered_capacity(self):
        for condition, method in g.CONFIGS:
            for cell in ('clean', 'gaussian-30', 'label_toward_benign-30', 'boosted_target-30', *g.HTTPFLOOD):
                with self.subTest(condition=condition, method=method, cell=cell):
                    out = self.train(condition, method, cell)
                    with gzip.open(out / 'delivered.jsonl.gz', 'rt') as f:
                        rows = [json.loads(line) for line in f]
                    expected = ({ia.HOMOGENEOUS[method][0]} if method in ia.HOMOGENEOUS else set(ia.CAPACITIES))
                    self.assertEqual({r['capacity'] for r in rows}, expected)
                    self.assertEqual(len(rows), (ROUNDS + 1) * len(expected))
                    self.assertTrue(all(np.sum(r['confusion']) == 900 for r in rows))
                    with (out / 'rounds.csv').open() as f:
                        self.assertEqual(len(list(csv.DictReader(f))), ROUNDS + 1)

    def test_attacks_change_the_result_but_not_the_start(self):
        for condition, method in g.CONFIGS:
            with self.subTest(condition=condition, method=method):
                clean = np.load(self.train(condition, method, 'clean') / 'round-000.npz')
                keys = [k for k in clean.files if k not in ('record', 'cpu', 'gpu')]
                for cell in ('gaussian-30', 'label_toward_benign-30', 'boosted_target-30', *g.HTTPFLOOD):
                    out = self.train(condition, method, cell)
                    start, end = np.load(out / 'round-000.npz'), np.load(out / 'round-001.npz')
                    self.assertTrue(all(np.array_equal(clean[k], start[k]) for k in keys))
                    after = np.load(self.train(condition, method, 'clean') / 'round-001.npz')
                    self.assertFalse(all(np.array_equal(after[k], end[k]) for k in keys))
                plain = np.load(self.train(condition, method, 'label_toward_benign-30') / 'round-001.npz')
                boosted = np.load(self.train(condition, method, 'boosted_target-30') / 'round-001.npz')
                self.assertFalse(all(np.array_equal(plain[k], boosted[k]) for k in keys))

    def test_small_and_medium_references_follow_the_e60k_slice(self):
        for method, width in (('FedAvg-Small', 8), ('FedAvg-Medium', 16)):
            out = self.train('HOMO', method, 'clean')
            mark = json.loads((out / 'manifest.json').read_text())
            with np.load(out / 'round-000.npz') as z:
                state = {k: z[k] for k in z.files if k.endswith(('.weight', '.bias'))}
            self.assertEqual((mark['widths'], mark['hidden'], len(state['0.bias'])), ([width] * 30, [width], width))
            self.assertEqual(mark['initial'], e60k.initial_hash(state))
            with np.load(self.train('HOMO', 'FedAvg', 'clean') / 'round-000.npz') as z:
                np.testing.assert_array_equal(state['0.weight'], z['0.weight'][:width])
                np.testing.assert_array_equal(state['2.weight'], z['2.weight'][:, :width])

    def test_homo_and_hm_share_owners_and_attacked_clients(self):
        marks = [json.loads((self.train(c, k, 'gaussian-30') / 'manifest.json').read_text())
                 for c, k in (('HOMO', 'FedAvg-Small'), ('HOMO', 'FedAvg'), ('HM', 'HeteroFL'), ('HM', 'FedDF'))]
        self.assertEqual(len({x['allocation'] for x in marks}), 1)
        self.assertEqual(len({tuple(x['attack']['members']) for x in marks}), 1)
        table = self.reg['attacks']['gaussian']['reference']['by_dataset_and_width']['5g-nidd']
        self.assertEqual(marks[0]['attack']['sigma_by_width'], {'8': table['8']})
        self.assertEqual(marks[2]['attack']['sigma_by_width'], table)

    def test_pilot_names_keep_their_multiplier(self):
        for cell in ('gaussian-30-m0.25', 'gaussian-30-m0.5'):
            out = self.train('HOMO', 'FedAvg', cell, seed=17)
            for end in ('.zip', '.zip.sha256', '-results.zip'):
                self.assertTrue(Path(str(out) + end).exists(), cell + end)

    def test_unfinished_run_of_another_revision_is_kept_and_started_again(self):
        out = Path(self.tmp.name) / ia.case_name('5g-nidd', 29, 'HOMO', 'FedAvg', 'clean')
        out.mkdir()
        (out / 'manifest.json').write_text('{"commit": "old"}')
        self.train('HOMO', 'FedAvg', 'clean', seed=29)
        old, = out.parent.glob(out.name + '.superseded-*')
        self.assertEqual((old / 'manifest.json').read_text(), '{"commit": "old"}')
        self.assertTrue(Path(str(out) + '.zip').exists())

    def test_results_bundle_has_everything_except_checkpoints(self):
        from zipfile import ZipFile
        out = self.train('HM', 'FedRolex', 'gaussian-30')
        with ZipFile(str(out) + '-results.zip') as z:
            names = set(z.namelist())
        self.assertTrue({'delivered.jsonl.gz', 'rounds.csv', 'history.json', 'manifest.json', 'allocation.json',
                         'run.json', 'FULL-ARCHIVE.json'} <= names)
        self.assertFalse([n for n in names if n.startswith('round-')])


if __name__ == '__main__':
    unittest.main()
