import collections
import unittest

import numpy as np

import ids_attacked as ia
import ids_grid
import image_grid
import placement
from image_attacks import ImageAttack

IDS, IMG = ia.load_registration(), image_grid.load_registration()
STRATA = np.repeat([0, 1, 2], 10)
WIDTHS = np.repeat([32, 64, 128], 10)


def world(seed=0, classes=8):
    """30 clients of 40 rows. Class 2 sits mostly with clients 4, 11 and 23; twenty clients have none."""
    rng = np.random.default_rng(seed)
    owner = np.repeat(np.arange(30), 40)
    labels = rng.choice([c for c in range(classes) if c != 2], size=1200)
    for client, n in ((4, 30), (11, 25), (23, 20), (1, 3), (5, 2), (9, 1)):
        labels[np.flatnonzero(owner == client)[:n]] = 2
    return owner, labels


class Placement(unittest.TestCase):
    def test_arms_pick_holders_and_non_holders(self):
        owner, labels = world()
        high, share = placement.members(owner, labels, 2, 'high', 42)
        none, zero = placement.members(owner, labels, 2, 'none', 42)
        self.assertEqual(high, (4, 11, 23))
        self.assertAlmostEqual(share, 75 / 81)
        self.assertEqual(zero, 0.0)
        self.assertFalse(set(high) & set(none))
        self.assertEqual(none, placement.members(owner, labels, 2, 'none', 42)[0])

    def test_image_flip_equals_the_main_attack_on_the_same_clients(self):
        owner, labels = world(classes=10)
        for config in (dict(kind='A1', percent=10, fraction=1.0),
                       dict(kind='A2', percent=10, fraction=1.0, source=2, target=4)):
            plain = ImageAttack(config, owner, STRATA, labels, 42)
            moved = ImageAttack(config, owner, STRATA, labels, 42)
            chosen = plain.members
            original = placement.members
            placement.members = lambda *a, **k: (chosen, 0.0)
            try:
                placement.apply_images(moved, owner, labels, 2, 'high')
            finally:
                placement.members = original
            self.assertTrue(np.array_equal(plain.labels, moved.labels))

    def test_image_attack_touches_only_the_chosen(self):
        owner, labels = world(classes=10)
        a = placement.apply_images(ImageAttack(dict(kind='A2', percent=10, fraction=1.0, source=2, target=4),
                                               owner, STRATA, labels, 42), owner, labels, 2, 'high')
        changed = np.flatnonzero(a.labels != labels)
        self.assertEqual(set(owner[changed]), {4, 11, 23})
        self.assertEqual(len(changed), 75)

    def test_ids_cells(self):
        names = ['Benign', 'HTTPFlood', 'UDPFlood', 'SYNFlood', 'a', 'b', 'c', 'd']
        owner, labels = world()
        labels = np.where(labels == 2, 1, np.where(labels == 1, 2, labels))      # HTTPFlood is the rare class
        ids = [np.flatnonzero(owner == i) for i in range(30)]
        for arm, wanted in (('high', {4, 11, 23}), ('none', None)):
            flip = ia.build_attack(IDS, '5g-nidd', 42, f'label_random-10-{arm}', WIDTHS, ids, labels, names)
            sign = ia.build_attack(IDS, '5g-nidd', 42, f'sign_flip-10-{arm}', WIDTHS, ids, labels, names)
            self.assertEqual(flip.members, sign.members)
            self.assertEqual(len(flip.members), 3)
            self.assertEqual(int((flip.labels != labels).sum()), 120)
            self.assertEqual(set(owner[flip.labels != labels]), set(flip.members))
            if wanted:
                self.assertEqual(set(flip.members), wanted)
            self.assertEqual(flip.manifest()['placement']['arm'], arm)
            base = {'w': np.zeros(3, 'f4')}
            local = {'w': np.ones(3, 'f4')}
            self.assertEqual(sign.submission(base, local, sign.members[0], 0)['w'][0], -1)
            honest = next(i for i in range(30) if i not in sign.members)
            self.assertIs(sign.submission(base, local, honest, 0), local)

    def test_helpers_that_start_together_take_different_runs(self):
        import tempfile
        from datetime import datetime, timezone
        from pathlib import Path
        rows, now = image_grid.plan(IMG, 'place'), datetime.now(timezone.utc)
        with tempfile.TemporaryDirectory() as t:
            pick = lambda pc, claims: image_grid.choose(rows, pc, Path(t), set(), claims, set(), now, True)
            first = {pc: pick(pc, {}) for pc in image_grid.PCS[6:16]}
            self.assertTrue(all(r['pc'] == pc and r['cell'] == 'clean' for pc, r in first.items()))   # own share first
            # Four owners not started yet, six at their first run: helpers see no claim of each other.
            claims = {image_grid.name_of(first[pc]): {pc: now} for pc in image_grid.PCS[10:16]}
            helped = [image_grid.name_of(pick(pc, claims)) for pc in image_grid.PCS[:6] + image_grid.PCS[16:]]
            self.assertEqual(len(set(helped)), 14)
            self.assertFalse(set(helped) & set(claims))
            self.assertFalse(set(helped[:6]) & {image_grid.name_of(r) for r in first.values()})   # PC01 to PC06
            # An owner leaves a run that a helper has claimed.
            taken = {image_grid.name_of(first['PC07']): {'PC01': now}}
            self.assertNotEqual(image_grid.name_of(pick('PC07', taken)), image_grid.name_of(first['PC07']))

    def test_image_worker_builds_every_placement_cell(self):
        import image_grid_worker as w
        names = dict(cifar10=['airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck'])
        owner = np.repeat(np.arange(30), 40)
        labels = np.random.default_rng(0).integers(2, 10, size=1200)
        for client, class_id in ((4, 0), (11, 0), (23, 0), (2, 1), (13, 1), (27, 1)):
            labels[np.flatnonzero(owner == client)[:20]] = class_id
        mark = dict(owner=owner.tolist(), matching_strata=STRATA.tolist())
        for cell in placement.cells('images')[1:]:
            a = w.build(IMG, 'cifar10', 42, cell, mark, WIDTHS, labels, names['cifar10'])
            self.assertEqual((len(a.members), a.config['placement']), (3, placement.split(cell)[1]))
            self.assertEqual(a.config['class_id'], 1 if cell.startswith('label_targeted') else 0)
            a.manifest()

    def test_plans(self):
        a, b = ids_grid.plan(IDS, 'place'), image_grid.plan(IMG, 'place')
        self.assertEqual((len(a), len(b)), (60, 60))
        self.assertEqual(len({ids_grid.name_of(r) for r in a}), 60)
        self.assertEqual(len({image_grid.name_of(r) for r in b}), 60)
        self.assertEqual({r['pc'] for r in a + b}, set(ids_grid.PCS))
        for rows in (a, b):
            where = collections.defaultdict(set)
            for r in rows:
                where[r['dataset'], r['seed']].add(r['pc'])
                self.assertIsNone(ids_grid.locked(IDS, r) if r['dataset'] in ('5g-nidd', 'ton-iot') else None)
            self.assertTrue(all(len(v) == 1 for v in where.values()))
        for r in b:
            if r['cell'] != 'clean':
                image_grid.parse(r['cell'])


if __name__ == '__main__':
    unittest.main()
