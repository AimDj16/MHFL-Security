import unittest
import numpy as np
import torch
from homo_clean import Model,arrays,measure,configure_device
from gpu_clients import clients
from gpu_meter import summary

class Groups(unittest.TestCase):
    def test_tail(self):
        configure_device("cpu")
        for d,k in [(89,9),(909,10)]:
            x = np.random.default_rng(4).normal(size=(385,d)).astype("f4")
            y = np.arange(len(x))%k
            model = Model(x,x,y,42,"cpu")
            model.k = k
            base = arrays(model.net(32))
            ids = np.split(np.arange(len(x)),[128,257])
            def run(w):
                return list(clients(model,base,ids,y,42,1,w,measure))
            for a,b in zip(run(1),run(3),strict=True):
                self.assertEqual(a[0],b[0])
                for key,v in a[3].items():
                    np.testing.assert_allclose(v,b[3][key],rtol=1e-4,atol=1e-5)
                self.assertAlmostEqual(a[2]["loss"],b[2]["loss"],places=5)

    def test_fallback(self):
        from gpu_clients import differences
        configure_device("cpu")
        x = np.random.default_rng(2).normal(size=(399,89)).astype("f4")
        y = np.arange(len(x))%9
        model = Model(x,x,y,211,"cpu")
        model.k = 9
        state = arrays(model.net(32))
        ids = np.array_split(np.arange(len(y)),3)
        def run(width,exceptions=()):
            return list(clients(model,state,ids,y,211,3,width,measure,exceptions))
        ref = run(1)
        raw = run(3)
        raw[1][3]["0.weight"][0,0] += .001
        raw[2][2]["accuracy"] += .01
        failed,_ = differences(ref,raw)
        self.assertEqual(set(failed),{1,2})
        result = run(3,failed)
        self.assertEqual(differences(ref,result)[0],{})
        self.assertEqual([row[0] for row in result],[0,1,2])
        for i in failed:
            for k,v in ref[i][3].items():
                np.testing.assert_array_equal(v,result[i][3][k])

    def test_energy(self):
        samples = [dict(s=t,watts=w,util_percent=0,memory_MiB=12,temp_C=30)
                   for t,w in [(0,100),(2,200),(3,None),(4,100),(10,100)]]
        self.assertEqual(summary(samples)["power_coverage_s"],2)
        self.assertAlmostEqual(summary(samples)["estimated_Wh"],300/3600)
        self.assertIsNone(summary([])["estimated_Wh"])

if __name__=="__main__":
    unittest.main()
