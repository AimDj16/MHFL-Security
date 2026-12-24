import contextlib
import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_combined  # noqa: E402
import ids_rounds as r  # noqa: E402
from ids_clients import FIELDS  # noqa: E402

LOSS = {'HOMO': 2, 'HM': 3, 'HS': 10}


def write(folder, stop=None):
    """Clean macro-F1 80 (HSM 50) and evasion 10. In rounds 1-96 the attack costs LOSS points; in HSM 10 + 1 + extra.

    extra: HeteroFL 20 plus 0..4 by seed, FedRolex -6, ClusterFedAvg 0. stop: (key, last round) of one collapsed run.
    """
    path = Path(folder) / 'ids-clients.zip'
    text = io.StringIO()
    w = csv.writer(text)
    w.writerow(FIELDS['rounds'])
    for d in r.DATASETS:
        for n, seed in enumerate(r.SEEDS):
            for c in ('HOMO', 'HM', 'HS', 'HSM'):
                for m in (('FedAvg',) if c in ('HOMO', 'HS') else r.MIXED):
                    loss = LOSS.get(c, 11 + {'HeteroFL': 20 + n, 'FedRolex': -6}.get(m, 0))
                    for size in r.SIZES:
                        for cell in ['clean', *ids_combined.CELLS]:
                            hit = [loss * (cell != 'clean' and 1 <= t <= 96) for t in range(257)]
                            key = d, seed, c, r.SAME[size] if m == 'FedAvg' else m, cell
                            last = stop[1] if stop and stop[0] == key else 256
                            w.writerow([*key, size, last, *((50 if c == 'HSM' else 80) - h if t <= last else '' for t, h in enumerate(hit)),
                                        *(10 + h if t <= last else '' for t, h in enumerate(hit))])
    with ZipFile(path, 'w') as z:
        z.writestr('ids-rounds.csv', text.getvalue())
    return path


class Rounds(unittest.TestCase):
    def test_known_answers(self):
        with tempfile.TemporaryDirectory() as t:
            runs = r.Runs(write(t))
        for cell in ('sign_flip-20', 'label_toward_benign-30'):                # macro-F1 drop and rise in evasion
            self.assertAlmostEqual(runs.damage('5g-nidd', 42, 'HS', 'FedAvg', cell), 10)
            for x, y in zip(runs.contrast('combined', '5g-nidd', cell, ('HeteroFL',)), (20, 21, 22, 23, 24)):
                self.assertAlmostEqual(x, y)
        self.assertAlmostEqual(runs.damage('5g-nidd', 42, 'HSM', 'ClusterFedAvg', 'sign_flip-20', relative=True), 22)       # 11 of 50
        self.assertAlmostEqual(runs.damage('5g-nidd', 42, 'HS', 'FedAvg', 'label_toward_benign-20', relative=True), 100 / 9)  # 10 of 90
        self.assertAlmostEqual(runs.damage('5g-nidd', 42, 'HS', 'FedAvg', 'sign_flip-20', window=range(225, 257)), 0)
        self.assertAlmostEqual(runs.damage('5g-nidd', 42, 'HS', 'FedAvg', 'sign_flip-20', window=range(93, 101)), 5)
        self.assertEqual(r.verdict(runs.contrast('combined', 'ton-iot', 'sign_flip-20', ('HeteroFL',))), 'MORE')
        self.assertEqual(r.verdict(runs.contrast('combined', 'ton-iot', 'sign_flip-20', ('FedRolex',))), 'LESS')
        self.assertAlmostEqual(runs.contrast('combined', 'ton-iot', 'sign_flip-20')[0], (20 - 6) / 3)

    def test_wording_and_luck(self):
        self.assertEqual(r.verdict([1, 1.1, .9, 1, -.1]), 'no clear direction')   # one seed disagrees
        self.assertEqual(r.verdict([.1, .1, .1, .1, 9]), 'no clear direction')    # interval contains zero
        self.assertEqual(r.verdict([-1, -1.1, -.9, -1, -1.2]), 'LESS')
        self.assertEqual(r.verdict([1, 1, None, 1, 1]), 'collapsed runs')
        self.assertIn('4 seeds, no interval', r.text([1, 1, None, 1, 1]))
        n, clear, mean, counts = r.luck([[1, 1.1, .9, 1, 1.2], [1, -1, 1, -1, 1], [1, 1, None, 1, 1]])
        self.assertEqual((n, clear, counts), (2, 1, [1] * 4 + [0] * 28))          # each contrast is clear under two patterns
        self.assertAlmostEqual(mean, 4 / 32)

    def test_collapsed_run_is_counted_low_and_high_and_never_dropped_silently(self):
        key = 'ton-iot', 42, 'HSM', 'ClusterFedAvg', 'sign_flip-30'
        with tempfile.TemporaryDirectory() as t:
            path = write(t, stop=(key, 80))
            runs = r.Runs(path)
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                self.assertEqual(ids_combined.main([t]), 0)
        x = runs.contrast('combined', 'ton-iot', 'sign_flip-30', ('ClusterFedAvg',))
        self.assertEqual((x[0], r.verdict(x)), (None, 'collapsed runs'))
        self.assertAlmostEqual(runs.damage(*key, fill='low'), 11)                  # 39 carried forward
        self.assertAlmostEqual(runs.damage(*key, fill='high'), 50 - 39 / 2)        # 16 of 32 rounds count as zero
        for part in ('4 seeds, no interval', 'ClusterFedAvg all sizes  high', 'keep their verdict', 'relative'):
            self.assertIn(part, said.getvalue())


if __name__ == '__main__':
    unittest.main()
