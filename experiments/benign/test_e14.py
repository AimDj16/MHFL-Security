import unittest
import numpy as np
from e14 import scores, standard, flags


class Tests(unittest.TestCase):
    def test_scores(self):
        widths = np.repeat([8, 16, 32], 10)
        norm = np.tile(np.arange(1., 11.), 3)*widths
        past = np.tile(norm, (5, 1))
        result = scores(norm, norm*2, 920*widths+10, [norm, norm*2], widths, past)
        for key in ("z", "mad", "layer", "temporal"):
            np.testing.assert_allclose(flags(result[key]).reshape(3,10).sum(1), 1)
        np.testing.assert_allclose(result["relative"], .5)
        np.testing.assert_allclose(flags(result["relative"]), .1)
        np.testing.assert_allclose(result["mad"],result["layer"])
        np.testing.assert_allclose(result["z"].reshape(3,10).std(1),1)
        np.testing.assert_allclose(result["temporal"],result["mad"])

    def test_constant(self):
        with self.assertRaises(ValueError):
            standard(np.ones(10),np.ones(10))


if __name__ == "__main__":
    unittest.main()
