import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_clients as x  # noqa: E402
from test_ids_deep import MEMBERS, WAYS, make  # noqa: E402

CELLS = ('clean', 'label_random-10', 'label_random-20', 'label_random-30', 'sign_flip-30')
RUNS = [('Grid-v1', '5g-nidd', 42, 'HM', 'HeteroFL', c) for c in CELLS]
KEY = '5g-nidd', 42, 'HM', 'HeteroFL'
HURT = [[10, 0, 0], [0, 10, 0], [4, 0, 6]]          # 4 of 20 attack rows called Benign


def grid(root):
    """Finished: clean and random flip. Attackers 0-2, then 0-5, then 0-8. Honest Small clients lose 20 pp in rounds 1-96."""
    for cell, members in zip(CELLS, ([], MEMBERS[:3], MEMBERS[:6], MEMBERS)):
        make(root, 'HeteroFL', cell, False, members)


def checkpoints(path, last, tiers):
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, 'w') as z:
        for r in range(last + 1):
            score = dict(macro_f1=.9 - r / 100, confusion=HURT)
            record = dict(round=r, tiers={s: score for s in x.SIZES}) if tiers else dict(round=r, **score)
            b = io.BytesIO()
            np.savez(b, record=json.dumps(record), w=np.zeros(2))
            z.writestr(f'run/round-{r:03}.npz', b.getvalue())


def table(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


class Clients(unittest.TestCase):
    def test_known_answers_from_files_to_zip(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            grid(t)
            checkpoints(t / 'Collapsed-v1/IDS-ATK-5g-nidd-42-HM-HeteroFL-sign_flip-30-PC01.zip', 40, False)
            checkpoints(t / 'Collapsed-v1/IDS-ATK-ton-iot-211-HSM-DCFL-S4-sign_flip-30-PC05.zip', 70, True)
            (t / 'Collapsed-v1/notes.zip').write_bytes(b'')
            ways = dict(WAYS, **{'ton-iot': dict(source_id=2, target_id=0)})
            for _ in range(2):                                        # the second pass continues from the stored part
                said = io.StringIO()
                with mock.patch.object(x, 'plan', lambda: ({KEY: RUNS}, ways)), contextlib.redirect_stdout(said):
                    self.assertEqual(x.main(['--e6', str(t), '--out', str(t / 'out')]), 0)
            self.assertIn('4 finished runs and 2 collapsed runs', said.getvalue())
            self.assertIn('finished file exists too: ton-iot 211 HSM DCFL-S4 sign_flip-30', said.getvalue())
            self.assertIn('NOT RECOGNISED, left out: notes.zip', said.getvalue())
            self.assertNotIn('MISSING', said.getvalue())
            with self.assertRaisesRegex(SystemExit, 'No Grid-v1 folder'):
                x.main(['--e6', str(t / 'nowhere'), '--out', str(t / 'out')])
            with ZipFile(t / 'out/ids-clients.zip') as z:
                self.assertEqual(sorted(z.namelist()), ['ids-clients.csv', 'ids-rounds.csv', 'ids-rows.csv'])

            rows = table(t / 'out/ids-rows.csv')
            self.assertEqual(len(rows), 30 * 3)
            self.assertEqual([(r['size'], r['attacks_from'], r['rows']) for r in rows if r['class'] == 'UDP'][:10],
                             [('small', '10', '0'), ('medium', '10', '0'), ('large', '10', '10'), ('small', '20', '10'),
                              ('medium', '20', '10'), ('large', '20', '10'), ('small', '30', '10'), ('medium', '30', '10'),
                              ('large', '30', '10'), ('small', '', '10')])

            got = {(r['cell'], int(r['client'])): r for r in table(t / 'out/ids-clients.csv')}
            self.assertEqual(len(got), 4 * 21)
            self.assertEqual({i for _, i in got}, set(range(9, 30)))
            self.assertEqual([float(got['clean', 9][f'accuracy_{w}']) for w in x.WINDOWS], [59, 59, 59, 59])
            self.assertEqual([float(got['label_random-10', 9][f'accuracy_{w}']) for w in x.WINDOWS], [39, 39, 39, 59])
            self.assertEqual(float(got['label_random-10', 10]['accuracy_65_96']), 60)      # Medium is not hurt

            line = {(r['method'], r['cell'], r['size']): r for r in table(t / 'out/ids-rounds.csv')}
            self.assertEqual(len(line), 4 * 3 + 1 + 3)                # the stopped HeteroFL run has a Large score only
            hit = line['HeteroFL', 'label_random-30', 'small']
            self.assertEqual([hit[k] for k in ('last_round', 'f1_096', 'f1_097', 'ev_096', 'ev_097')],
                             ['256', '50.0', '90.0', '20.0', '0.0'])
            stop = line['HeteroFL', 'sign_flip-30', 'large']
            self.assertEqual([stop[k] for k in ('last_round', 'f1_000', 'f1_040', 'f1_041', 'ev_040', 'ev_256')],
                             ['40', '90.0', '50.0', '', '20.0', ''])
            self.assertEqual(line['DCFL-S4', 'sign_flip-30', 'medium']['f1_070'], '20.0')

    def test_blocks_must_share_rows_attackers_and_sizes(self):
        h = dict(counts=[[1, 2]] * 30, classes=['a', 'b'], owner='x', sizes=['small'] * 30, attacks_from=[None] * 30)
        hs, hsm = ('5g-nidd', 42, 'HS', 'FedAvg'), ('5g-nidd', 42, 'HSM', 'FedRolex')
        self.assertEqual(len(x.holders([(hs, dict(h, sizes=None)), (hsm, h)])), 60)
        for change in (dict(owner='y'), dict(attacks_from=[10] * 30), dict(counts=[[2, 1]] * 30)):
            with self.assertRaisesRegex(ValueError, 'other rows or attackers'):
                x.holders([(hs, dict(h, sizes=None)), (hsm, dict(h, **change))])
        with self.assertRaisesRegex(ValueError, 'other client sizes'):
            x.holders([(hsm, h), (('5g-nidd', 42, 'HM', 'FedDF'), dict(h, sizes=['large'] * 30))])

    def test_names_and_the_whole_plan(self):
        for name, want in (('IDS-ATK-ton-iot-42-HSM-ClusterFedAvg-sign_flip-30-PC06.zip', 'ton-iot 42 HSM ClusterFedAvg sign_flip-30'),
                           ('IDS-ATK-ton-iot-211-HSM-DCFL-S4-sign_flip-30.zip', 'ton-iot 211 HSM DCFL-S4 sign_flip-30'),
                           ('IDS-ATK-5g-nidd-701-HS-FedAvg-Small-label_toward_benign-10-PC02.zip', '5g-nidd 701 HS FedAvg-Small label_toward_benign-10')):
            self.assertEqual(' '.join(x.NAME.match(name).groups()), want)
        groups, _ = x.plan()
        self.assertEqual((len(groups), sum(map(len, groups.values()))), (160, 2080))


if __name__ == '__main__':
    unittest.main()
