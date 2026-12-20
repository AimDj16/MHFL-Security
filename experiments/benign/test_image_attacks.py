"""Synthetic tests for the image threat interventions; no image files or GPU."""
import unittest

import numpy as np

from image_attacks import ImageAttack


class ImageAttackTests(unittest.TestCase):
    def setUp(self):
        self.owner = np.repeat(np.arange(30), 10)
        self.strata = np.repeat(np.arange(3), 10)
        self.labels = np.tile(np.arange(10), 30)

    def make(self, kind, percent=10, **settings):
        return ImageAttack(dict(kind=kind, percent=percent, **settings),
                           self.owner, self.strata, self.labels, 42)

    def test_nested_balanced_assignment(self):
        a, b, c = (self.make('A1', p, fraction=1) for p in (10, 20, 30))
        self.assertEqual([len(v.members) for v in (a, b, c)], [3, 6, 9])
        self.assertTrue(set(a.members) < set(b.members) < set(c.members))
        for group in range(3):
            self.assertEqual(sum(self.strata[list(b.members)] == group), 2)

    def test_random_flip_changes_only_selected_rows(self):
        attack = self.make('A1', fraction=.5)
        changed = attack.labels
        chosen = np.concatenate(list(attack.positions.values()))
        self.assertEqual(len(chosen), 15)
        self.assertTrue(np.all(changed[chosen] != self.labels[chosen]))
        np.testing.assert_array_equal(changed[np.setdiff1d(np.arange(300), chosen)],
                                      self.labels[np.setdiff1d(np.arange(300), chosen)])
        np.testing.assert_array_equal(self.labels, np.tile(np.arange(10), 30))
        self.assertEqual(attack.manifest()['affected_positions'][str(attack.members[0])]['count'], 5)

    def test_full_fraction_flips_every_assigned_row(self):
        for percent, count in ((10,30),(20,60),(30,90)):
            attack = self.make('A1',percent=percent,fraction=1.0)
            changed = np.flatnonzero(attack.labels != self.labels)
            expected = np.flatnonzero(np.isin(self.owner,attack.members))
            self.assertEqual(len(changed),count)
            np.testing.assert_array_equal(changed,expected)

    def test_targeted_flip_and_zero_support(self):
        attack = self.make('A2', fraction=1, source=2, target=7)
        chosen = np.concatenate(list(attack.positions.values()))
        self.assertEqual(len(chosen), 3)
        self.assertTrue(np.all(self.labels[chosen] == 2))
        self.assertTrue(np.all(attack.labels[chosen] == 7))
        empty = self.labels.copy()
        empty[self.owner == attack.members[0]] = 1
        other = ImageAttack(attack.config, self.owner, self.strata, empty, 42)
        self.assertEqual(len(other.positions[attack.members[0]]), 0)

    def test_gaussian_only_changes_exposure_submission(self):
        attack = self.make('A3', mode='additive', sigma=.1)
        client = attack.members[0]
        base = {'w': np.zeros((3,), dtype=np.float32)}
        local = {'w': np.ones((3,), dtype=np.float32)}
        first = attack.submission(base, local, client, 0)
        np.testing.assert_array_equal(first['w'], attack.submission(base, local, client, 0)['w'])
        self.assertFalse(np.array_equal(first['w'], local['w']))
        self.assertIs(attack.submission(base, local, client, 96), local)
        self.assertIs(attack.submission(base, local, 29 if client != 29 else 28, 0), local)
        np.testing.assert_array_equal(local['w'], np.ones(3))

    def test_invalid_settings(self):
        for kind, settings in [('A2', dict(fraction=.5, source=1, target=1)),
                               ('A1', dict(fraction=float('nan'))),
                               ('A3', dict(mode='additive', sigma=0)),
                               ('A3', dict(sigma=1))]:
            with self.assertRaises(ValueError):
                self.make(kind, **settings)

    def test_tensor_labels_when_torch_available(self):
        try:
            import torch
        except ImportError:
            self.skipTest('PyTorch unavailable')
        attack = self.make('A1', fraction=1)
        original = torch.tensor(self.labels)
        changed = attack.training_labels(original)
        self.assertIs(changed, attack.training_labels(original))
        np.testing.assert_array_equal(changed.numpy(), attack.labels)
        np.testing.assert_array_equal(original.numpy(), self.labels)

    def test_manifest_binds_original_labels(self):
        attack = self.make('A1', fraction=.5)
        other = ImageAttack(attack.config, self.owner, self.strata,
                            (self.labels+1)%10, 42)
        self.assertNotEqual(attack.manifest()['labels_sha256'],
                            other.manifest()['labels_sha256'])


if __name__ == '__main__':
    unittest.main()
