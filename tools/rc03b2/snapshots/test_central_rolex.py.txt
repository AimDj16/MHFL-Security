from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch,call
import unittest
import central_rolex as c


class Central(unittest.TestCase):
    def test_selection(self):
        with TemporaryDirectory() as folder,patch.object(c.Path,'home',return_value=Path(folder)), \
                patch.object(c.transfer,'identify',return_value='PC02'),patch.object(c,'show'), \
                patch.object(c.transfer,'transfer') as copy,patch.object(c.audit,'main') as run:
            parents = Path(folder)/'OneDrive - UWE Bristol'/'MHFL-Transfer'/'FedRolex-192-v1'/'parents'
            parents.mkdir(parents=True)
            (parents/'PC04-260bebc12acf.zip').touch()
            c.main()
            run.assert_called_once_with()
            copy.assert_not_called()
            (parents/'Images192-v1-PC04.zip').touch()
            self.assertIsNone(c.find_parent(Path(folder),parents.parent))
            (parents/'Images192-v1-PC04.zip.sha256').touch()
            run.reset_mock()
            c.main()
            self.assertEqual(run.call_args_list,[call(),call(pc04_on_pc02=True)])
            copy.assert_called_once()
