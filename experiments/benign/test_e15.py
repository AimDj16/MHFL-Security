import unittest
import numpy as np
from e15 import DETECTORS, evaluate, score, top, transform
from threadpoolctl import threadpool_limits


class Screening(unittest.TestCase):
    def test_ties(self):
        np.testing.assert_allclose(top(np.ones(30),3),.1)
        np.testing.assert_allclose(top(np.array([1,2,2,4]),2),[0,.5,.5,1])

    def test_neighbours(self):
        x = np.arange(10.)[:,None]
        with threadpool_limits(1):
            self.assertEqual(score(x,"kNN",42)[0],5)

    def test_widths(self):
        w = np.repeat([8,16,32],10)
        x = np.random.default_rng(42).uniform(size=(30,4))*w[:,None]
        for mode in ("z","mad"):
            np.testing.assert_allclose(transform(x,w,mode),transform(2*x+w[:,None],w,mode),atol=1e-10)
        with threadpool_limits(1):
            for det in DETECTORS:
                a,_ = evaluate(x,w,"separate",det,211)
                np.testing.assert_allclose(a[:10],score(x[:10],det,211))
                self.assertAlmostEqual(top(a,3).sum(),3)


if __name__ == "__main__":
    unittest.main()
