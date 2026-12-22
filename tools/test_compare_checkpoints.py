import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import compare_checkpoints as c


def npz(weights, record):
    buf = io.BytesIO()
    np.savez(buf, w=np.asarray(weights, 'f4'), record=json.dumps(record))
    return buf.getvalue()


def archive(path, blobs):
    with ZipFile(path, 'w') as z:
        for name, blob in blobs.items():
            z.writestr(name, blob)


class Compare(unittest.TestCase):
    def run_pair(self, a, b):
        with tempfile.TemporaryDirectory() as tmp:
            pa, pb = Path(tmp) / 'a.zip', Path(tmp) / 'b.zip'
            archive(pa, {'k/round-000.npz': a})
            archive(pb, {'k/round-000.npz': b})
            return c.compare_archives(pa, pb)[0]['k/round-000.npz']

    def test_timing_differences_are_ignored_but_weights_and_metrics_are_not(self):
        base = dict(round=0, macro_f1=0.5, round_s=1.0, peak_gpu_bytes=5, clients=[dict(n=3, fit_s=2.0)])
        same = self.run_pair(npz([1, 2], base), npz([1, 2], dict(base, round_s=9.0, peak_gpu_bytes=7,
                                                              clients=[dict(n=3, fit_s=8.0)])))
        self.assertTrue(same['arrays_identical'] and same['record_identical'])
        weights = self.run_pair(npz([1, 2], base), npz([1, 2.0000002], base))
        self.assertFalse(weights['arrays_identical'])
        self.assertGreater(weights['max_abs_difference'], 0)
        metric = self.run_pair(npz([1, 2], base), npz([1, 2], dict(base, macro_f1=0.6)))
        self.assertTrue(metric['arrays_identical'])
        self.assertFalse(metric['record_identical'])
        self.assertIn('macro_f1', metric['record_difference'])

    def test_names_the_differing_array_and_ignores_the_context_hash(self):
        def blob(rng, context):
            buf = io.BytesIO()
            np.savez(buf, w=np.ones(3, 'f4'), cpu=np.asarray(rng, 'u1'), record=json.dumps(dict(round=0, context=context)))
            return buf.getvalue()
        r = self.run_pair(blob([1, 2], 'a'), blob([1, 3], 'b'))
        self.assertFalse(r['arrays_identical'])
        self.assertEqual(list(r['array_differences']), ['cpu'])
        self.assertTrue(r['record_identical'])

    def test_checksum_over_timing_fields_is_not_a_difference_but_changed_weights_still_are(self):
        def blob(w, seconds, checksum):
            buf = io.BytesIO()
            np.savez(buf, w=np.asarray(w, 'f4'), checksum=checksum, record=json.dumps(dict(round=0, round_s=seconds)))
            return buf.getvalue()
        same = self.run_pair(blob([1, 2], 1.0, 'aaa'), blob([1, 2], 9.0, 'bbb'))
        self.assertTrue(same['arrays_identical'] and same['record_identical'])
        changed = self.run_pair(blob([1, 2], 1.0, 'aaa'), blob([1, 2.5], 1.0, 'bbb'))
        self.assertFalse(changed['arrays_identical'])


if __name__ == '__main__':
    unittest.main()
