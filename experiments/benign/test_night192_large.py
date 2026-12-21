import sys
import unittest
from unittest import mock

import numpy  # noqa: F401  imported first so the module stubs below never touch it

HEAVY = ('torch', 'pc03_images', 'image_e60a', 'image_hs', 'e510_checks', 'night_maps', 'resnet_pilot')


class LargeJobTests(unittest.TestCase):
    """Hermetic: heavy modules are replaced by mocks, so this checks the table swap only."""

    def setUp(self):
        for name in HEAVY:
            saved = sys.modules.get(name)
            sys.modules[name] = mock.MagicMock()
            self.addCleanup(lambda n=name, v=saved: sys.modules.__setitem__(n, v) if v is not None
                            else sys.modules.pop(n, None))
        sys.modules['image_e60a'].DATASETS = ('cifar10', 'fashion-mnist')
        for name in ('night192', 'night192_large'):
            sys.modules.pop(name, None)
            self.addCleanup(sys.modules.pop, name, None)
        import night192
        self.worker = night192
        self.original = dict(night192.JOBS)
        import night192_large
        self.large = night192_large

    def test_tables_are_swapped_and_original_jobs_are_not_edited_on_disk(self):
        self.large.configure()
        self.assertEqual(set(self.worker.JOBS), {'PC05', 'PC06'})
        self.assertEqual(self.worker.JOBS['PC05'][2:], ('HOMO', 'FedAvg', (16,)))
        self.assertEqual(self.worker.JOBS['PC06'][2:], ('HS', 'FedAvg', (16,)))
        self.assertEqual(self.worker.PREVIOUS, {})
        self.assertEqual(self.worker.HOSTS, {'STU-CZC623737Z': 'PC05', 'STU-CZC6237388': 'PC06'})
        self.assertEqual(self.original['PC01'][4], (4, 8))  # the registered Small and Medium job

    def test_other_hosts_are_unregistered_for_this_job(self):
        self.large.configure()
        with mock.patch.object(self.worker.platform, 'node', return_value='STU-CZC623738D'):
            with self.assertRaises(Exception):
                self.worker.identity()
        with mock.patch.object(self.worker.platform, 'node', return_value='STU-CZC6237384'):  # PC01
            with self.assertRaises(Exception):
                self.worker.identity()
        with mock.patch.object(self.worker.platform, 'node', return_value='STU-CZC623737Z'):
            self.assertEqual(self.worker.identity(), 'PC05')
        with mock.patch.object(self.worker.platform, 'node', return_value='STU-CZC6237388'):
            self.assertEqual(self.worker.identity(), 'PC06')

    def test_refuses_when_the_registered_reference_job_differs(self):
        self.worker.JOBS['PC01'] = ('84', 'A2', 'HOMO', 'FedAvg', (4, 8, 16))
        with self.assertRaises(RuntimeError):
            self.large.configure()
        self.worker.JOBS['PC01'] = ('84', 'A2', 'HOMO', 'FedRolex', (4, 8))
        with self.assertRaises(RuntimeError):
            self.large.configure()


if __name__ == '__main__':
    unittest.main()
