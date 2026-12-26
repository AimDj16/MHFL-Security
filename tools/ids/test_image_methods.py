import contextlib
import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import image_base as b  # noqa: E402
import image_methods as g  # noqa: E402
import image_trust as t  # noqa: E402
from test_ids_rounds import FIELDS  # noqa: E402
from test_image_trust import loss, write  # noqa: E402

NAMES = {'5g-nidd': ('ICMPFlood', 'UDPFlood', 'Benign', 'HTTPFlood'), 'ton-iot': ('mitm', 'ddos', 'normal', 'scanning')}      # the first is rare


def write_ids(folder):
    """HM, clean and random flip at 30 %. Every class has 90 % recall and precision. Under attack the server methods lose the rare class, the others lose 10 points everywhere."""
    rounds, classes, rows = [], [], []
    for d, names in NAMES.items():
        for i, seed in enumerate(r.SEEDS):
            for split in ('IID', 'non-IID'):
                rows += [[d, seed, split, n, z, '', 1 if n == names[0] else 100] for n in names for z in r.SIZES]
            for m in g.METHODS:
                for cell in ('clean', g.RANDOM):
                    for z in r.SIZES:
                        hit = {n: 0 if cell == 'clean' else (90 if n == names[0] else 1 + i / 10) if m in g.SERVER else 10 for n in names}
                        classes += [[d, seed, 'HM', m, cell, z, n, 90 - v, 90 - v, 0] for n, v in hit.items()]
                        score = 90 - sum(hit.values()) / len(hit)
                        rounds.append([d, seed, 'HM', m, cell, z, 256, *[score] * 257, *[5] * 257])
    paths = Path(folder) / 'ids-clients.zip', Path(folder) / 'ids-deep.zip'
    for path, files in zip(paths, ({'ids-rounds.csv': [FIELDS['rounds'], *rounds], 'ids-rows.csv': [['dataset', 'seed', 'split', 'class', 'size', 'attacks_from', 'rows'], *rows]},
                                   {'ids-classes.csv': [['dataset', 'seed', 'condition', 'method', 'cell', 'size', 'class', 'recall', 'precision', 'to_benign'], *classes]})):
        with ZipFile(path, 'w') as z:
            for name, lines in files.items():
                text = io.StringIO()
                csv.writer(text).writerows(lines)
                z.writestr(name, text.getvalue())
    return paths


def decisions(name, lines):
    """Adds the server columns: Large teaches in 80 % of the rounds."""
    if name == 'img-runs.csv':
        extra = ['teacher_large_impact', 'accept_small_impact', 'accept_medium_impact', 'large_and_all_accepted_impact']
        lines[0] = lines[0] + extra
        lines[1:] = [q + ([.8, .5, .6, .4] if q[3] == 'DCFL-S4' else [''] * 4) for q in lines[1:]]


