import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid_speed as g  # noqa: E402


class Speed(unittest.TestCase):
    def test_slow_job_is_not_a_slow_pc(self):
        n = 'IDS-ATK-5g-nidd-42-{}-{}-{}'.format
        s = {'PC01': {n('HM', 'DCFL-S4', 'clean'): 18, n('HM', 'DCFL-S4', 'sign_flip-30'): 18},
             'PC02': {n('HSM', 'DCFL-S4', 'label_random-10'): 18},
             'PC03': {n('HOMO', 'FedAvg-Small', 'clean'): 2}, 'PC04': {n('HS', 'FedAvg-Small', 'gaussian-30'): 4},
             'PC05': {n('HM', 'FedDF', 'clean'): 9}}
        text = '\n'.join(g.table(s))
        for part in ('PC01  1.00x over 2 runs', 'PC03  0.50x', 'PC04  2.00x over 1 runs  <-- slow PC', 'PC05  nothing'):
            self.assertIn(part, text)
        self.assertEqual(g.kind('IMG-PILOT-cifar10-17-HOMO-FedAvg-w8-gaussian-m4'), ('cifar10', 'FedAvg-w8'))
        self.assertEqual(g.kind('IMG-GRID-cifar10-42-HM-HeteroFL-sign_flip-10-large'), ('cifar10', 'HeteroFL'))


if __name__ == '__main__':
    unittest.main()
