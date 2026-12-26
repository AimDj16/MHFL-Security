import unittest

import numpy as np

import ids_attacked as ia
import ids_grid as g
from boosting import Boosted, boost, factor_for

REG = ia.load_registration()


class Boosting(unittest.TestCase):
    def test_full_replacement_scale(self):
        """Thirty equal clients: the attackers' mean change enters the average with weight one."""
        rng = np.random.default_rng(0)
        base = {'a': rng.normal(size=(5, 4)).astype('f4')}
        change = rng.normal(size=(30, 5, 4)).astype('f4') * .01
        for percent in (10, 20, 30):
            m = 3 * percent // 10
            sent = [boost(base, {'a': base['a'] + c}, factor_for(percent))['a'] if i < m else base['a'] + c
                    for i, c in enumerate(change)]
            np.testing.assert_allclose(np.mean(sent, 0) - base['a'], change[:m].mean(0) + change[m:].sum(0) / 30, atol=2e-6)
        self.assertEqual(sent[0].dtype, np.float32)

    def test_bad_input_and_overflow_stop(self):
        with self.assertRaises(ValueError):
            boost({'a': np.zeros(2, 'f4')}, {'b': np.zeros(2, 'f4')}, 2)
        with self.assertRaisesRegex(ValueError, 'finite'):
            boost({'a': np.zeros(1, 'f4')}, {'a': np.full(1, 3e38, 'f4')}, 10 / 3)
        with self.assertRaises(ValueError):
            factor_for(50)

    def test_ids_attack_is_toward_benign_plus_the_boost(self):
        labels = np.random.default_rng(1).integers(0, 9, 3000)
        ids = np.array_split(np.random.default_rng(2).permutation(3000), 30)
        widths = [8, 16, 32] * 10
        d = REG['attacks']['label_toward_benign']['directions']['5g-nidd']
        names = [str(i) for i in range(9)]
        names[d['source_id']], names[d['target_id']] = d['source_name'], d['target_name']
        make = lambda cell: ia.build_attack(REG, '5g-nidd', 42, cell, widths, ids, labels, names)
        plain, attack = make('label_toward_benign-30'), make('boosted_target-30')
        self.assertIsInstance(attack, Boosted)
        self.assertEqual((attack.members, attack.factor), (plain.members, 100 / 30))
        for r in (0, 95, 96):
            np.testing.assert_array_equal(attack.training_labels(labels, r), plain.training_labels(labels, r))
        z, one = {'w': np.zeros(3, 'f4')}, {'w': np.ones(3, 'f4')}
        sent = {i for i in range(30) if attack.submission(z, one, i, 95) is not one}
        self.assertEqual(sent, set(plain.members))
        self.assertIs(attack.submission(z, one, plain.members[0], 96), one)
        self.assertEqual(attack.manifest()['boost_factor'], 100 / 30)

    def test_separate_grid_and_unchanged_main_grid(self):
        main, extra = g.plan(REG), g.plan(REG, 'boost')
        self.assertEqual((len(main), len(extra)), (1920, 160))
        self.assertFalse(any('boosted' in r['cell'] for r in main))
        self.assertTrue(all(sum(r['pc'] == p for r in extra) == 10 for p in g.PCS))
        block = lambda r: (r['pc'], r['dataset'], r['seed'], r['condition'], r['method'])
        self.assertEqual({block(r) for r in main}, {block(r) for r in extra})  # the PC that ran the clean control
        self.assertFalse(any(g.locked(REG, r) for r in extra))


    def test_httpflood_to_benign(self):
        labels = np.random.default_rng(1).integers(0, 9, 3000)
        ids = np.array_split(np.random.default_rng(2).permutation(3000), 30)
        names = ['Benign', 'ICMPFlood', 'UDPFlood', 'SYNFlood', 'HTTPFlood', 'SlowrateDoS', 'SYNScan', 'TCPConnectScan', 'UDPScan']
        make = lambda cell, n=names: ia.build_attack(REG, '5g-nidd', 42, cell, [8, 16, 32] * 10, ids, labels, n)
        old, plain, attack = make('label_toward_benign-30'), make('label_httpflood-30'), make('boosted_httpflood-30')
        self.assertEqual((attack.members, attack.factor), (old.members, 100 / 30))              # the same attacked clients
        mine = np.isin(np.arange(3000), np.concatenate([ids[i] for i in plain.members]))
        want = np.where(mine & (labels == 4), 0, labels)                                         # only their HTTPFlood rows
        for a in (plain, attack):
            np.testing.assert_array_equal(a.training_labels(labels, 95), want)
            np.testing.assert_array_equal(a.training_labels(labels, 96), labels)
        self.assertNotIsInstance(plain, Boosted)
        with self.assertRaisesRegex(ValueError, 'vocabulary'):
            make('label_httpflood-30', names[::-1])
        with self.assertRaises(Exception):
            ia.build_attack(REG, 'ton-iot', 42, 'label_httpflood-30', [32, 64, 128] * 10, ids, labels, names)

    def test_httpflood_grid(self):
        main, extra = g.plan(REG), g.plan(REG, 'http')
        block = lambda r: (r['pc'], r['dataset'], r['seed'], r['condition'], r['method'])
        self.assertEqual((len(main), len(extra), len({g.name_of(r) for r in extra})), (1920, 160, 160))
        self.assertTrue(all(sum(r['pc'] == p for r in extra) == 10 for p in g.PCS))
        self.assertEqual({block(r) for r in extra}, {block(r) for r in main if r['dataset'] == '5g-nidd'})
        self.assertFalse(any('httpflood' in r['cell'] for r in main) or any(g.locked(REG, r) for r in extra))


if __name__ == '__main__':
    unittest.main()
