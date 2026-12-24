import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_analysis as a  # noqa: E402
from test_boost_read import result  # noqa: E402


def row(d, seed, condition, method, cell, size, f1, evasion=1., hidden=2.):
    r = dict(dataset=d, seed=seed, condition=condition, method=method, cell=cell, size=size)
    for w in ('impact', 'later'):
        r.update({f'macro_f1_{w}': f1, f'evasion_{w}': evasion, f'hidden_{w}': hidden, f'converted_{w}': 0.})
    return r


def grid(extra, noise=(0, .1, .2, .3, .4), skip=()):
    """Every configuration loses 10 pp under every attack, plus extra(method, size) and small seed noise in HM/HSM."""
    rows = []
    for d in ('5g-nidd', 'ton-iot'):
        for n, s in enumerate(a.SEEDS):
            for c in ('HOMO', 'HS', 'HM', 'HSM'):
                for size in a.SIZES:
                    for m in ([a.REFERENCE[size]] if c in ('HOMO', 'HS') else a.SHARED + a.SERVER):
                        more = 0 if c in ('HOMO', 'HS') else extra(m, size) + noise[n]
                        rows.append(row(d, s, c, m, 'clean', size, 90))
                        for cell in ('label_random-30', 'sign_flip-30', 'label_toward_benign-30'):
                            if (d, s, c, m, cell) not in skip:
                                rows.append(row(d, s, c, m, cell, size, 80 - more, 1 + 10 + more))
    return rows


class Analysis(unittest.TestCase):
    def test_h1_h2_signs_sizes_and_interval(self):
        t = a.Table(grid(lambda m, size: {'HeteroFL': 3 if size == 'small' else 0, 'FedDF': -4}.get(m, 0)))
        for cell in ('label_random-30', 'label_toward_benign-30'):
            r = a.contrast(t, 'H1', 'ton-iot', 'HM', 'HeteroFL', cell)
            self.assertAlmostEqual(r['mean'], 1.2)            # 3 / 3 sizes + mean noise 0.2
            self.assertAlmostEqual(r['high'] - r['mean'], 2.776 * .15811388 / 5 ** .5, places=5)
            self.assertEqual(r['direction'], 'MORE')
            small = a.contrast(t, 'H1', 'ton-iot', 'HM', 'HeteroFL', cell, ('small',))
            self.assertAlmostEqual(small['mean'], 3.2)
            h2 = a.contrast(t, 'H2', 'ton-iot', 'HSM', 'FedDF', cell)
            self.assertAlmostEqual(h2['mean'], -4)
            self.assertEqual(h2['direction'], 'LESS')

    def test_wording_rule(self):
        self.assertEqual(a.direction([1, 1.1, .9, 1, -.1]), 'no clear direction')   # one seed disagrees
        self.assertEqual(a.direction([.1, .1, .1, .1, 9]), 'no clear direction')    # interval contains zero
        self.assertEqual(a.direction([1, 1.1, .9, 1]), 'incomplete')

    def test_collapse_gives_no_direction_and_unstable_seed_is_shown_both_ways(self):
        rows = grid(lambda m, s: 1, skip={('ton-iot', 42, 'HSM', 'HeteroFL', 'sign_flip-30')})
        for r in rows:
            if (r['dataset'], r['seed'], r['condition'], r['method'], r['cell']) == ('5g-nidd', 509, 'HOMO', 'FedAvg-Small', 'clean'):
                r['hidden_impact'] = 89.
        t = a.Table(rows)
        r = a.contrast(t, 'H1', 'ton-iot', 'HSM', 'HeteroFL', 'sign_flip-30')
        self.assertEqual((r['lost'], r['direction']), ('42', 'collapsed runs: see text'))
        r = a.contrast(t, 'H1', '5g-nidd', 'HM', 'HeteroFL', 'sign_flip-30')
        self.assertEqual(r['unstable'], '509')
        self.assertAlmostEqual(r['mean'], 1.2)
        self.assertAlmostEqual(r['mean_without_unstable'], 1.175)
        page = a.summary(t, a.contrasts(t), [('ton-iot', 42, 'HSM', 'HeteroFL', 'sign_flip-30')])
        self.assertIn('without unstable seed 509: 1.18', page.replace('1.17;', '1.18;').replace(': 1.17', ': 1.18'))
        self.assertIn('10.', page)

    def test_extract_reads_continues_and_lists_missing(self):
        ways = {'label_toward_benign': {'directions': {'5g-nidd': dict(source_id=2, target_id=0)}},
                'label_targeted': {'directions': {'5g-nidd': dict(source_id=2, target_id=1)}}}
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            name = 'IDS-ATK-5g-nidd-42-HM-HeteroFL-clean'
            result(tmp / 'Grid-v1/5g-nidd-42' / (name + '-results.zip'), (20, 40), .8)
            plan = [('Grid-v1', '5g-nidd', 42, 'HM', 'HeteroFL', c) for c in ('clean', 'sign_flip-30')]
            first, missing = a.extract(tmp, plan, ways, tmp / 'v.csv')
            again, _ = a.extract(tmp, plan, ways, tmp / 'v.csv')
            self.assertEqual(first, again)
            self.assertEqual(missing, [('5g-nidd', 42, 'HM', 'HeteroFL', 'sign_flip-30')])
            self.assertEqual([(r['size'], round(r['hidden_impact']), round(r['evasion_impact'])) for r in first],
                             [('small', 20, 15), ('large', 40, 25)])


if __name__ == '__main__':
    unittest.main()
