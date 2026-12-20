"""Pilot policy and signed impact checks without GPU or study data."""

from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from mhfl_security.studies.images.dose_qualification import (
    PLAN, analyse, effect, load_plan, select_doses,
)


class DoseQualificationTests(unittest.TestCase):
    def test_registered_scope_and_reference(self):
        p = load_plan()
        self.assertEqual(p['qualification_seeds'], [17, 29])
        self.assertEqual(p['confirmatory_seeds'], [42, 211])
        self.assertEqual(p['expected_trajectories_per_dataset'], 20)
        self.assertEqual(p['a3_reference']['cells_per_dataset'], 11520)

    def test_signed_effects(self):
        def history(f1, destination):
            cm = [[0]*10 for _ in range(10)]
            cm[1][9] = destination
            cm[1][1] = 100-destination
            return [dict(models={'8': {'primary': {'macro_f1': f1,
                    'confusion': cm}}}) for _ in range(97)]
        clean = history(.8, 5)
        attacked = history(.7, 20)
        self.assertAlmostEqual(effect(clean, attacked, 'A1'), 10)
        self.assertAlmostEqual(effect(clean, attacked, 'A3'), 10)
        self.assertAlmostEqual(effect(clean, attacked, 'A2', 1, 9), 15)
        self.assertAlmostEqual(effect(attacked, clean, 'A2', 1, 9), -15)
        with self.assertRaises(ValueError):
            effect(clean[:-1], attacked, 'A1')

    def test_smallest_qualified_dose_or_no_decision(self):
        rows = [dict(dataset=d, seed=s, kind=k, dose=dose,
                     effect_pp=(3 if dose == .25 else 6))
                for d in ('cifar10', 'fashion-mnist') for s in (17, 29)
                for k in ('A1', 'A2', 'A3') for dose in (.25, .5, 1.0)]
        self.assertEqual(select_doses(rows), {'A1': .5, 'A2': .5, 'A3': .5})
        rows[0]['effect_pp'] = -1
        self.assertEqual(select_doses(rows)['A1'], .5)
        with self.assertRaises(ValueError):
            select_doses(rows[:-1])

    def test_verified_paired_archives_select_dose(self):
        with tempfile.TemporaryDirectory() as directory:
            archives = []
            for pc, dataset in [('PC02', 'cifar10'), ('PC07', 'fashion-mnist')]:
                cases = [f'{dataset}-{seed}-HOMO-FedAvg-w8-{suffix}'
                         for seed in (17, 29)
                         for suffix in ['clean'] + [f'{kind}-dose{i}'
                             for kind in ('A1', 'A2', 'A3') for i in (1, 2, 3)]]
                rows = [dict(dataset=dataset, seed=seed, kind=kind, dose=dose,
                             effect_pp=3 if dose == .25 else 6)
                        for seed in (17, 29) for kind in ('A1', 'A2', 'A3')
                        for dose in (.25, .5, 1.0)]
                registration = sha256(PLAN.read_bytes()).hexdigest()
                plan = load_plan()
                objects = {
                    'run.json': dict(workstation=pc, dataset=dataset,
                                     registration_sha256=registration,
                                     datahub=plan['datahub_commit'],
                                     fedagghub_commit=plan['fedagghub_commit']),
                    'complete.json': dict(cases=cases, checkpoints=1940,
                                          registration_sha256=registration),
                    'pilot_effects.json': rows,
                }
                path = Path(directory) / f'{pc}.zip'
                inventory = {}
                with ZipFile(path, 'w') as z:
                    for name, obj in objects.items():
                        value = json.dumps(obj).encode()
                        z.writestr(name, value)
                        inventory[name] = sha256(value).hexdigest()
                    for case in cases:
                        for r in range(97):
                            name = f'{case}/round-{r:03}.npz'
                            z.writestr(name, b'checkpoint')
                            inventory[name] = sha256(b'checkpoint').hexdigest()
                    z.writestr('SHA256.json', json.dumps(inventory))
                path.with_suffix('.zip.sha256').write_text(sha256(path.read_bytes()).hexdigest())
                archives.append(path)
            self.assertEqual(analyse(archives)['selected_doses'],
                             {'A1': .5, 'A2': .5, 'A3': .5})
            archives[0].with_suffix('.zip.sha256').write_text('wrong')
            with self.assertRaises(ValueError):
                analyse(archives)


if __name__ == '__main__':
    unittest.main()
