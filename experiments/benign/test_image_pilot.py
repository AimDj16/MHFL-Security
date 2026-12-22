import collections
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import image_pilot as ip
from image_attacks import ImageAttack

OWNER = np.arange(3000) % 30
LABELS = np.arange(3000) // 30 % 10
STRATA = np.random.default_rng([17, 90]).permutation(np.repeat(np.arange(3), 10))
NAMES = dict(cifar10=['airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck'])


class Pilot(unittest.TestCase):
    def setUp(self):
        self.reg = ip.load_registration()

    def build(self, cell):
        return ip.build(self.reg, 'cifar10', 17, cell, OWNER, STRATA, LABELS, NAMES['cifar10'])

    def test_assignment_covers_every_cell_once_with_a_clean_run_per_pc(self):
        seen = collections.Counter((d, s, c) for d, s, cells in self.reg['assignment'].values() for c in cells)
        self.assertEqual(set(self.reg['assignment']), {f'PC{n}' for n in range(17, 25)})
        self.assertTrue(all(v == (2 if k[2] == 'clean' else 1) for k, v in seen.items()))
        self.assertEqual(len(seen), 2 * 2 * 8)
        self.assertTrue(all(cells[0] == 'clean' for _, _, cells in self.reg['assignment'].values()))

    def test_all_attacks_hit_the_same_nine_clients(self):
        members = {self.build(c).members for c in ('label_random', 'label_targeted', 'sign_flip', 'gaussian-m16')}
        self.assertEqual(len(members), 1)
        self.assertEqual(len(members.pop()), 9)

    def test_sign_flip_reverses_the_update_only_for_members_in_the_window(self):
        a = self.build('sign_flip')
        base, local = {'w': np.ones(4, 'f4')}, {'w': np.full(4, 1.5, 'f4')}
        out = a.submission(base, local, a.members[0], 95)['w']
        np.testing.assert_array_equal(out, np.full(4, .5, 'f4'))
        self.assertEqual(out.dtype, np.float32)
        self.assertIs(a.submission(base, local, a.members[0], 96), local)
        self.assertIs(a.submission(base, local, next(i for i in range(30) if i not in a.members), 0), local)
        self.assertEqual(a.manifest()['config'], dict(kind='sign_flip', percent=30))
        self.assertTrue(isinstance(a, ImageAttack) and a.kind == 'A3')

    def test_targeted_flip_moves_only_the_registered_source(self):
        a = self.build('label_targeted')
        changed = a.labels != LABELS
        self.assertTrue(changed.any() and np.all(LABELS[changed] == 1) and np.all(a.labels[changed] == 9))
        with self.assertRaises(ValueError):
            ip.build(self.reg, 'cifar10', 17, 'label_targeted', OWNER, STRATA, LABELS, NAMES['cifar10'][::-1])

    def test_gaussian_scales_the_width_8_reference_and_other_levels_are_refused(self):
        self.assertAlmostEqual(self.build('gaussian-m16').config['sigma'], 16 * 0.010948379570711488)
        with self.assertRaises(ValueError):
            self.build('gaussian-m2')

    def test_queue_skips_finished_retries_failures_and_copies_results_only(self):
        with tempfile.TemporaryDirectory() as t:
            t, log, bad = Path(t), [], {'sign_flip'}
            args = SimpleNamespace(pc='PC17', work=t / 'w', cloud=t / 'c', backup=t / 'b', repo=t, root=t)

            def launch(cell, out):
                log.append(cell)
                if cell in bad:
                    return 1, out.with_name('none.log')
                out.mkdir(exist_ok=True)
                (out / 'rounds.csv').write_text('x')
                (out / 'round-000.npz').write_bytes(b'x')
                ip.seal(out)
                return 0, out.with_name('none.log')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(ip.queue(args, launch), 1)
                self.assertEqual(log, ['clean', 'label_random', 'sign_flip', 'label_targeted', 'sign_flip'])
                log.clear(), bad.clear()
                self.assertEqual(ip.queue(args, launch), 0)
            self.assertEqual(log, ['sign_flip'])
            self.assertEqual(len(list((t / 'c').rglob('*-results.zip'))), 4)
            self.assertEqual(len(list((t / 'c').rglob('*.zip'))), 4)
            self.assertEqual(len(list((t / 'b').rglob('*.zip'))), 4)


if __name__ == '__main__':
    unittest.main()
