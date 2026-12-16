import unittest
import tempfile
from pathlib import Path
import numpy as np
from clean_matrix import load,configure_device,run_one,skewed,partition,read


class Matrix(unittest.TestCase):
    def test_paired_and_resume(self):
        configure_device("cpu")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            data = load("5g-nidd",None,True)
            iid = partition(data[1],data[4],211,9)
            skew = skewed(data[1],data[4],211,9)
            def run(key):
                return run_one(out,key,data,iid if key=="HM" else skew,211,key,{"device":"cpu"},None,2)
            for key in ("HS","HM","HSM"):
                run(key)
            hs,hm,hsm = [read(out/k/"manifest.json") for k in ("HS","HM","HSM")]
            self.assertEqual(hs["allocation"],hsm["allocation"])
            self.assertNotEqual(hm["allocation"],hs["allocation"])
            self.assertEqual(hm["widths"],hsm["widths"])
            self.assertEqual(hm["initial"],hs["initial"])
            path = out/"HSM"/"round-002.npz"
            with np.load(path) as z:
                state = {k:z[k] for k in z.files if k!="record"}
            path.unlink()
            run("HSM")
            with np.load(path) as z:
                for k,v in state.items():
                    np.testing.assert_array_equal(v,z[k])

if __name__=="__main__":
    unittest.main()
