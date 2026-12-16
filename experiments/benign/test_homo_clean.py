import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
import json
import numpy as np
from homo_clean import load, scores, study

class Clean(unittest.TestCase):
    def test_metrics(self):
        check = scores(np.array([[3,1],[2,4]]))
        self.assertAlmostEqual(check["accuracy"],.7)
        self.assertAlmostEqual(check["macro_f1"],(6/9+8/11)/2)
        self.assertAlmostEqual(check["mcc"],10/np.sqrt(4*6*5*5))
        np.testing.assert_array_equal(check["per_class"]["fp"],[2,1])

    def test_restart(self):
        for name in ("ton-iot","5g-nidd"):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)/"test"
                config = SimpleNamespace(smoke=True,device="cpu",resume=False,qualify=False)
                data = load(name,None,True)
                study(root,data,42,config,{})
                path = root/"round-002.npz"
                with np.load(path) as z:
                    expected = {k:z[k] for k in z.files if k!="record"}
                path.unlink()
                config.resume=True
                study(root,data,42,config,{})
                with np.load(path) as z:
                    for key in expected:
                        np.testing.assert_array_equal(expected[key],z[key])
                    self.assertEqual(len(json.loads(str(z["record"]))["clients"]),30)
                with self.assertRaises(ValueError):
                    study(root,data,211,config,{})

if __name__=="__main__":
    unittest.main()
