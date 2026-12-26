import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_full as f  # noqa: E402
import ids_rounds as r  # noqa: E402
import image_analysis as a  # noqa: E402
import image_base as b  # noqa: E402
import image_trust as t  # noqa: E402

CLASSES = {'cifar10': ['airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck'],
           'fashion-mnist': ['T-shirt/top', 'Trouser', 'Pullover', 'Dress', 'Coat', 'Sandal', 'Shirt', 'Sneaker', 'Bag', 'Ankle boot']}
LEVEL = {0: 10, 1: 20, 2: 30, 10: 10, 11: 20, 12: 30, 25: 10, 26: 20, 27: 30}      # the Large attackers own neither source class
STOPPED = ('cifar10', 701, 'HSM', 'ClusterFedAvg', 'sign_flip-30')


def held(split):
    for i in range(30):
        for k in range(10):
            yield i, t.SIZES[i // 10], LEVEL.get(i, ''), k, 135 if split == 'IID' else 675 if k in (i % 10, (i + 1) % 10) else 0


def loss(key, size):
    """Another damage for every arm, seed, size and attack, in points."""
    d, s, c, m, cell = key
    i, j, k, n = t.b.DATASETS.index(d), t.SEEDS.index(s), t.CONFIGS.index((c, m)), b.CELLS.index(cell)
    return 3 + 1.7 * i + (j * (k + n) % 7) / 5 + 1.1 * k + .7 * n + t.SIZES.index(size)


def write(path, change=None):
    """A complete img-results.zip with known values. change(name, lines) may damage it."""
    rounds, classes, runs, rows = [], [], [], []
    for d in b.DATASETS:
        for s in t.SEEDS:
            for split in ('IID', 'non-IID'):
                rows += [[d, s, split, i, size, level, CLASSES[d][k], n] for i, size, level, k, n in held(split)]
            for c, m in t.CONFIGS:
                for cell in ('clean', *b.CELLS):
                    key, last = (d, s, c, m, cell), 79 if (d, s, c, m, cell) == STOPPED else 192
                    kind, _, p = cell.partition('-')
                    split, flips = t.SPLIT[c], cell.startswith('label')
                    source = CLASSES[d].index(t.SOURCE[d])
                    own = sum(n for i, _, level, k, n in held(split) if level and level <= int(p or 0) and (kind != 'label_targeted' or k == source))
                    runs.append([*key, 0 if cell == 'clean' else 3 * int(p) // 10, round(100 * own / 40500, 3) if flips else 0., 80 if last < 192 else '', 'abc', 'PC01'])
                    for size in ((m.split('-')[1].lower(),) if m.startswith('FedAvg-') else t.SIZES):
                        base = 60. + 5 * t.SIZES.index(size) - (35 if (c, m, size) == ('HSM', 'FedRolex', 'small') else 0)
                        free = m == 'ClusterFedAvg' and c == 'HSM' and size == 'large' and kind == 'label_targeted'
                        x = 0. if cell == 'clean' or free else loss(key, size)
                        hit = lambda n: 0. if n == 0 else x if n <= 96 else x / 2
                        f1 = [round(base - hit(n), 3) for n in range(last + 1)]
                        st = [round(5 + hit(n), 3) for n in range(last + 1)]
                        fill = [''] * (192 - last)
                        rounds.append([*key, size, last, *f1, *fill, *st, *fill, *f1, *fill, *[1.] * (last + 1), *fill])
                        for window, n in (('impact', 80), ('later', 170)):
                            if last == 192:
                                classes += [[*key, size, window, name, f1[n], f1[n]] for name in CLASSES[d]]
    head = ['dataset', 'seed', 'condition', 'method', 'cell']
    files = {'img-rounds.csv': [[*head, 'size', 'last_round', *(f'{q}_{n:03}' for q in ('f1', 'st', 'sr', 'norm') for n in range(193))], *rounds],
             'img-classes.csv': [[*head, 'size', 'window', 'class', 'recall', 'precision'], *classes],
             'img-runs.csv': [[*head, 'attackers', 'poisoned_rows_pct', 'collapse_round', 'commits', 'pcs'], *runs],
             'img-rows.csv': [['dataset', 'seed', 'split', 'client', 'size', 'attacks_from', 'class', 'rows'], *rows]}
    with ZipFile(path, 'w') as z:
        for name, lines in files.items():
            if change:
                change(name, lines)
            page = io.StringIO()
            csv.writer(page).writerows(lines)
            z.writestr(name, page.getvalue())
    return path


class Trust(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        cls.good = write(cls.folder / 'good.zip')
        cls.t = t.Tables(cls.good)
        cls.text = a.report(a.Runs(cls.good), 1720)[0]

    def test_complete_data_pass_and_the_free_repeats_are_found(self):
        self.assertEqual({k: v for k, v in {**t.runs_check(self.t), **t.data_check(self.t)}.items() if v}, {})
        good, bad, wrong = t.repeats(self.t)
        self.assertEqual((len(good), bad, wrong), (10, [], []))
        self.assertEqual({k[2:] for k in good}, {('HSM', 'ClusterFedAvg', 'label_targeted-30', 'large')})

    def test_every_fault_is_found(self):
        def change(name, lines):
            if name == 'img-runs.csv':
                at = {tuple(q[:5]): q for q in lines}
                lines.remove(at['cifar10', 42, 'HM', 'FedDF', 'gaussian-30'])
                lines.append(list(at['cifar10', 42, 'HM', 'FedDF', 'clean']))
                at['cifar10', 211, 'HOMO', 'FedAvg-Small', 'label_random-20'][6] = 21.
            if name == 'img-rounds.csv':
                at = {tuple(q[:6]): q for q in lines}
                lines.remove(at['cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-20', 'small'])
                for z in t.SIZES:
                    lines.remove(at['cifar10', 42, 'HM', 'FedDF', 'gaussian-30', z])
                at['cifar10', 307, 'HM', 'FedDF', 'clean', 'large'][7 + 100] = ''
                at['cifar10', 307, 'HM', 'FedDF', 'sign_flip-10', 'large'][7] = 1.
                at['cifar10', 509, 'HM', 'FedDF', 'sign_flip-10', 'large'][7 + 50] = 101.
                at['cifar10', 509, 'HM', 'FedDF', 'sign_flip-10', 'small'][7 + 2 * 193 + 70] = 0.
                at['cifar10', 211, 'HSM', 'ClusterFedAvg', 'label_targeted-30', 'large'][7 + 50] = 7.
            if name == 'img-classes.csv':
                lines[:] = [q for q in lines if q[:5] != ['cifar10', 42, 'HM', 'FedDF', 'gaussian-30'] and q[:6] != ['cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-20', 'small']]
            if name == 'img-rows.csv':
                next(q for q in lines if q[:4] == ['fashion-mnist', 701, 'IID', 29])[5] = 30
        x = t.Tables(write(self.folder / 'bad.zip', change))
        runs = t.runs_check(x)
        self.assertEqual(runs['planned but missing'], [('cifar10', 42, 'HM', 'FedDF', 'gaussian-30')])
        self.assertEqual(runs['a model size is missing'], [('cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-20')])
        self.assertEqual(runs['more than once'], [('cifar10', 42, 'HM', 'FedDF', 'clean')])
        self.assertEqual(runs['rounds missing, or rounds after a stop'], [('cifar10', 307, 'HM', 'FedDF', 'clean', 'large')])
        self.assertEqual(runs['level outside 0 to 100'], [('cifar10', 509, 'HM', 'FedDF', 'sign_flip-10', 'large')])
        self.assertEqual(runs['another start model than the clean run'], [('cifar10', 307, 'HM', 'FedDF', 'sign_flip-10', 'large')])
        data = t.data_check(x)
        wrong = [k[:5] for k in data['poisoned rows do not follow from the client rows']]
        self.assertEqual([k for k in wrong if k[:2] != ('fashion-mnist', 701)], [('cifar10', 211, 'HOMO', 'FedAvg-Small', 'label_random-20')])
        self.assertEqual({t.SPLIT[k[2]] for k in wrong if k[:2] == ('fashion-mnist', 701)}, {'IID'})      # the client that became an attacker below
        self.assertEqual(data['recall of the source class differs between two files'], [('cifar10', 509, 'HM', 'FedDF', 'sign_flip-10', 'small', 'impact')])
        self.assertEqual(data['attackers per size not equal, not nested, or a wrong number'], [('fashion-mnist', 701, 'IID')])
        self.assertEqual([k[1] for k in t.repeats(x)[1]], [211])

    def test_own_numbers_agree_with_the_registered_text(self):
        n, gap, wrong = t.compare(self.t, self.text)
        self.assertGreater(n, 224)                                                       # collapsed and weak versions come on top
        self.assertEqual(wrong, [])
        self.assertLess(gap, .051)
        n, gap, wrong = t.compare_tables(self.t, self.text)
        self.assertEqual((n, wrong), (24 * 3 + 3 * 24 * 8, []))
        n, gap, wrong = t.compare_messages(self.t, self.text)
        self.assertEqual((n, wrong), (36, []))
        self.assertEqual(len(t.compare_messages(self.t, self.text.replace('4 left 161-192, sign flip 20', '4 left 161-192, sign flip 30'))[2]), 2)
        line = next(q for q in self.text.splitlines() if q.startswith('cifar10       sign_flip-20       HeteroFL'))
        broken = line.split('|')
        broken[1] = broken[1].replace(broken[1].split()[2], '99.9')
        self.assertEqual(len(t.compare(self.t, self.text.replace(line, '|'.join(broken), 1))[2]), 1)

    def test_the_ids_code_gives_the_same_numbers_on_images(self):
        with b.images(self.good) as runs:
            for name, methods, make in f.CONTRASTS:
                section = {'H1 HM - HOM': 'H1, HM', 'H1 HSM - HS': 'H1, HSM', 'H2 HM': 'H2, HM', 'H2 HSM': 'H2, HSM', 'HS - HOM': 'Non-IID', 'combined': 'Both kinds'}[name]
                for m in methods:
                    for d in b.DATASETS:
                        for cell in b.CELLS:
                            x, y = f.values(runs, d, cell, make(m)), t.own_contrast(self.t, d, cell, t.ARMS[section][1](m))
                            self.assertEqual([v is None for v in x], [v is None for v in y])
                            for p, q in zip(x, y):
                                self.assertAlmostEqual(p or 0., q or 0., 9)
            table = t.a3(runs)
            self.assertEqual((len(table), sum(t.is_main(q[0], q[3]) for q in table)), (224, 40))
            page = t.page(runs)
            self.assertEqual(sum(q.startswith('| H') for q in page.splitlines()), 40)
            self.assertIn('| H2 DC-FL | Gaussian 30 % |', page)
            got = t.rotation(runs)
            self.assertEqual(len(got), 32)
            for *_, late, early, whole in got:                                           # 33-96 is made of two windows of 32 rounds
                for p, q, w in zip(late, early, whole):
                    self.assertAlmostEqual((p + q) / 2, w, 9)
            key = 'cifar10', 42, 'HM', 'HeteroFL', 'sign_flip-30'
            self.assertAlmostEqual(t.score(runs, 'cifar10', 'HM', 'HeteroFL', 'sign_flip-30'),
                                   sum(65 - sum(loss((*key[:1], s, *key[2:]), z) for z in t.SIZES) / 3 for s in t.SEEDS) / 5, 3)
        self.assertEqual(r.DATASETS, ('5g-nidd', 'ton-iot'))                             # the IDS settings are back
        self.assertTrue(r.evasion('label_toward_benign-30'))

    def test_second_route_and_grades(self):
        for *_, x, y in t.second_route(self.t):
            for p, q in zip(x, y):
                self.assertAlmostEqual(p, q, 2)
        self.assertEqual([t.grade(x) for x in ([5, 5.1, 5.2, 4.9, 5], [1, 1, 1, 1, -1], [1, 1.2, 1.4, 1.1, 4.], [1, None, 1, 1, 1])], ['strong', '', 'weak', ''])
        self.assertEqual(t.own_summary([5, 5.1, 5.2, 4.9, 5])[3], 'MORE, strong 5/5')


if __name__ == '__main__':
    unittest.main()
