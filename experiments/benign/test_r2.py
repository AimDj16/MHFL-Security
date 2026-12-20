import unittest
from types import SimpleNamespace as NS
import numpy as np
from r2 import projection,distance,FEATURES
from ead_r2 import ensemble


class Tests(unittest.TestCase):
    def test_wrap(self):
        axes=[(31,0,1),(1,2,31,0)]
        maps=NS(clients=[NS(client_id=str(i),fields=[NS(name=k,axes=(axis,)) for k in FEATURES])
                         for i,axis in enumerate(axes)])
        shared,_=projection(maps,[{k:np.array(axis) for k in FEATURES} for axis in axes])
        for v in shared.values():
            np.testing.assert_array_equal(v,[[0,1,31],[0,1,31]])

    def test_direction(self):
        x=np.ones((10,3))
        np.testing.assert_allclose(distance(x),0,atol=1e-12)
        x[0]*=-1
        self.assertAlmostEqual(distance(x)[0],2)
        np.testing.assert_allclose(distance(x),distance(x*np.arange(1,11)[:,None]),atol=1e-12)
        with self.assertRaises(ValueError):
            distance(np.zeros_like(x))

    def test_fedagghub_cycle(self):
        from fedagghub.core import ModelState, ModelSpec, RoundPlan, Assignment, ArchitectureRelation
        from fedagghub.heterofl import Layer
        from fedagghub.fedrolex import FedRolex
        from fedagghub.backends.numpy import NumPyBackend
        backend=NumPyBackend()
        state={k:np.arange(np.prod(shape),dtype="f4").reshape(shape)
               for k,shape in zip(FEATURES,[(32,909),(32,),(10,32),(10,)])}
        parent=ModelState(ModelSpec("P","mlp",0,tuple(backend.describe(state))),state)
        layers=(Layer("0.weight",("0.bias",)),Layer("2.weight",("2.bias",)))
        assignments=tuple(Assignment(str(i),parent.spec) for i in range(3))
        for r in range(32):
            plan=RoundPlan(str(r),r,ArchitectureRelation.STRUCTURALLY_RELATED,assignments)
            strategy=FedRolex.prepare(plan,layers,{"0":.25,"1":.5,"2":1.},convention="paper")
            arrays=[strategy.extract(parent,str(i),backend=backend) for i in range(3)]
            blocks,axes=projection(strategy.mapped,arrays)
            self.assertEqual(axes["0.bias"][0],sorted((r+j)%32 for j in range(8)))
            self.assertEqual(sum(b.shape[1] for b in blocks.values()),7370)
            for b in blocks.values():
                np.testing.assert_array_equal(b[0],b[1])
                np.testing.assert_array_equal(b[1],b[2])

    def test_votes(self):
        v=np.tile(np.arange(10.),(5,1))
        v[3:]=v[3:,::-1]
        decisions=ensemble(v,lambda g:self.fail("counts agree"))
        self.assertTrue(decisions["5-Maj"][1][-1])
        self.assertFalse(decisions["5-Str"][1][-1])
        self.assertTrue(decisions["3-Str"][1][-1])
        v[-1]=0
        calls=[]
        def again(g):
            calls.append(g)
            return v
        d=ensemble(v,again)
        self.assertEqual(calls,[.3])
        self.assertEqual(d["3-Maj"][2],.2)
        self.assertEqual(d["5-Maj"][2],.3)


if __name__=="__main__":
    unittest.main()
