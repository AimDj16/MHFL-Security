import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collapse_cause as c  # noqa: E402


class Cause(unittest.TestCase):
    def test_shares_and_groups(self):
        counts = [[10, 0, 1] for _ in range(30)]
        counts[0], counts[1] = [0, 300, 0], [0, 100, 0]
        self.assertEqual(c.shares(counts, {0}, [0, 1, 2], ['a', 'b', 'c']), [(75.0, 'b', 400)])
        self.assertAlmostEqual(c.push(counts, {0}, [0, 1, 2]), 100 * 200 / 411)
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'ton-iot-42' / 'IDS-ATK-ton-iot-42-HSM-ClusterFedAvg-label_random-30-results.zip'
            p.parent.mkdir()
            with ZipFile(p, 'w') as z:
                z.writestr('manifest.json', json.dumps(dict(widths=[128, 32, 64] * 10, classes=['a', 'b', 'c'], attack=dict(members=[0, 5]))))
                z.writestr('allocation.json', json.dumps(dict(counts=counts)))
            _, members, groups, _ = c.load(t, 'ton-iot', 42, 30)
            self.assertEqual((members, groups['small'][:2], groups['large'][:2]), ({0, 5}, [1, 4], [0, 3]))


if __name__ == '__main__':
    unittest.main()
