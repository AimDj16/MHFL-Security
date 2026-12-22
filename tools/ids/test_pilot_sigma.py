import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import pilot_sigma as p

M = ('0.25', '0.5', '1.0')


def found(damage, clean=(90.0, 90.5)):
    out = {}
    for d in p.DATASETS:
        for s, c in zip(p.SEEDS, clean):
            out[d, s, 'clean'] = c
            for m in M:
                out[d, s, f'gaussian-30-m{m}'] = c - damage[m]
    return out


class Sigma(unittest.TestCase):
    def test_smallest_eligible_is_chosen(self):
        self.assertEqual(p.decide(found({'0.25': 0.5, '0.5': 3, '1.0': 9}), M)[1], 'CHOOSE 0.5')

    def test_none_when_weak_noisy_or_collapsed(self):
        self.assertIn('NONE', p.decide(found({'0.25': 0, '0.5': 1, '1.0': 1.9}), M)[1])
        self.assertIn('NONE', p.decide(found({'0.25': 3, '0.5': 3, '1.0': 3}, clean=(90, 88)), M)[1])
        self.assertIn('NONE', p.decide(found({'0.25': 60, '0.5': 60, '1.0': 60}), M)[1])

    def test_must_hold_on_both_datasets_and_be_complete(self):
        f = found({'0.25': 5, '0.5': 5, '1.0': 5})
        f['ton-iot', 17, 'gaussian-30-m0.25'] = f['ton-iot', 29, 'gaussian-30-m0.25'] = 90
        self.assertEqual(p.decide(f, M)[1], 'CHOOSE 0.5')
        del f['ton-iot', 17, 'clean']
        self.assertEqual(p.decide(f, M)[1], 'INCOMPLETE')

    def test_sent_over_honest_ratio(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'a.zip'
            with ZipFile(path, 'w') as z:
                z.writestr('attack-r001.json', json.dumps(dict(submissions=[dict(honest_l2=1, sent_l2=4)] * 3)))
                z.writestr('attack-r097.json', json.dumps(dict(submissions=[])))
            self.assertEqual(p.sent_over_honest(path), (4, 1))

    def test_old_sigma_archives_are_refused(self):
        rows = 'round,macro_f1\n' + ''.join(f'{r},0.9\n' for r in range(257))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'IDS-ATK-5g-nidd-17-HOMO-FedAvg-gaussian-30-m1.0.zip'
            for attack, ok in ((dict(spec={}), False), (dict(kind='gaussian_per_width'), True)):
                with ZipFile(path, 'w') as z:
                    z.writestr('rounds.csv', rows)
                    z.writestr('manifest.json', json.dumps(dict(attack=attack)))
                if ok:
                    self.assertAlmostEqual(list(p.collect([tmp]).values())[0], 90.0)
                else:
                    with self.assertRaisesRegex(ValueError, 'superseded'):
                        p.collect([tmp])


if __name__ == '__main__':
    unittest.main()
