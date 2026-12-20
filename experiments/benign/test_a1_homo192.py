"""Six-host registration and signed paired-window checks."""
import json
import unittest

from a1_homo192 import REGISTRY, ROUNDS, case_names, paired, slots


class A1HomoTests(unittest.TestCase):
    def test_six_unique_homo_cells(self):
        registration = json.loads(REGISTRY.read_text())
        plan = slots(registration)
        self.assertEqual(set(plan), {'PC01','PC02','PC05','PC06','PC07','PC08'})
        self.assertEqual(len({(v['dataset'],v['width']) for v in plan.values()}), 6)
        bad = dict(registration, fraction_of_rows_on_compromised_clients=.5)
        with self.assertRaises(ValueError):
            slots(bad)

    def test_attack_only_plan(self):
        names = case_names('cifar10',8)
        self.assertEqual(len(names),6)
        self.assertTrue(all('-A1-' in name and '-clean' not in name for name in names))

    def test_paired_windows_preserve_sign(self):
        def history(harmed):
            return [dict(models={'4': {scope: {'macro_f1':
                    .6 - (.2 if harmed and 1 <= r <= 96 else
                          .05 if harmed and 97 <= r <= 192 else 0)}
                    for scope in ('primary','without_flags')}})
                    for r in range(ROUNDS+1)]
        rows = paired(history(False),history(True),4,20)
        self.assertEqual(len(rows),2)
        self.assertAlmostEqual(rows[0]['impact_pp'],20)
        self.assertAlmostEqual(rows[0]['residual_pp'],5)
        self.assertAlmostEqual(rows[0]['recovery_pp'],15)
        self.assertAlmostEqual(rows[0]['impact64_pp'],20)
        self.assertAlmostEqual(rows[0]['residual64_pp'],5)
        self.assertAlmostEqual(paired(history(True),history(False),4,20)[0]['impact_pp'],-20)

    def test_incomplete_history_rejected(self):
        with self.assertRaises(ValueError):
            paired([],[],4,10)


if __name__ == '__main__':
    unittest.main()
