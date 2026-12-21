import json
import unittest

import a1_homo192 as a1
import a1_homo192_hosts as hosts


class Reassignment(unittest.TestCase):
    def setUp(self):
        self.new = json.loads(hosts.REASSIGNED.read_text())
        self.old = json.loads(a1.REGISTRY.read_text())

    def test_six_unique_cells_on_six_hosts(self):
        plan = hosts.slots(self.new)
        self.assertEqual(len(plan), 6)
        self.assertEqual(len({v['hostname'] for v in plan.values()}), 6)
        self.assertEqual(len({(v['dataset'], v['width']) for v in plan.values()}), 6)

    def test_only_the_host_binding_differs_from_the_frozen_registration(self):
        changed = {k for k in set(self.new) | set(self.old) if self.new.get(k) != self.old.get(k)}
        self.assertEqual(changed, {'slots', 'status', 'host_reassignment'})

    def test_design_changes_are_refused(self):
        for key, value in (('fraction_of_rows_on_compromised_clients', 0.5), ('rounds', 96), ('seeds', [42]),
                           ('compromised_client_percent', [10, 20])):
            with self.assertRaises(ValueError):
                hosts.slots(dict(self.new, **{key: value}))

    def test_two_hosts_on_one_cell_are_refused(self):
        plan = json.loads(json.dumps(self.new))
        plan['slots']['PC03'] = dict(plan['slots']['PC01'], hostname='STU-CZC623738S')
        with self.assertRaises(ValueError):
            hosts.slots(plan)

    def test_original_slots_still_validate_in_the_frozen_worker(self):
        self.assertEqual(len(a1.slots(self.old)), 6)

    def test_main_swaps_registry_and_slots(self):
        calls = []
        saved = (a1.main, a1.slots, a1.REGISTRY)
        try:
            a1.main = lambda: calls.append((a1.slots, a1.REGISTRY))
            hosts.main()
        finally:
            a1.main, a1.slots, a1.REGISTRY = saved
        self.assertEqual(calls, [(hosts.slots, hosts.REASSIGNED)])


if __name__ == '__main__':
    unittest.main()
