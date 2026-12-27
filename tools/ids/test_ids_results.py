import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ids_results as x  # noqa: E402


def reader(files, counted, runs):
    def main(argv):
        out = Path(argv[argv.index('--out') + 1])
        print('16 of 80 blocks\nSECRET TABLE')
        for f in files:
            (out / f).write_text(','.join(x.KEY) + '\n' + ''.join(f'd,{i},c,m,cell\n' * 2 for i in range(runs)) if f == counted else f)
    return SimpleNamespace(main=main)


class Results(unittest.TestCase):
    def run_main(self, short, out):
        parts = [(t, reader(files, c, 5 - (short and i == 4)), files, c, 5) for i, (t, _, files, c, _) in enumerate(x.PARTS)]
        screen = io.StringIO()
        with contextlib.redirect_stdout(screen):
            code = x.main(['--e6', str(out), '--out', str(out)], parts)
        return code, screen.getvalue()

    def test_packs_only_when_complete(self):
        with tempfile.TemporaryDirectory() as t:
            code, screen = self.run_main(True, Path(t))
            self.assertEqual((code, 'NOT COMPLETE' in screen, (Path(t) / 'ids-results.zip').exists()), (1, True, False))
            code, screen = self.run_main(False, Path(t))
            self.assertEqual((code, 'SECRET' in screen, '16 of 80 blocks' in screen), (0, False, True))
            with ZipFile(Path(t) / 'ids-results.zip') as z:
                self.assertEqual(set(z.namelist()), {'ids-contents.txt', *(f for p in x.PARTS for f in p[2])})
                self.assertIn('HTTPFlood to Benign: 5 of 5 runs', z.read('ids-contents.txt').decode())

    def test_missing_folder_is_named(self):
        with self.assertRaisesRegex(SystemExit, 'Folder not found'):
            x.main(['--e6', '/no/such/folder', '--out', '/tmp'])


if __name__ == '__main__':
    unittest.main()
