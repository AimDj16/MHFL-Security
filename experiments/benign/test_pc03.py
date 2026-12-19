import io
import json
import os
import unittest
from pathlib import Path
import numpy as np
from pc03_contract import build, fingerprint, PIN58


class PC03(unittest.TestCase):
    def test_reference(self):
        ref = json.loads(Path(__file__).with_name("pc01_e58_reference.json").read_text())
        self.assertEqual(ref["archive"],PIN58)
        self.assertEqual(set(ref["checks"]),{"42","211"})
        for case in ref["checks"].values():
            self.assertEqual([v["round"] for v in case["rounds"]],list(range(4)))

    def test_fingerprint(self):
        def sample(seconds=1,param=1,pred=1):
            buf = io.BytesIO()
            scope = {"confusion":[[1]]}
            row = dict(round=0,clients=[],compute_s=seconds,primary=scope,without_flags=scope)
            np.savez(buf,record=json.dumps(row),prediction=[pred],weight=[param])
            return fingerprint(buf.getvalue())
        self.assertEqual(sample(),sample(seconds=2))
        self.assertNotEqual(sample(),sample(param=2))
        self.assertNotEqual(sample(),sample(pred=2))

    @unittest.skipUnless(os.getenv("PC01_E58"),"Archive required for reference regeneration")
    def test_regeneration(self):
        ref = json.loads(Path(__file__).with_name("pc01_e58_reference.json").read_text())
        self.assertEqual(build(Path(os.environ["PC01_E58"])),ref)
