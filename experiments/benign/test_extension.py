import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
import json
import numpy as np
from homo_clean import configure_device,load,study


class Continuation(unittest.TestCase):
    def test_resume(self):
        configure_device("cpu")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/"test"
            data = load("5g-nidd",None,True)
            args = SimpleNamespace(smoke=True,resume=False,qualify=False,device="cpu")
            prior = {"git":"old"}
            study(folder,data,211,args,prior)
            initial = (folder/"round-002.npz").read_bytes()
            args.extend = True
            args.source_hash = "synthetic"
            args.prior = prior
            args.resume = True
            study(folder,data,211,args,{"git":"new"})
            self.assertEqual(initial,(folder/"round-002.npz").read_bytes())
            target = folder/"round-004.npz"
            with np.load(target) as z:
                expected = z["0.weight"]
            target.unlink()
            study(folder,data,211,args,{"git":"new"})
            with np.load(target) as z:
                np.testing.assert_array_equal(expected,z["0.weight"])
            (folder/"round-003.npz").unlink()
            with self.assertRaisesRegex(ValueError,"gap"):
                study(folder,data,211,args,{"git":"new"})

if __name__=="__main__":
    unittest.main()
