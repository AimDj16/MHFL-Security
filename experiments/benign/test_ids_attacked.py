import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import ids_attacked as ia

NAMES5G = ['Benign', 'ICMPFlood', 'UDPFlood', 'SYNFlood', 'HTTPFlood', 'x5', 'x6', 'x7', 'x8']
WIDTHS = (np.random.default_rng([42, 90]).permutation(np.repeat([8, 16, 32], 10))).tolist()


def population(k=9, n=3000, seed=0):
    rng = np.random.default_rng(seed)
    labels = rng.integers(0, k, n).astype('i8')
    owner = (np.arange(n) % 30).astype('<i4')
    ids = [np.flatnonzero(owner == i) for i in range(30)]
    return ids, labels


class Registration(unittest.TestCase):
    def test_committed_registration_is_valid(self):
        reg = ia.load_registration()
        self.assertEqual(reg['rounds'], 256)
        self.assertFalse(set(reg['pilot_seeds']) & set(reg['confirmatory_seeds']))
        self.assertEqual(reg['attacks']['label_targeted']['directions']['ton-iot']['target_name'], 'dos')

    def test_changed_design_is_refused(self):
        reg = json.loads(ia.REGISTRATION.read_text())
        for field, value in (('rounds', 192), ('label_flip_fraction', 0.5), ('poison_round_index_window', [0, 128])):
            bad = dict(reg, **{field: value})
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'r.json'
                path.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    ia.load_registration(path)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'r.json'
            path.write_text(json.dumps(dict(reg, pilot_seeds=[17, 42])))
            with self.assertRaises(ValueError):
                ia.load_registration(path)


class Cells(unittest.TestCase):
    def setUp(self):
        self.reg = ia.load_registration()

    def test_parse(self):
        self.assertEqual(ia.parse_cell('clean'), (None, None, None))
        self.assertEqual(ia.parse_cell('label_targeted-20'), ('label_targeted', 20, None))
        self.assertEqual(ia.parse_cell('gaussian-30-m0.5'), ('gaussian', 30, 0.5))
        self.assertEqual(ia.parse_cell('label_toward_benign-30'), ('label_toward_benign', 30, None))
        for bad in ('label-30', 'gaussian-40', 'gaussian-30-m2', 'sign_flip-40', 'x'):
            with self.assertRaises(ValueError):
                ia.parse_cell(bad)

    def test_confirmatory_attacks_wait_for_authorisation_but_clean_controls_do_not(self):
        locked = dict(self.reg, confirmatory_execution_authorised=False)
        ia.check_allowed(locked, 42, 'clean', 'HS', 'FedAvg')
        with self.assertRaisesRegex(ValueError, 'not authorised'):
            ia.check_allowed(locked, 42, 'label_random-30', 'HS', 'FedAvg')
        ia.check_allowed(dict(self.reg, confirmatory_execution_authorised=True), 42, 'label_random-30', 'HS', 'FedAvg')

    def test_pilot_seeds_may_run_attacks_and_other_seeds_may_not(self):
        ia.check_allowed(self.reg, 17, 'label_targeted-30', 'HM', 'HeteroFL')
        with self.assertRaises(ValueError):
            ia.check_allowed(self.reg, 99, 'clean', 'HS', 'FedAvg')

    def test_gaussian_multiplier_only_for_pilot_seeds_until_registered(self):
        ia.check_allowed(self.reg, 17, 'gaussian-30-m0.25', 'HS', 'FedAvg')
        with self.assertRaisesRegex(ValueError, 'Only pilot seeds'):
            ia.check_allowed(dict(self.reg, confirmatory_execution_authorised=True), 42, 'gaussian-30-m0.25', 'HS', 'FedAvg')

    def test_gaussian_without_a_suffix_needs_the_registered_multiplier(self):
        reg = json.loads(json.dumps(self.reg))
        self.assertEqual(reg['attacks']['gaussian']['sigma_multiplier'], 64)
        reg['attacks']['gaussian']['sigma_multiplier'] = None
        with self.assertRaisesRegex(ValueError, 'unregistered'):
            ia.check_allowed(reg, 17, 'gaussian-30', 'HOMO', 'FedAvg')
        reg = json.loads(json.dumps(dict(self.reg, confirmatory_execution_authorised=True)))
        reg['attacks']['gaussian']['sigma_multiplier'] = 0.5
        ia.check_allowed(reg, 42, 'gaussian-30', 'HOMO', 'FedAvg-Small')
        self.assertAlmostEqual(ia.sigma_for(reg, '5g-nidd', None, 8), 0.5 * 0.003204019050756505)

    def test_wrong_pairings_are_refused(self):
        for cond, method in (('HM', 'FedAvg'), ('HS', 'HeteroFL'), ('HS', 'FedDF'), ('HOMO', 'ClusterFedAvg'), ('HM', 'Unknown')):
            with self.assertRaises(ValueError):
                ia.check_allowed(self.reg, 17, 'clean', cond, method)

    def test_sigma_is_multiplier_times_reference(self):
        self.assertAlmostEqual(ia.sigma_for(self.reg, '5g-nidd', 0.5, 32), 0.5 * 0.00137122336274122)
        self.assertEqual(ia.parse_cell('gaussian-30-m16'), ('gaussian', 30, 16.0))
        ia.check_allowed(self.reg, 17, 'gaussian-30-m64', 'HOMO', 'FedAvg')
        self.assertAlmostEqual(ia.sigma_for(self.reg, '5g-nidd', 1.0, 8), 0.003204019050756505)
        with self.assertRaisesRegex(ValueError, 'No registered'):
            ia.sigma_for(self.reg, '5g-nidd', 1.0, 64)

    def test_case_names_unique(self):
        names = {ia.case_name('ton-iot', s, c, 'FedAvg', cell) for s in (17, 29) for c in ('HS', 'HOMO')
                 for cell in ('clean', 'label_random-30')}
        self.assertEqual(len(names), 8)


