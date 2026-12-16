import tempfile
import unittest
from pathlib import Path
import numpy as np
from optimise import MLP,POLICIES,arrays,configure_device,central,measure
from gpu_clients import clients,differences

class Optimisation(unittest.TestCase):
    def setUp(self):
        configure_device("cpu")
        self.y = np.arange(771)%9
        x = np.random.default_rng(4).normal(size=(771,89)).astype("f4")
        self.m = MLP(x,x,self.y,42,"cpu")
        self.m.hidden,self.m.k = (128,64),9
        self.state = arrays(self.m.net(128))

    def test_all(self):
        ids = np.split(np.arange(771),[257,514])
        for key in POLICIES:
            self.m.set_policy(key)
            def trial(n):
                return list(clients(self.m,self.state,ids,self.y,42,2,n,measure))
            errors,_ = differences(trial(1),trial(3))
            self.assertFalse(errors,(key,errors))

    def test_central_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.m.set_policy("adam1")
            args = (Path(tmp),self.m,self.state,self.y,42,"test",2)
            first = central(*args)
            f = Path(tmp)/"round-002.npz"
            with np.load(f) as z:
                state = z["0.weight"]
            f.unlink()
            self.assertEqual(first[-1]["macro_f1"],central(*args)[-1]["macro_f1"])
            with np.load(f) as z:
                np.testing.assert_array_equal(state,z["0.weight"])

if __name__=="__main__":
    unittest.main()
