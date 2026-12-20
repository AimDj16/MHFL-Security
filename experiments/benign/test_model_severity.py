"""Independent known values for the E3.2 coordinate audit."""
import unittest
import numpy as np
from model_severity import audit, mapping


class Structural(unittest.TestCase):
    def test_wrap_and_static(self):
        widths = [8]*10+[16]*10+[32]*10
        rolling = mapping(89,9,widths,"FedRolex",31)
        static = mapping(89,9,widths,"HeteroFL",31)
        np.testing.assert_array_equal(np.flatnonzero(rolling[0]),[0,1,2,3,4,5,6,31])
        np.testing.assert_array_equal(np.flatnonzero(static[0]),np.arange(8))
        self.assertTrue(rolling[-1].all())

    def test_uniform(self):
        row,tiers,pairs,coords,hist = audit("5g-nidd","M0","FedRolex")
        self.assertEqual(row["global_parameters"],3177)
        self.assertEqual(row["pair_jaccard"],1)
        self.assertEqual(row["parameter_exposure_cv"],0)
        self.assertEqual(row["upload_bytes_30"],30*3177*4)
        self.assertEqual(hist[0]["parameter_rounds"],192*3177)

    def test_matched(self):
        static = audit("ton-iot","D1","HeteroFL")[0]
        rolling = audit("ton-iot","D1","FedRolex")[0]
        self.assertEqual(static["global_parameters"],29450)
        self.assertEqual(static["uncovered_parameters"],9200)
        self.assertEqual(rolling["uncovered_parameters"],0)
        self.assertEqual(rolling["min_active_rounds"],132)
        self.assertEqual(static["upload_bytes_30"],rolling["upload_bytes_30"])
        self.assertAlmostEqual(static["pair_jaccard"],rolling["pair_jaccard"])

    def test_m3_contributors(self):
        row,tiers,pairs,coords,hist = audit("5g-nidd","M3","FedRolex")
        self.assertEqual(coords[0]["contributors_192"],3360)
        self.assertEqual(coords[-1]["contributors_192"],5760)
        self.assertEqual(row["hidden_exposure_cv"],0)
        self.assertEqual([r["contributors"] for r in hist],[10,20,30])
        self.assertAlmostEqual(pairs[0]["jaccard"],801/1593)


if __name__=="__main__":
    unittest.main()
