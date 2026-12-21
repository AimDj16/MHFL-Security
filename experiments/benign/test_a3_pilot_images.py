import copy
import json
import tempfile
import unittest
from pathlib import Path

import a3_pilot_images as pilot


class PilotRegistrationTests(unittest.TestCase):
    def registration(self):
        return json.loads(pilot.REGISTRY.read_text(encoding='utf8'))

    def test_committed_registration_loads_and_excludes_confirmatory_seeds(self):
        reg = pilot.load_registration()
        self.assertEqual(reg['seeds'], [17, 29])
        self.assertTrue(set(reg['seeds']).isdisjoint({42, 211}))

    def test_changed_design_or_confirmatory_seed_is_rejected(self):
        for key, value in (('width', 16), ('seeds', [42, 211]), ('compromised_client_percent', 20),
                           ('cells', ['clean']), ('multipliers', [0.25, 0.5]), ('method', 'HeteroFL')):
            reg = copy.deepcopy(self.registration())
            reg[key] = value
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp)/'r.json'
                path.write_text(json.dumps(reg))
                with self.assertRaises(ValueError, msg=key):
                    pilot.load_registration(path)

    def test_clean_cell_needs_no_sigma_but_attacked_cells_refuse_until_registered(self):
        reg = self.registration()
        self.assertIsNone(pilot.sigma_for(reg, 'cifar10', 'clean'))
        for cell in ('m0.25', 'm0.5', 'm1.0'):
            with self.assertRaises(ValueError):
                pilot.sigma_for(reg, 'cifar10', cell)

    def test_sigma_is_multiplier_times_registered_reference(self):
        reg = self.registration()
        reg['reference_by_dataset']['cifar10'] = 0.0153
        reg['reference_rule'] = 'e60r_median_of_round_means'
        reg['reference_window'] = [1, 96]
        self.assertAlmostEqual(pilot.sigma_for(reg, 'cifar10', 'm0.5'), 0.00765)
        self.assertAlmostEqual(pilot.sigma_for(reg, 'cifar10', 'm1.0'), 0.0153)
        with self.assertRaises(ValueError):  # other dataset still unregistered
            pilot.sigma_for(reg, 'fashion-mnist', 'm1.0')
        reg['reference_rule'] = None  # a reference without its rule is not accepted
        with self.assertRaises(ValueError):
            pilot.sigma_for(reg, 'cifar10', 'm1.0')
        with self.assertRaises(ValueError):
            pilot.sigma_for(reg, 'cifar10', 'm2.0')

    def test_case_names_are_unique_per_cell(self):
        names = {pilot.case_name('cifar10', s, c) for s in pilot.SEEDS for c in pilot.CELLS}
        self.assertEqual(len(names), 8)
        self.assertIn('cifar10-17-HOMO-FedAvg-w8-clean', names)
        self.assertIn('cifar10-29-HOMO-FedAvg-w8-A3-30-m0.5', names)


class WorkingOutputTests(unittest.TestCase):
    def test_real_run_creates_its_folder_before_preparation(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'A3-PILOT-IMG-x'
            path, scratch = pilot.working_output(out, False)
            self.assertEqual(path, out)
            self.assertTrue(out.is_dir())
            self.assertFalse(scratch)

    def test_preflight_uses_a_throwaway_folder_and_leaves_the_real_one_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'A3-PILOT-IMG-x'
            path, scratch = pilot.working_output(out, True)
            try:
                self.assertTrue(scratch)
                self.assertTrue(path.is_dir())
                self.assertNotEqual(path, out)
                self.assertFalse(out.exists())
            finally:
                path.rmdir()


if __name__ == '__main__':
    unittest.main()