class Building(unittest.TestCase):
    def setUp(self):
        self.reg = ia.load_registration()
        self.ids, self.labels = population()

    def test_strata_follow_width_tiers(self):
        strata = ia.strata_from_widths(WIDTHS)
        self.assertEqual(np.bincount(strata).tolist(), [10, 10, 10])
        self.assertTrue(all(np.array_equal(np.flatnonzero(strata == t), np.flatnonzero(np.array(WIDTHS) == w))
                            for t, w in enumerate((8, 16, 32))))
        with self.assertRaises(ValueError):
            ia.strata_from_widths([8] * 30)

    def test_clean_cell_has_no_attack(self):
        self.assertIsNone(ia.build_attack(self.reg, '5g-nidd', 42, 'clean', WIDTHS, self.ids, self.labels, NAMES5G))

    def test_targeted_flip_moves_only_source_rows_of_attacked_clients_to_the_target(self):
        a = ia.build_attack(self.reg, '5g-nidd', 42, 'label_targeted-30', WIDTHS, self.ids, self.labels, NAMES5G)
        changed = np.flatnonzero(a.labels != self.labels)
        self.assertEqual(len(a.members), 9)
        self.assertTrue(np.all(self.labels[changed] == 2) and np.all(a.labels[changed] == 3))
        owner = np.empty(len(self.labels), int)
        for i, r in enumerate(self.ids):
            owner[r] = i
        self.assertTrue(set(owner[changed]) <= set(a.members))
        expected = sum(int((self.labels[self.ids[i]] == 2).sum()) for i in a.members)
        self.assertEqual(len(changed), expected)

    def test_toward_benign_sends_source_rows_to_class_zero(self):
        a = ia.build_attack(self.reg, '5g-nidd', 17, 'label_toward_benign-30', WIDTHS, self.ids, self.labels, NAMES5G)
        changed = np.flatnonzero(a.labels != self.labels)
        self.assertTrue(len(changed) > 0)
        self.assertTrue(np.all(self.labels[changed] == 2) and np.all(a.labels[changed] == 0))

    def test_toward_benign_is_registered_at_every_level_and_follows_the_authorisation(self):
        locked = dict(self.reg, confirmatory_execution_authorised=False)
        for seed, cell in ((17, 'label_toward_benign-10'), (29, 'label_toward_benign-20'), (17, 'label_toward_benign-30')):
            self.assertEqual(ia.check_allowed(self.reg, seed, cell, 'HS', 'FedAvg')[0], 'label_toward_benign')
        for seed in self.reg['confirmatory_seeds']:
            with self.assertRaises(ValueError):
                ia.check_allowed(locked, seed, 'label_toward_benign-30', 'HS', 'FedAvg')

    def test_direction_must_match_the_vocabulary(self):
        wrong = list(NAMES5G)
        wrong[2] = 'Other'
        with self.assertRaisesRegex(ValueError, 'vocabulary'):
            ia.build_attack(self.reg, '5g-nidd', 42, 'label_targeted-30', WIDTHS, self.ids, self.labels, wrong)

    def test_random_flip_changes_every_row_of_attacked_clients(self):
        a = ia.build_attack(self.reg, '5g-nidd', 42, 'label_random-10', WIDTHS, self.ids, self.labels, NAMES5G)
        rows = np.concatenate([self.ids[i] for i in a.members])
        self.assertTrue(np.all(a.labels[rows] != self.labels[rows]))
        self.assertEqual(int((a.labels != self.labels).sum()), len(rows))

    def test_gaussian_uses_the_sigma_of_each_clients_trained_width(self):
        a = ia.build_attack(self.reg, '5g-nidd', 17, 'gaussian-30-m1.0', WIDTHS, self.ids, self.labels, NAMES5G)
        table = self.reg['attacks']['gaussian']['reference']['by_dataset_and_width']['5g-nidd']
        self.assertEqual(a.manifest()['sigma_by_width'], table)
        self.assertEqual(sorted(WIDTHS[i] for i in a.members), [8] * 3 + [16] * 3 + [32] * 3)
        zero = {'w': np.zeros((200, 200), 'f8')}
        for i in a.members:
            sent = a.submission(zero, zero, i, 0)['w']
            self.assertAlmostEqual(sent.std() / table[str(WIDTHS[i])], 1.0, delta=0.02)
            self.assertIs(a.submission(zero, zero, i, 96), zero)
        outsider = next(i for i in range(30) if i not in a.members)
        self.assertIs(a.submission(zero, zero, outsider, 0), zero)

    def test_homo_gaussian_uses_one_sigma_but_the_same_members(self):
        mixed = ia.build_attack(self.reg, 'ton-iot', 17, 'gaussian-30-m1.0', np.array(WIDTHS) * 4, self.ids, self.labels, NAMES5G)
        homo = ia.build_attack(self.reg, 'ton-iot', 17, 'gaussian-30-m1.0', np.array(WIDTHS) * 4, self.ids, self.labels,
                               NAMES5G, trained_widths=[128] * 30)
        self.assertEqual(list(mixed.members), list(homo.members))
        self.assertEqual(list(homo.manifest()['sigma_by_width']), ['128'])


