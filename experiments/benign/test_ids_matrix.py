"""CPU regression tests using the E4.4 runner and installed FedAggHub."""
import tempfile
from pathlib import Path
import unittest
import numpy as np
import ids_matrix as m


class Tests(unittest.TestCase):
    def test_maps(self):
        for d in m.MODELS:
            data=m.load(d,None,True)
            model,state,ids,widths,_,_=m.setup(data,d,42,"HM",dict(device="cpu"),None)
            for method in m.METHODS:
                for r in (1,2,64,128,129,192):
                    groups,bases,aggregate=m.planner(method)(state,r,widths)
                    for w in groups:
                        net=model.restore(bases[w])
                        self.assertEqual(len(net[0].bias),w)
                        if d=="ton-iot":
                            self.assertEqual(len(net[2].bias),w//2)
                    rows=[(i,None,None,bases[w],0) for i,w in enumerate(widths)]
                    recovered=aggregate(rows,ids)
                    for k,v in state.items():
                        np.testing.assert_allclose(recovered[k],v,atol=1e-6)
                    # Only quarter-width clients contribute +3 to first-layer biases.
                    small=min(widths)
                    bases[small]["0.bias"]=bases[small]["0.bias"]+3
                    updated=aggregate(rows,ids)
                    wanted=np.zeros(max(widths))
                    start=r-1 if method=="FedRolex" else 0
                    wanted[(start+np.arange(small))%len(wanted)]=1
                    np.testing.assert_allclose(updated["0.bias"]-state["0.bias"],wanted,atol=1e-6)

    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            data=m.load("5g-nidd",None,True)
            args=(out,data,"5g-nidd",211,"HSM","FedRolex",dict(device="cpu",rounds=2),None)
            a=m.run_one(*args)
            folder=out/a["experiment"]
            path=folder/"round-002.npz"
            with np.load(path) as z:
                expected=z["0.weight"]
            path.unlink()
            b=m.run_one(*args)
            self.assertEqual(a["mean32_macro_f1"],b["mean32_macro_f1"])
            with np.load(path) as z:
                np.testing.assert_array_equal(expected,z["0.weight"])
            with self.assertRaises(ValueError):
                m.run_one(*args[:-2],dict(device="cpu",rounds=3),None)


if __name__=="__main__":
    unittest.main()
