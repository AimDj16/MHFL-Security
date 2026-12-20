import os
from pathlib import Path
import tempfile
import unittest
import numpy as np
import torch
import frozen_rolex as a


class Frozen(unittest.TestCase):
    def test_design(self):
        for seed in (42,211):
            for size in (40500,48600):
                order = np.random.default_rng([seed,817]).permutation(size)
                pool = a.pools({'calibration_positions':order[:1024]},seed,size)
                x,y,z = pool.values()
                self.assertFalse(set(x)&set(y))
                np.testing.assert_array_equal(z[:1024],x)
                with self.assertRaises(ValueError):
                    a.pools({'calibration_positions':order[1:1025]},seed,size)

    def test_replay(self):
        torch.set_num_threads(1)
        torch.manual_seed(1)
        x = torch.randn(12,3,32,32)
        data = x,torch.randn(5,3,32,32),np.arange(5),np.arange(5)==2
        cal = dict(zip(a.ARMS,[np.arange(4),np.arange(4,8),np.arange(12)]))
        net = a.p.network(42,'cpu')
        state = a.p.parameters(net)
        views,_ = a.n.dispatch({16:state},[4,8,16]*10,'FedRolex',192)
        ref = {}
        for w,v in views.items():
            model = a.p.network(42,'cpu',w)
            _,pred,z = a.n.evaluate(model,v,x,torch.arange(4),*data[1:])
            ref[f'prediction{w}'] = pred
            ref[f'logits{w}'] = z
            for k,b in model.named_buffers():
                ref[f'bn{w}.{k}'] = b.numpy().copy()
        phases = int(os.environ.get('AUDIT_PHASES','2'))
        with tempfile.TemporaryDirectory() as d:
            case = Path(d)
            a.scan(case,42,state,ref,data,cal,1)
            key = a.scan(case,42,state,ref,data,cal,phases)
            rows,s = a.report(case,{},*data[2:],key,phases)
            self.assertEqual(len(rows),18*phases)
            self.assertEqual(len(s),18)
            self.assertTrue(all(r['mean_abs_bn_pp']==0 for r in s if r['arm']==a.ARMS[0]))
            ref['logits4'][0,0] += 1
            with self.assertRaises(ValueError):
                a.scan(case,42,state,ref,data,cal,1)
