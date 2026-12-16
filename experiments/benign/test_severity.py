import unittest
import numpy as np
from severity import allocate_alpha,stats,GRID
from clean_matrix import skewed

class Severity(unittest.TestCase):
    def test_grid(self):
        for k in (9,10):
            y = np.random.default_rng(1).permutation(np.arange(12347)%k)
            for seed in (42,211):
                ids,_ = skewed(y,np.arange(len(y)),seed,k)
                for a in GRID:
                    owner,err,fill = allocate_alpha(y,seed,k,a)
                    self.assertTrue(np.isfinite(err))
                    self.assertGreaterEqual(fill,0)
                    np.testing.assert_array_equal(owner,allocate_alpha(y,seed,k,a)[0])
                    self.assertLessEqual(np.ptp(np.bincount(owner)),1)
                    if a==.5:
                        for i,rows in enumerate(ids):
                            np.testing.assert_array_equal(rows,np.flatnonzero(owner==i))
    def test_metrics(self):
        s = stats(np.array([[5,0],[0,5]]))
        for key,expected in dict(tv=.5,entropy_bits=0,dominant=1,missing=1).items():
            np.testing.assert_allclose(s[key],expected)
        np.testing.assert_allclose(s["js_bits"],.311278124459)
    def test_missing_class(self):
        with self.assertRaises(ValueError):
            allocate_alpha(np.zeros(50,dtype=int),42,2,.1)

if __name__=="__main__":
    unittest.main()
