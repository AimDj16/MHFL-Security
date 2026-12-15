import unittest
import numpy as np
from sklearn.metrics import average_precision_score,roc_auc_score
from e2 import placement, measured_norms
from summarise_e2 import discrimination,quota


class PairedTests(unittest.TestCase):
    def test_metrics(self):
        x=np.random.default_rng(42).integers(0,7,(12,30))
        y=x%3==1
        auc,ap=discrimination(x,y)
        for i in range(len(y)):
            self.assertAlmostEqual(auc[i],roc_auc_score(y[i],x[i]))
            self.assertAlmostEqual(ap[i],average_precision_score(y[i],x[i]))

    def test_placement(self):
        w=np.repeat([8,16,32],10)
        ranks=placement(w,211)
        for k in range(1,4):
            np.testing.assert_array_equal((ranks<=k).reshape(3,10).sum(1),k)
        np.testing.assert_allclose(quota(np.ones((1,30)),w[None,:]),.1)

    def test_energy(self):
        w=np.repeat([8,16,32],20000)
        x=np.tile([.3,.1,.25,.01],(len(w),1))
        sample=measured_norms(x,w,np.random.default_rng(211))
        dims=np.column_stack([909*w,w,10*w,np.full(len(w),10)])
        means=x*x+(x*x).sum(1,keepdims=True)*dims/dims.sum(1,keepdims=True)
        for width in (8,16,32):
            np.testing.assert_allclose((sample[w==width]**2).mean(0),
                                       means[w==width].mean(0),rtol=.02)

    def test_direction_invariance(self):
        rng=np.random.default_rng(42)
        for d in (8,32,10,909*32):
            v=rng.normal(size=d)
            self.assertEqual(np.linalg.norm(-v),np.linalg.norm(v))


if __name__=="__main__":
    unittest.main()
