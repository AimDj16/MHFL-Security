import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_full as f  # noqa: E402
import ids_rounds as r  # noqa: E402
import image_analysis as a  # noqa: E402
import image_base as b  # noqa: E402
import image_core as k  # noqa: E402
import image_trust as t  # noqa: E402
from test_ids_rounds import write as write_ids  # noqa: E402
from test_image_trust import loss, write  # noqa: E402


def change(name, lines):
    """The noise arrives exactly as calculated in every model; it keeps three times as much in ClusterFedAvg."""
    if name == 'img-rounds.csv':
        for q in lines[1:]:
            d, _, c, m, cell, z = q[:6]
            key = 'FedAvg' if m.startswith('FedAvg') else m, z
            if cell == 'gaussian-30' and c in ('HOMO', 'HM') and key in k.noise(d):
                for n in range(2, 193):
                    q[7 + 3 * 193 + n] = (1 + k.noise(d)[key]) ** .5


class Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = write(Path(folder.name) / 'img-results.zip', change)
        write_ids(folder.name)
        cls.ids = Path(folder.name) / 'ids-clients.zip'

    def test_noise_of_one_average(self):
        for d in b.DATASETS:
            n, v = k.noise(d), {z: q * q for z, q in k.sigmas(d).items()}
            for z in t.SIZES:
                self.assertAlmostEqual(n['ClusterFedAvg', z] / n['FedAvg', z], 3)
            # every client one by one: 3 attackers per size, a parameter is averaged over the clients whose model holds it
            holds = dict(small=t.SIZES, medium=t.SIZES[1:], large=t.SIZES[2:])
            var = {part: sum(v[z] for z in who for _ in range(3)) / (10 * len(who)) ** 2 for part, who in holds.items()}
            self.assertAlmostEqual(n['HeteroFL', 'small'], 17326 * var['small'], 6)
            self.assertAlmostEqual(n['HeteroFL', 'medium'], 17326 * var['small'] + (68050 - 17326) * var['medium'], 6)
            self.assertAlmostEqual(n['HeteroFL', 'large'], 17326 * var['small'] + (68050 - 17326) * var['medium'] + (269722 - 68050) * var['large'], 6)
        self.assertAlmostEqual(k.sigmas('cifar10')['small'], 64 * .016373748574545564)
        got = a.Runs(self.path)
        self.assertAlmostEqual(k.length(got, 'cifar10', 42, 'HM', 'HeteroFL', 'large', (2,)) / k.noise('cifar10')['HeteroFL', 'large'], 1, 6)
        self.assertEqual(k.length(got, 'cifar10', 42, 'HM', 'HeteroFL', 'large', (1,)), 0)

    def test_contrasts_and_message_three(self):
        with b.images(self.path) as runs:
            for (name, methods, make), group in zip(f.CONTRASTS[:2], ('HM', 'HSM')):
                for m in methods:
                    for cell in b.CELLS:
                        self.assertEqual(k.damage(runs, 'cifar10', cell, k.H1[group][m]), f.values(runs, 'cifar10', cell, make(m)))
            clean, damage, left = k.together(runs, 'cifar10', 'FedRolex', 'gaussian-30')
            for u, v, w in zip(clean, damage, left):
                self.assertAlmostEqual(u - v, w, 6)
            self.assertAlmostEqual(clean[0], -35 / 3)
            low, high = (k.damage(runs, 'cifar10', 'sign_flip-30', k.H1['HSM']['ClusterFedAvg'], fill=q) for q in ('low', 'high'))
            self.assertLess(low[4], high[4])
            self.assertEqual(k.no_room(runs, 'cifar10', 'HeteroFL', 'gaussian-30')[:2], (0, 5))
            with mock.patch.object(k.s, 'score', lambda *q, **w: 1.):
                self.assertEqual(k.no_room(runs, 'cifar10', 'HeteroFL', 'gaussian-30')[0], 5)
            got = k.tally(runs, k.H1['HM'], b.MAIN)
            self.assertEqual((got['macro-F1'][0], got['rate'][0]), (18, 6))
            n, of, worst, best = k.wide(runs, 'cifar10', 'HM', 'HeteroFL', 'gaussian-30')
            self.assertEqual((n, of), (0, 5))
            self.assertAlmostEqual(worst - best, 2, 6)                                    # made-up damage: one point more per size
            self.assertEqual({(q[0], q[3]) for q in k.orders(runs)}, {('ClusterFedAvg', z) for z in t.SIZES} | {('HeteroFL', 'small'), ('HeteroFL', 'large')})
            x = next(q for q in k.orders(runs) if q[0] == 'HeteroFL' and q[3] == 'small')
            arm = lambda c, m: loss(('cifar10', 42, c, m, 'gaussian-30'), 'small')
            self.assertAlmostEqual(x[5][0], arm('HM', 'HeteroFL') - arm('HOMO', 'FedAvg-Small'), 6)
            page = k.page(runs)
            self.assertEqual({q: len(v) - 2 for q, v in page.items()}, {'C2 macro-F1': 18, 'C2 rate': 6, 'C2 low macro-F1': 24, 'C1 macro-F1': 14, 'C1 rate': 2, 'C3 macro-F1': 42, 'C3 rate': 6,
                                                                       'C4 macro-F1': 42, 'C4 rate': 6})
            self.assertIn('finished seeds', '\n'.join(page['C3 macro-F1']))
            rows = k.scales(runs)
            self.assertEqual({q[0] for q in rows} <= {'C1 HS - HOM', 'C2 HM - HOM', 'C3 HSM - HS', 'C4 combined'}, True)
            self.assertTrue(all(r.verdict(q[4]) in f.CLEAR for q in rows))
            lines = k.message([(r.Runs(self.ids), {'5g-nidd': '5G-NIDD'}), (runs, {'cifar10': 'CIFAR-10'})])
            self.assertEqual(len(lines), 2 + 3 * 2)
            self.assertIn('smallest', next(q for q in lines if q.startswith('| 30 % | CIFAR-10')))
        gap, points, percent, left, new, old = k.four(r.Runs(self.ids), '5g-nidd', 'ClusterFedAvg', 'sign_flip-20')
        for v, w in ((gap, -30), (points, 1), (percent, 9.5), (left, -31)):
            self.assertAlmostEqual(v[0], w, 6)
        self.assertEqual((round(new), round(old)), (39, 70))

    def test_wording(self):
        up, down, none = [5, 5.1, 5.2, 4.9, 5], [-5, -5.1, -5.2, -4.9, -5], [1, 1, 1, 1, -1]
        self.assertEqual([k.grade(up), k.grade(up, up), k.grade(up, down), k.grade(none, up), k.grade([1, None, 1, 1, 1])],
                         ['more, strong', 'more, strong', 'more, strong, no claim', 'no clear direction', 'collapsed runs'])

    def test_the_whole_report_runs(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(k.main([str(self.path), str(self.ids)]), 0)
        self.assertIn('smallest', said.getvalue())
        self.assertIn('mean 1.00', said.getvalue())
        self.assertIn('ton-iot', said.getvalue())
        self.assertEqual(r.DATASETS, ('5g-nidd', 'ton-iot'))


if __name__ == '__main__':
    unittest.main()
