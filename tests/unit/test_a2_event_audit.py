import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from mhfl_security.studies.images.a2_event_audit import CANDIDATES, inspect


def table(header, rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=header)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode()


class A2EventAuditTests(unittest.TestCase):
    def make_archive(self, folder, complete=True):
        plan = json.loads(CANDIDATES.read_text())
        cm, classes = [], []
        for dataset, event in plan['events'].items():
            for seed in (42, 211):
                for width in (4, 8, 16):
                    for start, end in ((65, 96), (161, 192)):
                        common = dict(dataset=dataset, seed=seed, mode='HOMO', method='FedAvg',
                                      width=width, scope='primary', start=start, end=end)
                        cm.append(dict(common, true_class=event['source_id'],
                                       **{'pred'+str(event['target_id']): '0.1'}))
                        classes.append(dict(common, class_id=event['source_id'],
                                            support=event['expected_primary_development_source_support'],
                                            recall='0.8'))
        if not complete:
            cm.pop()
        files = {
            'P_confusion.csv': table(list(dict.fromkeys(k for row in cm for k in row)), cm),
            'P_classes.csv': table(list(classes[0]), classes),
            'sources.csv': table(['archive'], [dict(archive='synthetic-clean.zip')]),
        }
        files['SHA256.json'] = json.dumps({name: sha256(data).hexdigest()
                                          for name, data in files.items()}).encode()
        path = Path(folder) / 'audit.zip'
        with ZipFile(path, 'w') as z:
            for name, data in files.items():
                z.writestr(name, data)
        Path(str(path)+'.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'\n')
        return path

    def test_all_clean_homo_cells_required(self):
        with tempfile.TemporaryDirectory() as folder:
            rows = inspect(self.make_archive(folder), candidates=CANDIDATES)
            self.assertEqual(len(rows), 24)
            self.assertTrue(all(row['clean_target_rate'] == 0.1 for row in rows))
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, 'Missing full clean HOMO'):
                inspect(self.make_archive(folder, complete=False), candidates=CANDIDATES)

    def test_sidecar_must_match(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_archive(folder)
            Path(str(path)+'.sha256').write_text('0'*64)
            with self.assertRaisesRegex(ValueError, 'sidecar'):
                inspect(path, candidates=CANDIDATES)


if __name__ == '__main__':
    unittest.main()
