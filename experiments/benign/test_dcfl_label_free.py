import collections
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

import dcfl_label_free as free
import ids_attacked as ia
import ids_grid as g
import ids_matrix as m
import tier_server
from test_ids_grid_training import NAMES, population

REG = ia.load_registration()


class LabelFree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.data, (cls.kd, _, _) = population()
        m.configure_device('cpu')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def round_inputs(self):
        model, full, ids, widths, *_ = m.setup(self.data, '5g-nidd', 307, 'HM', dict(device='cpu'), None)
        groups = tier_server.groups_for(widths)
        states = dict(m.planner('HeteroFL')(full, 1, widths)[1])
        rng = np.random.default_rng(3)
        rows = [(i, None, None, {k: (v + rng.normal(scale=.05, size=v.shape)).astype('f4')
                                 for k, v in states[widths[i]].items()}, 0) for i in range(30)]
        return model, states, groups, rows, ids

    def test_equals_s4_when_s4_picks_the_large_teacher_and_accepts(self):
        """Validation labels are the averaged Large model's own answers, so S4 must choose it."""
        model, states, groups, rows, ids = self.round_inputs()
        averaged, _ = tier_server.aggregate(model, states, groups, rows, ids, NAMES, 'ClusterFedAvg',
                                            tier_server.server('ClusterFedAvg', 'cpu'), 307, 2)
        with torch.no_grad():
            labels = model.restore(averaged[max(groups)])(self.kd).argmax(1)
        s4, evidence = tier_server.aggregate(model, states, groups, rows, ids, NAMES, 'DCFL-S4',
                                             tier_server.server('DCFL-S4', 'cpu', self.kd, self.kd, labels), 307, 2)
        self.assertEqual([d['action'] for d in evidence['decision']['decisions']], ['accept', 'accept', 'teacher'])
        got, log = free.aggregate(model, states, groups, rows, ids, NAMES, free.METHOD,
                                  free.server(free.METHOD, 'cpu', self.kd), 307, 2)
        for w in groups:
            for k in s4[w]:
                np.testing.assert_array_equal(got[w][k], s4[w][k])
        self.assertEqual([d.get('order_hash') for d in log['decision']['decisions']][:2],
                         [d['order_hash'] for d in evidence['decision']['decisions']][:2])
        self.assertFalse(np.array_equal(got[min(groups)][k], averaged[min(groups)][k]))

    def test_validation_data_cannot_be_used(self):
        backend = free.server(free.METHOD, 'cpu', self.kd)
        with self.assertRaisesRegex(RuntimeError, 'no validation'):
            backend.confusion(None, 9)
        with self.assertRaisesRegex(ValueError, 'withheld'):
            free.server(free.METHOD, 'cpu', self.kd, self.kd, torch.zeros(len(self.kd), dtype=torch.long))
        asked = []
        import tier_matrix
        original = tier_matrix.server_inputs
        tier_matrix.server_inputs = lambda zips, d, method: asked.append(method)
        try:
            import ids_tier_attacked as tier
            tier.load_library().server_inputs(None, '5g-nidd', free.METHOD)
        finally:
            tier_matrix.server_inputs = original
        self.assertEqual(asked, ['FedDF'])

    def test_full_runs_in_both_conditions(self):
        reg = json.loads(json.dumps(REG))
        for condition in ('HM', 'HSM'):
            final = set()
            for cell in g.LABEL_FREE:
                out = Path(self.tmp.name) / ia.case_name('5g-nidd', 307, condition, free.METHOD, cell)
                args = SimpleNamespace(dataset='5g-nidd', seed=307, condition=condition, method=free.METHOD, cell=cell,
                                       rounds=2, archive=None, preflight=False)
                with contextlib.redirect_stdout(io.StringIO()):
                    ia.execute(args, reg, self.data, (self.kd, None, None), dict(device='cpu', host='t', rounds=2), out)
                self.assertTrue(Path(str(out) + '-results.zip').exists())
                with np.load(out / 'round-002.npz') as z:
                    record = json.loads(str(z['record']))
                    final.add(z[sorted(k for k in z.files if '/' in k)[0]].tobytes())
                self.assertEqual(record['server']['decision']['teacher'], 'large')
                self.assertEqual(set(record['tiers']), {'small', 'medium', 'large'})
            self.assertEqual(len(final), 4)

    def test_plan_pairs_with_the_s4_blocks(self):
        rows = g.plan(REG, 'dcfl')
        key = lambda r: (r['pc'], r['dataset'], r['seed'], r['condition'])
        self.assertEqual((len(rows), len(set(map(key, rows)))), (80, 20))
        self.assertEqual({key(r) for r in rows}, {key(r) for r in g.plan(REG) if r['method'] == 'DCFL-S4'})
        self.assertFalse(any(g.locked(REG, r) for r in rows))
        self.assertEqual((len(g.plan(REG)), len(g.plan(REG, 'boost'))), (1920, 160))
        print(dict(collections.Counter(r['pc'] for r in rows)))


if __name__ == '__main__':
    unittest.main()
