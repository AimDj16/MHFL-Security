import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parent))
import compare_archives as c


def make(path, files):
    with ZipFile(path, 'w') as z:
        for name, data in files.items():
            z.writestr(name, data)


class Compare(unittest.TestCase):
    def test_reports_differing_missing_and_extra_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / 'a.zip', Path(tmp) / 'b.zip'
            make(a, {'same': b'1', 'run.json': b'host-a', 'gone': b'x'})
            make(b, {'same': b'1', 'run.json': b'host-b', 'new': b'y'})
            r = c.compare(c.member_hashes(a), c.member_hashes(b))
            self.assertEqual((r['identical'], r['differ'], r['missing'], r['extra']),
                             (1, ['run.json'], ['gone'], ['new']))

    def test_identical_archives_with_different_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / 'a.zip', Path(tmp) / 'b.zip'
            make(a, {'x': b'same'})
            make(b, {'x': b'same'})
            r = c.compare(c.member_hashes(a), c.member_hashes(b))
            self.assertEqual((r['identical'], r['differ']), (1, []))


if __name__ == '__main__':
    unittest.main()
