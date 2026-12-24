import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_rounds as r  # noqa: E402
import ids_validation as v  # noqa: E402

F1 = {('DCFL-V0', 'clean'): 90, ('DCFL-V0', 'sign_flip-30'): 30, ('DCFL-S4', 'clean'): 95, ('DCFL-S4', 'sign_flip-30'): 75}


def pack(folder):
    """Without validation: damage 60. With: 20. Seed 211 with validation collapsed."""
    curves, classes = [], []
    for (m, cell), f1 in F1.items():
        for seed in r.SEEDS:
            if (m, cell, seed) == ('DCFL-S4', 'sign_flip-30', 211):
                continue
            for z in r.SIZES:
                k = dict(zip(v.KEY, ('5g-nidd', seed, 'HSM', m, cell, z)))
                curves.append(dict(k, **{f'f1_{b:02}': f1 for b in range(1, 33)}, **{f'ev_{b:02}': 1 for b in range(1, 33)}))
                classes.append(dict(k, **{'class': 'Benign', 'recall': f1}))
    path = Path(folder) / 'ids-dcfl.zip'
    with ZipFile(path, 'w') as z:
        for name, lines in (('curves', curves), ('classes', classes), ('decisions', [dict(seed=42)])):
            out = io.StringIO()
            w = csv.DictWriter(out, fieldnames=list(lines[0]))
            w.writeheader()
            w.writerows(lines)
            z.writestr(f'ids-dcfl-{name}.csv', out.getvalue())
    return path


class Validation(unittest.TestCase):
    def test_sign_collapse_and_lost_sizes(self):
        with tempfile.TemporaryDirectory() as t:
            a = v.Ablation(pack(t))
        self.assertEqual(v.difference(a, '5g-nidd', 'HSM', 'sign_flip-30'), [40, None, 40, 40, 40])       # positive: validation helps
        self.assertEqual(a.damages('5g-nidd', 'HSM', 'DCFL-V0', 'sign_flip-30', 'alarms')[0], 60)
        self.assertEqual(a.scores('5g-nidd', 'HSM', 'DCFL-S4', 'sign_flip-30')[:2], [75, None])
        self.assertEqual(a.lost('5g-nidd', 'HSM', 'DCFL-V0', 'sign_flip-30'), (15, 15))
        self.assertEqual(a.lost('5g-nidd', 'HSM', 'DCFL-S4', 'sign_flip-30'), (0, 12))


if __name__ == '__main__':
    unittest.main()
