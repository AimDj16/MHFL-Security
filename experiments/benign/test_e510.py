import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import numpy as np
from e510_checks import import_case, PIN58, compare, images, passed, sidecar, verify


class Contracts(unittest.TestCase):
    def test_inputs(self):
        a = np.ones((2,1,28,28), dtype=np.float32)
        x = images(a, "fashion-mnist", {"mean":[.5],"std":[.25]})
        self.assertEqual(x.shape, (2,3,32,32))
        self.assertTrue(np.all(x[:,:,2:-2,2:-2]==1))
        self.assertEqual(np.sum(x==-2), 2*3*(32**2-28**2))
        self.assertIs(images(x,"cifar10",{}), x)
        with self.assertRaises(ValueError):
            images(a,"cifar10",{})

    def test_exclusive_checksum(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"e.zip"
            p.write_bytes(b"first")
            old = sidecar(p)
            self.assertEqual(old, sidecar(p))
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                sidecar(p)
            self.assertEqual(Path(str(p)+".sha256").read_text().strip(), old)

    def test_reject_bad_hash(self):
        stream = io.BytesIO()
        with ZipFile(stream,"w") as z:
            z.writestr("a","data")
            z.writestr("SHA256.json",json.dumps({"a":"wrong"}))
        with ZipFile(stream) as z, self.assertRaises(ValueError):
            verify(z)

    @unittest.skipUnless(os.getenv("E510_ARCHIVE"),"Requires E58 ZIP")
    def test_real_archive(self):
        path = Path(os.environ["E510_ARCHIVE"])
        with path.open("rb") as stream:
            self.assertEqual(hashlib.file_digest(stream,"sha256").hexdigest(),PIN58)
        with ZipFile(path) as z:
            self.assertEqual(len(verify(z)),401)
            for seed in (42,211):
                prefix = f"cifar10-{seed}-HOMO-ResNet20/"
                data = [z.read(prefix+f"round-{i:03}.npz") for i in range(193)]
                rows = [compare(a,a) for a in data[:4]]
                self.assertTrue(passed(rows))
                self.assertFalse(passed(rows[:-1]))
                self.assertFalse(passed(rows[:3]+[compare(data[3],data[2])]))
                for k in ("metadata","parameters","predictions","confusions"):
                    self.assertFalse(passed(rows[:3]+[dict(rows[3], **{k:False})]))

    @unittest.skipUnless(os.getenv("E510_ARCHIVE"),"Requires E58 ZIP")
    def test_import_resume_and_conflict(self):
        with tempfile.TemporaryDirectory() as tmp, ZipFile(os.environ["E510_ARCHIVE"]) as z:
            for seed in (42,211):
                name = f"cifar10-{seed}-HOMO-ResNet20"
                h = import_case(Path(tmp), z, name)
                self.assertEqual(len(h), 193)
                self.assertEqual(import_case(Path(tmp), z, name), h)
                path = Path(tmp)/name/"round-000.npz"
                path.write_bytes(b"conflict")
                with self.assertRaises(ValueError):
                    import_case(Path(tmp), z, name)
                self.assertEqual(path.read_bytes(), b"conflict")