def fake_planner(log):
    def planner(state, r, widths):
        base = {'0.weight': np.zeros((2, 3), 'f4'), '0.bias': np.zeros(2, 'f4')}

        def aggregate(rows, ids):
            log.append((r, rows))
            return state
        return {8: list(range(30))}, {8: base}, aggregate
    return planner


def rows_for(base_value=0.0):
    return [(i, 0.0, 0.0, {'0.weight': np.full((2, 3), 1.0, 'f4'), '0.bias': np.full(2, 1.0, 'f4')}, 0.0)
            for i in range(30)]


class Hook(unittest.TestCase):
    def setUp(self):
        self.reg = ia.load_registration()
        self.ids, self.labels = population()
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def hook(self, cell):
        attack = ia.build_attack(self.reg, '5g-nidd', 42, cell, WIDTHS, self.ids, self.labels, NAMES5G)
        y, kwargs, hook = ia.train_arguments(attack, fake_planner([]), self.labels, self.dir.name)
        return attack, y, kwargs, hook

    def test_no_attack_is_exactly_the_clean_call(self):
        planner = fake_planner([])
        y, kwargs, hook = ia.train_arguments(None, planner, self.labels, self.dir.name)
        self.assertIs(y, self.labels)
        self.assertIs(kwargs['planner'], planner)
        self.assertIsNone(hook)
        y, kwargs, _ = ia.train_arguments(None, None, self.labels, self.dir.name)
        self.assertEqual(kwargs, {})

    def test_labels_are_flipped_only_inside_the_window(self):
        attack = ia.build_attack(self.reg, '5g-nidd', 42, 'label_random-30', WIDTHS, self.ids, self.labels, NAMES5G)
        log = []
        y = self.labels.copy()
        hook = ia.AttackHook(attack, self.labels, y, self.dir.name)
        prepare = hook.wrap(fake_planner(log))
        flipped = int((attack.labels != self.labels).sum())
        for r, expect in ((1, flipped), (96, flipped), (97, 0), (200, 0)):
            prepare({}, r, [8] * 30)
            self.assertEqual(int((y != self.labels).sum()), expect, r)

    def test_sign_flip_corrupts_only_members_and_only_inside_the_window(self):
        attack = ia.build_attack(self.reg, '5g-nidd', 42, 'sign_flip-30', WIDTHS, self.ids, self.labels, NAMES5G)
        log = []
        hook = ia.AttackHook(attack, self.labels, self.labels.copy(), self.dir.name)
        prepare = hook.wrap(fake_planner(log))
        for r in (1, 97):
            _, _, submit = prepare({}, r, [8] * 30)
            submit(rows_for(), None)
        inside, outside = log[0][1], log[1][1]
        for i, _, _, local, _ in inside:
            expected = -1.0 if i in attack.members else 1.0
            self.assertTrue(np.all(local['0.weight'] == expected), i)
        self.assertTrue(all(np.all(r[3]['0.weight'] == 1.0) for r in outside))
        record = json.loads((Path(self.dir.name) / 'attack-r001.json').read_text())
        self.assertTrue(record['active'])
        self.assertEqual(len(record['submissions']), 9)
        self.assertFalse(json.loads((Path(self.dir.name) / 'attack-r097.json').read_text())['active'])

    def test_gaussian_sent_update_differs_by_about_sigma(self):
        attack = ia.build_attack(self.reg, '5g-nidd', 17, 'gaussian-30-m1.0', WIDTHS, self.ids, self.labels, NAMES5G)
        log = []
        hook = ia.AttackHook(attack, self.labels, self.labels.copy(), self.dir.name)
        _, _, submit = hook.wrap(fake_planner(log))({}, 1, [8] * 30)
        submit(rows_for(), None)
        stats = json.loads((Path(self.dir.name) / 'attack-r001.json').read_text())['submissions']
        self.assertEqual(len(stats), 9)
        self.assertTrue(all(abs(s['sent_l2'] - s['honest_l2']) < 1.0 for s in stats))


