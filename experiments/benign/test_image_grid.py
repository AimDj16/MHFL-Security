import collections
import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import image_grid as g

REG = g.load_registration()
ROWS = g.plan(REG)
NOW = datetime(2026, 12, 23, 12, tzinfo=timezone.utc)


class Plan(unittest.TestCase):
    def test_matches_the_policy(self):
        policy = json.loads((g.CONFIG / 'IMG-POLICY-v1.1.json').read_text(encoding='utf8'))
        main = [r for r in ROWS if r['cell'] in g.CELLS]
        kinds = [sum(r['cell'] in c for r in ROWS) for c in (g.CELLS, g.BOOSTED, g.PLACED)]
        self.assertEqual((kinds, len({g.name_of(r) for r in ROWS})), ([1440, 160, 120], 1720))
        self.assertEqual(policy['seeds_in_order'], REG['seeds'])
        want = {'clean' if k == 'clean' else f'{k}-{p}' for k, v in policy['cells'].items() for p in v}
        self.assertEqual(want, set(g.CELLS))
        for c, ms in policy['configurations'].items():
            self.assertEqual(set(ms), set(REG['configurations'][c]))
        blocks = collections.defaultdict(list)
        for r in main:
            blocks[r['dataset'], r['seed'], r['condition'], r['method']].append(r['cell'])
        self.assertEqual(len(blocks), 160)
        self.assertTrue(all(v == g.CELLS for v in blocks.values()))
        for d, e in policy['settings']['label_targeted']['events'].items():
            self.assertEqual(e, [REG['events'][d]['source'], REG['events'][d]['target']])

    def test_order_and_equal_shares(self):
        keys = [((r['cell'] in g.BOOSTED) + 2 * (r['cell'] in g.PLACED), REG['seeds'].index(r['seed']), r['cell'] in g.CELLS and r['method'] == 'FedRolex')
                for r in ROWS]
        self.assertEqual(keys, sorted(keys))
        share = collections.Counter((r['phase'], r['pc']) for r in ROWS)
        for n in {r['phase'] for r in ROWS}:
            v = [share[n, p] for p in g.PCS]
            self.assertTrue(min(v) >= 1 and max(v) - min(v) <= 1)

    def test_gaussian_stays_locked_until_registered(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'r.json'
            for value, count in ((None, 160), (64, 0)):
                p.write_text(json.dumps(dict(REG, gaussian_multiplier=value)))
                reg = g.load_registration(p)
                self.assertEqual(sum(g.locked(reg, r) for r in ROWS), count)
            p.write_text(json.dumps(dict(REG, gaussian_multiplier=2)))
            with self.assertRaises(ValueError):
                g.load_registration(p)
        for bad in ('gaussian-10', 'sign_flip-20-large', 'x-30'):
            with self.assertRaises(ValueError):
                g.parse(bad)


class Choice(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.work = Path(t.name)

    def pick(self, pc, done=(), claims=None, given_up=(), shared=True):
        return g.choose(ROWS, pc, self.work, set(done), claims or {}, set(given_up), NOW, shared)

    def test_own_share_then_help_in_the_same_phase_then_the_next_phase(self):
        first = [r for r in ROWS if r['phase'] == 0]
        mine = [r for r in first if r['pc'] == 'PC17']
        self.assertEqual(self.pick('PC17'), mine[0])
        self.assertEqual(self.pick('PC17', [g.name_of(mine[0])]), mine[1])
        done = {g.name_of(r) for r in mine}
        helped = self.pick('PC17', done)
        self.assertNotEqual(helped['pc'], 'PC17')
        self.assertNotEqual(helped, [r for r in first if r['pc'] == helped['pc']][0])   # not the run its owner starts with
        self.assertEqual(self.pick('PC17', done, shared=False)['phase'], 1)
        self.assertEqual(self.pick('PC17', {g.name_of(r) for r in first})['phase'], 1)
        self.assertIsNone(self.pick('PC17', {g.name_of(r) for r in ROWS}))

    def test_claims_block_others_until_stale_and_never_the_owner_of_the_claim(self):
        mine = next(r for r in ROWS if r['pc'] == 'PC01')
        n = g.name_of(mine)
        self.assertEqual(self.pick('PC01', claims={n: {'PC01': NOW}}), mine)
        self.assertNotEqual(self.pick('PC01', claims={n: {'PC05': NOW - timedelta(hours=1)}}), mine)
        self.assertEqual(self.pick('PC01', claims={n: {'PC05': NOW - timedelta(hours=6)}}), mine)

    def test_an_interrupted_run_comes_first(self):
        later = [r for r in ROWS if r['phase'] == 3][0]
        (self.work / g.name_of(later) / 'run').mkdir(parents=True)
        self.assertEqual(self.pick('PC20'), later)
        self.assertNotEqual(self.pick('PC20', [g.name_of(later)]), later)


class Fleet(unittest.TestCase):
    def test_pcs_joining_late_complete_everything_once_and_seeds_in_order(self):
        """Simulated clock: 8 PCs start, 16 join later. Claims and results are visible at once."""
        with tempfile.TemporaryDirectory() as t:
            t, clock, log = Path(t), [0.], []
            rows = [r for r in ROWS if r['phase'] < 3 and not g.locked(REG, r)]
            clouds = {p: g.Cloud(t / 'c', p, lambda: NOW + timedelta(hours=clock[0])) for p in g.PCS}
            ready = {p: 0. if int(p[2:]) > 16 else 9. for p in g.PCS}
            running = {}
            while ready or running:
                clock[0], pc = min([(h, p) for p, h in ready.items()] + [(e, p) for p, (e, _) in running.items()])
                if pc in running:
                    r = running.pop(pc)[1]
                    f = t / 'c' / f"{r['dataset']}-{r['seed']}"
                    f.mkdir(exist_ok=True)
                    (f / (g.name_of(r) + '-results.zip')).touch()
                ready.pop(pc, None)
                done, claims = clouds[pc].read(rows)
                r = g.choose(rows, pc, t / 'w' / pc, done, claims, set(), clouds[pc].now(), True)
                if r:
                    clouds[pc].claim(g.name_of(r))
                    log.append((clock[0], r))
                    running[pc] = clock[0] + (.5 if r['condition'] == 'HOMO' else 1.3), r
            names = [g.name_of(r) for _, r in log]
            self.assertEqual((len(names), len(set(names))), (len(rows), len(rows)))
            first211 = min(h for h, r in log if r['seed'] == 211)
            last42 = max(h for h, r in log if r['seed'] == 42)
            self.assertLessEqual(last42, first211 + 1.4)


class Runner(unittest.TestCase):
    def test_run_deliver_retry_and_resume(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            args = SimpleNamespace(pc='PC17', work=t / 'w', cloud=t / 'c', backup=t / 'd', repo=t, root=t, limit=4, dry_run=False)
            mine = [g.name_of(r) for r in ROWS if r['pc'] == 'PC17' and not g.locked(REG, r)][:4]
            tries, broken = [], {mine[1]}

            def launch(args, r, out):
                name = g.name_of(r)
                tries.append(name)
                (out / 'run').mkdir(parents=True, exist_ok=True)
                (out / 'run/round-000.npz').write_bytes(b'x')
                if name in broken:
                    out.with_name(name + '.log').write_text('boom')
                    return 1, out.with_name(name + '.log')
                if name == mine[2]:
                    (out / 'collapse.json').write_text('{}')
                for e in ('.zip', '-results.zip'):
                    p = args.work / (name + e)
                    p.write_bytes(name.encode())
                    Path(str(p) + '.sha256').write_text(g.sha(p) + '\n')
                return 0, out.with_name('none.log')
            quiet = contextlib.redirect_stdout(io.StringIO())
            with quiet:
                self.assertEqual(g.run(args, REG, launch, lambda p: 100), 1)
            self.assertEqual(tries, [mine[0], mine[1], mine[1], mine[2]])  # one retry, then the queue goes on
            self.assertEqual(list((args.work / mine[0] / 'run').iterdir()), [])  # copied to D:, loose files removed
            self.assertTrue((args.work / mine[1] / 'run/round-000.npz').exists())
            found = sorted(p.name for p in (t / 'c').rglob('*.zip'))
            self.assertEqual(found, sorted(f'{n}-results.zip' for n in (mine[0], mine[2])))
            self.assertEqual(len(list((t / 'd').rglob('*.zip'))), 2)
            status = json.loads((t / 'c/status/PC17.json').read_text())
            self.assertEqual((status['collapsed'], list(status['failures'])), ([mine[2]], [mine[1]]))
            tries.clear(), broken.clear()
            args.limit = 2
            with quiet:
                self.assertEqual(g.run(args, REG, launch, lambda p: 100), 0)
            self.assertEqual(tries, [mine[1], mine[3]])
            with quiet:
                g.run(args, REG, launch, lambda p: 5)
            self.assertEqual(len(tries), 2)  # too little disk space: nothing started

    def test_checkpoints_stay_when_the_backup_drive_is_missing(self):
        with tempfile.TemporaryDirectory() as t:
            t, r = Path(t), ROWS[0]
            n = g.name_of(r)
            (t / n / 'run').mkdir(parents=True)
            (t / n / 'run/round-000.npz').write_bytes(b'x')
            for e in ('.zip', '-results.zip'):
                (t / (n + e)).write_bytes(b'z')
                (t / (n + e + '.sha256')).write_text(g.sha(t / (n + e)))
            self.assertEqual(g.deliver(t, r, None, None), [])
            (t / 'file').write_text('')
            self.assertEqual(len(g.deliver(t, r, None, t / 'file')), 1)
            self.assertTrue((t / n / 'run/round-000.npz').exists())


if __name__ == '__main__':
    unittest.main()
