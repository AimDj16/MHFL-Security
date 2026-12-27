import collections
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import ids_attacked as ia
import ids_grid
import image_grid
import repeat_seeds as r

IDS, IMG = ia.load_registration(), image_grid.load_registration()
SAME = {'FedAvg': 'FedAvg-Large'}


def cells(rows):
    out = collections.defaultdict(list)
    for x in rows:
        out[x['dataset'], x['seed'], x['condition'], SAME.get(x['method'], x['method'])].append(x['cell'])
    return out


class Repeat(unittest.TestCase):
    def setUp(self):
        self.ids, self.img = ids_grid.plan(IDS, 'repeat'), image_grid.plan(IMG, 'repeat')

    def test_seeds_are_new_and_follow_the_rule(self):
        prime = lambda n: all(n % k for k in range(2, int(n ** .5) + 1))
        self.assertEqual(list(r.SEEDS), [n for n in range(1001, 1100) if prime(n)][:5])
        self.assertFalse(set(r.SEEDS) & {*IDS['confirmatory_seeds'], *IDS['pilot_seeds'], *IMG['seeds']})

    def test_the_same_580_runs_on_both_sides(self):
        for rows, name in ((self.ids, ids_grid.name_of), (self.img, image_grid.name_of)):
            self.assertEqual((len(rows), len({name(x) for x in rows})), (290, 290))
            self.assertEqual(set(collections.Counter((x['dataset'], x['seed']) for x in rows).values()), {29})
        a, b = cells(self.ids), cells(self.img)
        self.assertEqual({k[1:]: sorted(v) for k, v in a.items()}, {k[1:]: sorted(v) for k, v in b.items()})

    def test_every_message_has_its_runs(self):
        for rows in (self.ids, self.img):
            have = cells(rows)
            for d in {x['dataset'] for x in rows}:
                for s in r.SEEDS:
                    need = [(c, f'FedAvg-{z}', 'sign_flip-30') for c in ('HOMO', 'HS') for z in ('Small', 'Medium', 'Large')]     # M1
                    need += [('HM', 'ClusterFedAvg', 'sign_flip-30')]                                                          # M2
                    need += [(c, m, f'sign_flip-{p}') for p in (20, 10) for c, m in [('HSM', 'ClusterFedAvg')] + [
                        ('HS', f'FedAvg-{z}') for z in ('Small', 'Medium', 'Large')]]                                          # M3, M4
                    need += [('HM', m, 'label_random-30') for m in ('ClusterFedAvg', 'FedDF', 'DCFL-S4')]                      # M5
                    for c, m, cell in need:
                        self.assertIn(cell, have[d, s, c, m])
                        self.assertEqual(have[d, s, c, m][0], 'clean')

    def test_ids_blocks_stay_on_one_pc_and_are_shared_out_evenly(self):
        where = collections.defaultdict(set)
        for x in self.ids:
            where[x['dataset'], x['seed'], x['condition'], x['method']].add(x['pc'])
        self.assertTrue(all(len(v) == 1 for v in where.values()))
        cost = collections.Counter()
        for x in self.ids:
            cost[x['dataset'], x['pc']] += 3 if x['method'] in r.SERVER else 1
        for d in ('5g-nidd', 'ton-iot'):
            v = [cost[d, p] for p in ids_grid.PCS]
            self.assertGreater(min(v), 0)
            self.assertLessEqual(max(v) - min(v), 6)                       # one server block
        for pc in ids_grid.PCS:
            seeds = [x['seed'] for x in self.ids if x['pc'] == pc]
            self.assertEqual(seeds, sorted(seeds))

    def test_image_shares_and_the_main_grids_do_not_change(self):
        n = collections.Counter((x['phase'], x['pc']) for x in self.img)
        self.assertEqual((min(n.values()), max(n.values()), len(n)), (2, 3, 5 * 24))
        self.assertEqual([x['seed'] for x in self.img], sorted(x['seed'] for x in self.img))
        for rows in (ids_grid.plan(IDS), image_grid.plan(IMG), ids_grid.plan(IDS, 'http')):
            self.assertFalse({x['seed'] for x in rows} & set(r.SEEDS))
        self.assertEqual((len(ids_grid.plan(IDS)), len(image_grid.plan(IMG))), (1920, 1720))

    def test_nothing_is_locked_and_other_seeds_still_are(self):
        self.assertFalse(any(ids_grid.locked(IDS, x) for x in self.ids) or any(image_grid.locked(IMG, x) for x in self.img))
        with self.assertRaises(ValueError):
            ia.check_allowed(IDS, 1033, 'clean', 'HOMO', 'FedAvg')

    def test_the_image_runner_uses_the_repeat_plan(self):
        with tempfile.TemporaryDirectory() as t:
            t, seen = Path(t), []

            def launch(args, x, out):
                seen.append(x)
                for e in ('.zip', '-results.zip'):
                    p = args.work / (out.name + e)
                    p.write_bytes(b'x')
                    Path(str(p) + '.sha256').write_text(image_grid.sha(p) + '\n')
                return 0, t / 'none.log'
            args = SimpleNamespace(part='repeat', pc='PC19', work=t / 'w', cloud=t / 'c', backup=None, repo=t, root=t, limit=3, dry_run=False)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(image_grid.run(args, IMG, launch, lambda p: 100), 0)
            self.assertEqual({x['seed'] for x in seen}, {r.SEEDS[0]})


if __name__ == '__main__':
    unittest.main()