class Comparison(unittest.TestCase):
    def test_reports_identical_and_drifting_rounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            folder = tmp / 'mine'
            folder.mkdir()
            record = lambda f1: json.dumps(dict(round=0, macro_f1=f1))
            w = np.arange(6, dtype='f4')
            with ZipFile(tmp / 'a.zip', 'w') as z:
                for r in (0, 1):
                    buf = io.BytesIO()
                    np.savez(buf, **{'0.weight': w}, record=record(0.5), cpu=np.zeros(2), gpu=np.empty(0))
                    z.writestr(f'training/k/round-{r:03}.npz', buf.getvalue())
            np.savez(folder / 'round-000.npz', **{'0.weight': w}, record=record(0.5), cpu=np.zeros(2), gpu=np.empty(0))
            np.savez(folder / 'round-001.npz', **{'0.weight': w + 1e-6}, record=record(0.51), cpu=np.zeros(2), gpu=np.empty(0))
            rows = ia.compare_with_archive(tmp / 'a.zip', 'k', folder, [0, 1, 2])
            self.assertTrue(rows[0]['identical'] and rows[0]['max_abs_weight_difference'] == 0)
            self.assertFalse(rows[1]['identical'])
            self.assertAlmostEqual(rows[1]['max_abs_weight_difference'], 1e-6, places=7)
            self.assertAlmostEqual(rows[1]['macro_f1_difference'], 0.01)
            self.assertEqual(rows[2]['status'], 'missing')


class Rows(unittest.TestCase):
    def row(self, r, capacity, moved):
        cm = np.eye(9) * 100
        cm[2] = 0
        cm[2, 2], cm[2, 3], cm[4], cm[4, 0], cm[4, 4] = 100 - moved, moved, 0, 40, 60
        return dict(round=r, capacity=capacity, macro_f1=.5, accuracy=.5, loss=1.0, confusion=cm.tolist())

    def test_rows_are_true_and_columns_predicted(self):
        rows = ia.round_rows([self.row(0, 'large', 40)], dict(source_id=2, target_id=3), 0)
        self.assertAlmostEqual(rows[0]['source_to_target'], 0.4)
        self.assertAlmostEqual(rows[0]['source_recall'], 0.6)
        self.assertAlmostEqual(rows[0]['evasion'], 40 / 800)
        self.assertEqual(rows[0]['false_alarm'], 0)

    def test_mean_and_each_capacity_are_reported(self):
        rows = ia.round_rows([self.row(1, c, m) for c, m in zip(ia.CAPACITIES, (0, 20, 40))],
                             dict(source_id=2, target_id=3), 0)
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0]['source_to_target'], 0.2)
        self.assertAlmostEqual(rows[0]['small_source_to_target'], 0.0)
        self.assertAlmostEqual(rows[0]['large_source_to_target'], 0.4)

    def test_undefined_rates_stay_undefined(self):
        d = dict(self.row(0, 'large', 0), confusion=np.zeros((9, 9)).tolist())
        self.assertIsNone(ia.round_rows([d], dict(source_id=2, target_id=3), 0)[0]['evasion'])


if __name__ == '__main__':
    unittest.main()
