import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import ids_attacked as ia
import ids_tier_attacked as tier
from test_ids_attacked import NAMES5G, WIDTHS, population


def make_lib(log):
    base = {w: {'w': np.zeros(3, 'f4')} for w in (8, 16, 32)}

    def fit_rows(model, ids, y, seed, r, plan, replay):
        log['labels'].append(np.array(y, copy=True))
        return [(i, 0.5, 0.4, {'w': np.ones(3, 'f4')}, 1) for i in range(30)]

    def aggregate(model, states, groups, rows, ids, classes, method, backend, seed, r, kd):
        log['rows'].append(rows)
        return states, {}

    class M:
        @staticmethod
        def planner(name):
            return lambda full, r, widths: (None, base, None)

        fit = staticmethod(fit_rows)
        qualify = staticmethod(lambda *a, **k: {'replay': []})
        encode = staticmethod(lambda x: json.dumps(x, sort_keys=True, default=str))
        monitor = staticmethod(lambda *a, **k: None)

    class Opt:
        @staticmethod
        def read(p):
            return json.loads(Path(p).read_text())

    return SimpleNamespace(m=M, opt=Opt, check=lambda ok, msg: None if ok else (_ for _ in ()).throw(ValueError(msg)),
                           save=lambda p, o: Path(p).write_text(json.dumps(o)), aggregate=aggregate,
                           evaluate=lambda model, states: dict(macro_f1=0.5, accuracy=0.5, loss=1.0),
                           groups_for=lambda widths: {}, server=lambda *a: None, ORDER=('a', 'b', 'c'))


class TierLoop(unittest.TestCase):
    def run_loop(self, cell, rounds=4):
        reg = ia.load_registration()
        ids, labels = population()
        attack = ia.build_attack(reg, '5g-nidd', 17, cell, WIDTHS, ids, labels, NAMES5G)
        log = dict(labels=[], rows=[])
        with tempfile.TemporaryDirectory() as t:
            folder = Path(t) / 'case'
            folder.mkdir()
            model = SimpleNamespace(device=SimpleNamespace(type='cpu'))
            history = tier.train_tier(make_lib(log), folder, model, {}, ids, labels, 17, WIDTHS, {}, 'ClusterFedAvg',
                                      (None, None, None), attack, NAMES5G, rounds, Path(t))
            files = sorted(p.name for p in folder.glob('round-*.npz'))
        return attack, labels, log, history, files

    def test_clean_run_passes_labels_and_submissions_through_unchanged(self):
        attack, labels, log, history, files = self.run_loop('clean')
        self.assertIsNone(attack)
        self.assertTrue(all(np.array_equal(y, labels) for y in log['labels']))
        self.assertTrue(all(row[3]['w'].tolist() == [1, 1, 1] for rows in log['rows'] for row in rows))
        self.assertEqual(len(history), 5)
        self.assertEqual(files, [f'round-{i:03}.npz' for i in range(5)])
        self.assertTrue(all('sent_l2' not in c for r in history for c in r['clients']))

    def test_label_attack_changes_training_labels_for_members_only(self):
        attack, labels, log, history, _ = self.run_loop('label_targeted-30')
        self.assertEqual(len(log['labels']), 4)
        for y in log['labels']:
            changed = np.flatnonzero(y != labels)
            self.assertTrue(len(changed) > 0 and np.all(labels[changed] == 2) and np.all(y[changed] == 3))

    def test_sign_flip_replaces_only_member_submissions_before_aggregation(self):
        attack, labels, log, history, _ = self.run_loop('sign_flip-30')
        members = set(attack.members)
        for rows in log['rows']:
            for i, before, after, sent, t in rows:
                expected = [-1, -1, -1] if i in members else [1, 1, 1]
                self.assertEqual(sent['w'].tolist(), expected)
        marked = {c['id'] for c in history[1]['clients'] if 'sent_l2' in c}
        self.assertEqual(marked, members)

    def test_attack_stops_after_the_window(self):
        reg = ia.load_registration()
        ids, labels = population()
        attack = ia.build_attack(reg, '5g-nidd', 17, 'label_targeted-30', WIDTHS, ids, labels, NAMES5G)
        log = dict(labels=[], rows=[])
        with tempfile.TemporaryDirectory() as t:
            folder = Path(t) / 'case'
            folder.mkdir()
            tier.train_tier(make_lib(log), folder, SimpleNamespace(device=SimpleNamespace(type='cpu')), {}, ids, labels,
                            17, WIDTHS, {}, 'ClusterFedAvg', (None, None, None), attack, NAMES5G, 98, Path(t))
        flags = [bool(np.any(y != labels)) for y in log['labels']]
        self.assertTrue(all(flags[:96]))
        self.assertFalse(any(flags[96:]))

    def test_tier_methods_are_allowed_only_in_heterogeneous_conditions(self):
        reg = ia.load_registration()
        for method in ia.TIER:
            ia.check_allowed(reg, 17, 'clean', 'HM', method)
            ia.check_allowed(reg, 17, 'clean', 'HSM', method)
            with self.assertRaises(ValueError):
                ia.check_allowed(reg, 17, 'clean', 'HS', method)


if __name__ == '__main__':
    unittest.main()
