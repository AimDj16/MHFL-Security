import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_deep as x  # noqa: E402

WIDTHS = [8, 16, 32] * 10
MEMBERS = list(range(9))
WAYS = {'5g-nidd': dict(source_id=2, target_id=0)}


def make(root, method, cell, tier, members):
    """Client i receives a model with accuracy .5 + i/100, minus .2 for honest Small clients in attacked rounds."""
    history = [dict(round=0, clients=[], server={})]
    for r in range(1, 257):
        rows = []
        for i, w in enumerate(WIDTHS):
            hurt = .2 if members and w == 8 and r <= 96 else 0
            c = dict(width=w, before=dict(accuracy=.5 + i / 100 - hurt), after=dict(accuracy=.9), l2=1. + (i // 3 % 2))
            rows.append(dict(c, id=i, samples=10) if tier else dict(c, client=i, n=10))
        server = {}
        if method == 'DCFL-S4':
            teacher = 'large' if r % 2 else 'small'
            server = dict(decision=dict(teacher=teacher, decisions=[
                dict(source=s, action='teacher' if s == teacher else 'accept' if s != 'medium' else 'restore',
                     before=[[8, 2], [2, 8]]) for s in x.SIZES]))
        history.append(dict(round=r, clients=rows, server=server))
    counts = [[5, 5, 0 if i in (0, 1) else 10] for i in range(30)]
    touched = {str(i): dict(count=counts[i][2]) for i in members}
    manifest = dict(widths=WIDTHS, classes=['Benign', 'other', 'UDP'],
                    attack=dict(members=members, affected_positions=touched) if members else None)
    lines = [json.dumps(dict(round=r, capacity=s, macro_f1=.5 if members and r <= 96 else .9,
                             confusion=[[10, 0, 0], [0, 10, 0], [4 if members and r <= 96 else 0, 0, 6 if members and r <= 96 else 10]]))
             for r in range(257) for s in x.SIZES]
    path = root / 'Grid-v1/5g-nidd-42' / f'IDS-ATK-5g-nidd-42-HM-{method}-{cell}-results.zip'
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, 'w') as z:
        z.writestr('history.json', json.dumps(history))
        z.writestr('manifest.json', json.dumps(manifest))
        z.writestr('allocation.json', json.dumps(dict(counts=counts)))
        z.writestr('delivered.jsonl.gz', gzip.compress('\n'.join(lines).encode()))


class Deep(unittest.TestCase):
    def test_known_answers_for_both_trainers(self):
        for method, tier in (('HeteroFL', False), ('DCFL-S4', True)):
            with tempfile.TemporaryDirectory() as t:
                t = Path(t)
                make(t, method, 'clean', tier, [])
                make(t, method, 'label_random-30', tier, MEMBERS)
                runs = [('Grid-v1', '5g-nidd', 42, 'HM', method, c) for c in ('clean', 'label_random-30', 'sign_flip-30')]
                got = x.block(t, runs, WAYS)
                clean, hit = got['runs']
                self.assertEqual(got['missing'], [f'5g-nidd 42 HM {method} sign_flip-30'])
                self.assertAlmostEqual(clean['honest_mean_impact'], 50 + sum(range(9, 30)) / 21)
                self.assertAlmostEqual(clean['honest_small_impact'] - hit['honest_small_impact'], 20)
                self.assertAlmostEqual(clean['honest_large_impact'], hit['honest_large_impact'])
                self.assertAlmostEqual(clean['honest_mean_later'], hit['honest_mean_later'])
                self.assertGreater(hit['honest_sd_impact'], clean['honest_sd_impact'])
                self.assertAlmostEqual(clean['honest_worst3_impact'], 60)
                self.assertEqual((hit['attackers'], hit['attackers_with_source']), (9, 7))
                self.assertAlmostEqual(hit['source_held_by_attackers_pct'], 25)          # 70 of 280
                self.assertAlmostEqual(hit['poisoned_rows_pct'], 100 * 70 / 580)
                self.assertIsNone(clean['source_held_by_attackers_pct'])
                if tier:
                    self.assertAlmostEqual(hit['teacher_large_impact'], .5)
                    self.assertEqual((hit['accept_medium_impact'], hit['accept_small_impact']), (0, 1))
                    self.assertEqual(hit['large_and_all_accepted_impact'], 0)
                    self.assertAlmostEqual(hit['validation_accuracy_impact'], 80)
                line = got['curves'][3]
                self.assertEqual((line['f1_12'], line['f1_13'], line['ev_12'], line['ev_32']), (50, 90, 20, 0))
                udp = [c for c in got['classes'] if c['class'] == 'UDP' and c['cell'] != 'clean'][0]
                self.assertEqual((udp['recall'], udp['to_benign'], udp['precision']), (60, 40, 100))


if __name__ == '__main__':
    unittest.main()
