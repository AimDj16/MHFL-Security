import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import grid_check as g


class Check(unittest.TestCase):
    def verdict(self, key, capacity, matrix, label):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            with ZipFile(t / 'a.zip', 'w') as z:
                z.writestr('evidence/k/rounds.jsonl', json.dumps(dict(round=0, metrics={label: dict(confusion=[[1, 0], [0, 1]])})) + '\n')
            with ZipFile(t / 'r.zip', 'w') as z:
                z.writestr('run.json', json.dumps(dict(key=key, env=dict(host='H'))))
                z.writestr('delivered.jsonl.gz', gzip.compress((json.dumps(dict(round=0, capacity=capacity, confusion=matrix)) + '\n').encode()))
            with ZipFile(t / 'a.zip') as a:
                return g.check(t / 'r.zip', (a,))['verdict']

    def test_verdicts(self):
        same = [[1, 0], [0, 1]]
        self.assertEqual(self.verdict('k', 'small', same, 'small'), 'IDENTICAL')
        self.assertEqual(self.verdict('k', 'large', same, 'shared'), 'IDENTICAL')
        self.assertEqual(self.verdict('k', 'small', same, 'large'), 'DIFFERENT')
        self.assertEqual(self.verdict('k', 'small', [[0, 1], [0, 1]], 'small'), 'DIFFERENT')
        self.assertEqual(self.verdict('other', 'small', same, 'small'), 'NOT IN ARCHIVE')

    def test_minutes_are_grouped_by_method(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / 'status').mkdir()
            (Path(t) / 'status/PC01.json').write_text(json.dumps(dict(minutes={
                'IDS-ATK-5g-nidd-42-HOMO-FedAvg-Small-clean': 2, 'IDS-ATK-ton-iot-211-HSM-DCFL-S4-label_random-30': 9,
                'IDS-ATK-ton-iot-42-HM-DCFL-S4-clean': 11})))
            self.assertEqual(g.minutes(t), {('5g-nidd', 'FedAvg-Small'): (1, 2, 2), ('ton-iot', 'DCFL-S4'): (2, 10, 11)})


if __name__ == '__main__':
    unittest.main()
