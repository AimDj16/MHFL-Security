import tempfile
import unittest
from pathlib import Path
import numpy as np
from capacity import ARCH, CapacityMLP, configure_device, arrays, run_one, load, partition
from gpu_clients import clients, differences
from homo_clean import measure


class Capacity(unittest.TestCase):
    def test_deep_partial_batches(self):
        configure_device("cpu")
        for d,k in [(909,10),(89,9)]:
            x = np.random.default_rng(7).normal(size=(385,d)).astype("f4")
            y = np.arange(len(x))%k
            ids = np.split(np.arange(len(x)),[128,257])
            for hidden in ARCH.values():
                m = CapacityMLP(x,x,y,42,"cpu")
                m.hidden,m.k = hidden,k
                state = arrays(m.net(hidden[0]))
                sizes = [d,*hidden,k]
                self.assertEqual(sum(v.size for v in state.values()),
                                 sum((a+1)*b for a,b in zip(sizes,sizes[1:])))
                def trial(width):
                    return list(clients(m,state,ids,y,42,1,width,measure))
                self.assertFalse(differences(trial(1),trial(3))[0])

    def test_resume_deep(self):
        configure_device("cpu")
        with tempfile.TemporaryDirectory() as root:
            data = load("5g-nidd",None,True)
            ids,audit = partition(data[1],data[4],211,9)
            args = (Path(root),"5g-nidd-211",data,ids,audit,211,"A4",dict(device="cpu",rounds=2),None)
            a = run_one(*args)
            path = Path(root)/"5g-nidd-211-A4"/"round-002.npz"
            with np.load(path) as z:
                state = {k:z[k] for k in z.files if k!="record"}
            path.unlink()
            self.assertEqual(a,run_one(*args))
            with np.load(path) as z:
                for key,v in state.items():
                    np.testing.assert_array_equal(v,z[key])

if __name__=="__main__":
    unittest.main()
