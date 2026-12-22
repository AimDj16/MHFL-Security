import collections
import contextlib
import io
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

import ids_attacked as ia
import ids_grid as g


def authorised(multiplier=0.5):
    reg = json.loads(json.dumps(ia.load_registration()))
    reg['confirmatory_execution_authorised'] = True
    reg['attacks']['gaussian']['sigma_multiplier'] = multiplier
    return reg


class Plan(unittest.TestCase):
    def setUp(self):
        self.reg = ia.load_registration()
        self.rows = g.plan(self.reg)

    def test_every_run_appears_exactly_once(self):
        names = [g.name_of(r) for r in self.rows]
        self.assertEqual(len(names), 2 * 16 * 5 * 12)
        self.assertEqual(len(set(names)), len(names))

    def test_each_block_stays_on_one_pc_and_starts_with_its_clean_control(self):
        blocks = collections.defaultdict(list)
        for r in self.rows:
            blocks[r['dataset'], r['seed'], r['condition'], r['method']].append(r)
        self.assertEqual(len(blocks), 160)
        for rows in blocks.values():
            self.assertEqual(len({r['pc'] for r in rows}), 1)
            self.assertEqual([r['cell'] for r in rows], g.CELLS)

    def test_pcs_are_balanced_and_configurations_move_between_them(self):
        self.assertEqual(set(collections.Counter(r['pc'] for r in self.rows).values()), {120})
        where = collections.defaultdict(set)
        for r in self.rows:
            where[r['dataset'], r['condition'], r['method']].add(r['pc'])
        self.assertTrue(all(len(v) == 5 for v in where.values()))

    def test_locks_follow_the_registration(self):
        closed = {r['cell'] for r in self.rows if not g.locked(self.reg, r)}
        if not self.reg['confirmatory_execution_authorised']:
            self.assertEqual(closed, {'clean'})
        self.assertTrue(all(not g.locked(authorised(), r) for r in self.rows))
        partly = {r['cell'].split('-')[0] for r in self.rows if g.locked(authorised(None), r)}
        self.assertEqual(partly, {'gaussian'})


class Runner(unittest.TestCase):
    def session(self, tmp, launch, **extra):
        args = SimpleNamespace(pc='PC01', take=None, root=tmp, cloud=tmp / 'cloud', backup=tmp / 'backup', dry_run=False,
                               **dict(dict(limit=3, workers=1), **extra))
        with contextlib.redirect_stdout(io.StringIO()) as text:
            code = g.run(args, authorised(), tmp / 'work', launch)
        return code, text.getvalue()

    def make(self, broken=(), log=None):
        def launch(args, row, out):
            log.append(out.name)
            path = out.with_name(out.name + '.log')
            if out.name in broken:
                path.write_text('Traceback\nboom')
                return 1, path
            for end in ('.zip', '-results.zip'):
                f = out.with_name(out.name + end)
                f.write_bytes(out.name.encode() + end.encode())
                Path(str(f) + '.sha256').write_text(g.sha(f) + '\n')
            return 0, path
        return launch

    def test_failure_is_retried_reported_and_does_not_stop_the_rest(self):
        with tempfile.TemporaryDirectory() as t:
            t, log = Path(t), []
            names = [g.name_of(r) for r in g.plan(authorised()) if r['pc'] == 'PC01'][:3]
            code, text = self.session(t, self.make({names[1]}, log))
            self.assertEqual(code, 1)
            self.assertEqual(log, [names[0], names[1], names[2], names[1]])
            self.assertIn('boom', text)
            status = json.loads((t / 'cloud/status/PC01.json').read_text())
            self.assertEqual((status['finished'], list(status['failures'])), (2, [names[1]]))
            log.clear()
            code, _ = self.session(t, self.make((), log))
            self.assertEqual(code, 0)
            self.assertEqual(log[0], names[1])
            self.assertNotIn(names[0], log)

    def test_results_go_to_the_cloud_and_full_archives_to_the_backup(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.session(t, self.make((), []))
            self.assertEqual(len(list((t / 'cloud').rglob('*-results.zip'))), 3)
            self.assertFalse([p for p in (t / 'cloud').rglob('*.zip') if not p.name.endswith('-results.zip')])
            self.assertEqual(len(list((t / 'backup').rglob('*.zip'))), 3)

    def test_two_workers_overlap_and_finish_every_run_once(self):
        with tempfile.TemporaryDirectory() as t:
            t, log, lock, now, peak = Path(t), [], threading.Lock(), [0], [0]
            plain = self.make((), log)

            def launch(args, row, out):
                with lock:
                    now[0] += 1
                    peak[0] = max(peak[0], now[0])
                time.sleep(0.05)
                result = plain(args, row, out)
                with lock:
                    now[0] -= 1
                return result
            code, text = self.session(t, launch, limit=6, workers=2)
            self.assertEqual((code, peak[0], len(log), len(set(log))), (0, 2, 6, 6))
            status = json.loads((t / 'cloud/status/PC01.json').read_text())
            self.assertEqual((status['finished'], status['current']), (6, None))
            self.assertIn('2 at a time', text)

    def test_an_exception_in_one_run_is_only_a_failure(self):
        with tempfile.TemporaryDirectory() as t:
            def launch(args, row, out):
                raise OSError('disk')
            code, text = self.session(Path(t), launch)
            self.assertEqual(code, 1)
            self.assertIn('disk', text)

    def test_unreachable_cloud_does_not_stop_the_grid(self):
        with tempfile.TemporaryDirectory() as t:
            t, log = Path(t), []
            (t / 'cloud').write_text('not a folder')
            code, text = self.session(t, self.make((), log))
            self.assertEqual((code, len(log)), (0, 3))
            self.assertIn('COPY PROBLEM', text)


if __name__ == '__main__':
    unittest.main()