class Methods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.path = write(Path(folder.name) / 'img-results.zip', decisions)
        cls.tables = t.Tables(cls.path)
        cls.ids_paths = write_ids(folder.name)
        cls.ids = g.Classes(ids=cls.ids_paths)

    def test_contrast_and_reading(self):
        with b.images(self.path) as runs:
            q = g.contrast(runs, 'cifar10', 'HM', 'FedDF', 'sign_flip-20')
            want = [sum(loss(('cifar10', s, 'HM', 'FedDF', 'sign_flip-20'), z) - loss(('cifar10', s, 'HM', 'ClusterFedAvg', 'sign_flip-20'), z) for z in t.SIZES) / 3 for s in r.SEEDS]
            for u, v, w, x in zip(q['points'], want, q['left'], q['before']):
                self.assertAlmostEqual(u, v, 3)
                self.assertAlmostEqual(u + w, x, 6)                                     # damage + difference of the scores = difference without attack
            self.assertIsNone(g.contrast(runs, 'cifar10', 'HM', 'FedDF', 'label_targeted-30')['percent'])
            self.assertEqual(g.contrast(runs, 'cifar10', 'HSM', 'FedDF', 'sign_flip-30')['claim'], 'collapsed runs')
            self.assertAlmostEqual(g.sizes(runs, 'cifar10', 'HM', 'FedDF', 'clean')[2], 70)
        up, down, none = [5, 5.1, 5.2, 4.9, 5], [-5, -5.1, -5.2, -4.9, -5], [1, 1, 1, 1, -1]
        make = lambda x, left, claim='yes', y=up: dict(points=x, left=left, claim=claim, percent=y)
        self.assertEqual([g.reading(make(*q)) for q in ((down, up), (down, none), (up, none), (up, down), (up, up), (up, up, '-'), (up, up, 'yes', None))],
                         ['less damage and ends higher', 'less damage only', 'more damage only', 'more damage and ends lower', 'damage and score disagree', None, None])

    def test_classes(self):
        self.assertEqual(self.ids.rare, {'5g-nidd': ('ICMPFlood',), 'ton-iot': ('mitm',)})
        self.assertEqual(self.ids.lost('5g-nidd', ('HM', 'FedDF'), g.RANDOM), (15, 60, {'ICMPFlood': 15}))
        self.assertEqual(self.ids.lost('5g-nidd', ('HM', 'ClusterFedAvg'), g.RANDOM), (0, 60, {}))
        for group, want in ((('ICMPFlood',), 80 / 4), (('UDPFlood', 'Benign', 'HTTPFlood'), 3 * -9 / 4)):
            self.assertAlmostEqual(self.ids.extra('5g-nidd', 'HM', 'DCFL-S4', g.RANDOM, group, 4)[0], want)
        self.assertEqual(g.spread(self.ids, '5g-nidd', 'HM', 'FedDF', g.RANDOM), (3, 1, 4))
        images = g.Classes(tables=self.tables)
        x = images.extra('cifar10', 'HM', 'FedDF', g.RANDOM, images.names('cifar10'), 10)
        self.assertAlmostEqual(x[0], sum(loss(('cifar10', 42, 'HM', 'FedDF', g.RANDOM), z) - loss(('cifar10', 42, 'HM', 'ClusterFedAvg', g.RANDOM), z) for z in t.SIZES) / 3, 3)
        self.assertEqual(images.fall('cifar10', ('HSM', 'ClusterFedAvg'), 'sign_flip-30', 'cat')[4], None)
        self.assertEqual(g.server(self.tables, 'cifar10', 'HM', g.RANDOM)['teacher_large'], (80, 80, 80))

    def test_ends(self):
        with b.images(self.path) as runs:
            word = g.ends(runs, 'cifar10', 'HM', 'FedDF', 'HeteroFL', 'sign_flip-20')
            self.assertEqual(word, 'lower')                                              # in the made-up data later methods lose more
            self.assertEqual(g.ends(runs, 'cifar10', 'HM', 'HeteroFL', 'FedDF', 'sign_flip-20'), 'higher')
            self.assertEqual(g.ends(runs, 'cifar10', 'HSM', 'ClusterFedAvg', 'HeteroFL', 'sign_flip-30'), 'collapsed runs')
            self.assertEqual(sum(g.wins(runs, 'cifar10', 'HM', 'FedDF', b.MAIN).values()), 16)

    def test_the_whole_report_runs(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(g.main([str(q) for q in (self.path, *self.ids_paths)]), 0)
        with b.images(self.path) as runs:
            page = g.page(runs, self.tables, self.ids)
        self.assertEqual({q: len(v) - 2 for q, v in page.items()}, {'H2 HM': 32, 'sizes HM': 16, 'H2 HSM': 32, 'sizes HSM': 16, 'counts': 4, 'lost': 4, 'where': 8, 'spread': 12,
                                                                  'server': 18, 'ends main': 5, 'ends all': 4, 'clean': 5})
        for name, lines in page.items():
            self.assertEqual({q.count('|') for q in lines[1:]}, {lines[0].count('|')}, name)
        self.assertEqual(r.DATASETS, ('5g-nidd', 'ton-iot'))


if __name__ == '__main__':
    unittest.main()
