import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pilot_direction as pd

RULE = json.loads(pd.RULE.read_text())


def rows(value):
    return [dict(round=str(r), source_to_target=str(value if 65 <= r <= 96 else 0.0)) for r in range(257)]


class Pilot(unittest.TestCase):
    def found(self, reg, ben):
        out = {}
        for s in RULE['seeds']:
            for c in RULE['conditions']:
                out[('5g-nidd', 'registered', s, c)] = pd.window_mean(rows(reg)) * 100
                out[('5g-nidd', 'toward_benign', s, c)] = pd.window_mean(rows(ben)) * 100
        return out

    def test_window_mean_needs_all_rounds(self):
        with self.assertRaises(ValueError):
            pd.window_mean(rows(0.1)[:90])

    def test_only_benign_converts(self):
        r = pd.decide(self.found(0.0, 0.05), RULE)['5g-nidd']
        self.assertTrue(r['toward_benign']['converts'])
        self.assertFalse(r['registered']['converts'])
        self.assertIn('additional primary', r['action'])

    def test_neither(self):
        r = pd.decide(self.found(0.0, 0.0099), RULE)['5g-nidd']
        self.assertIn('null', r['action'])

    def test_one_failing_run_blocks_conversion(self):
        found = self.found(0.0, 0.05)
        found[('5g-nidd', 'toward_benign', 29, 'HS')] = 0.9
        self.assertFalse(pd.decide(found, RULE)['5g-nidd']['toward_benign']['converts'])

    def test_missing_runs_are_incomplete(self):
        self.assertTrue(pd.decide({}, RULE)['ton-iot']['action'].startswith('INCOMPLETE'))


if __name__ == '__main__':
    unittest.main()
