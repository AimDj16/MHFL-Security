import unittest
import numpy as np
import torch
import rolex_b2 as a
import rolex_b3 as b
import night192 as n


class Paired(unittest.TestCase):
    def test_ranks(self):
        self.assertIsNone(b.rho([1,1],[0,1]))
        self.assertAlmostEqual(b.rho([1,2,2],[2,1,1]),-1)

    def test_pair(self):
        torch.set_num_threads(1)
        torch.manual_seed(7)
        models={w:n.p.network(42,'cpu',w) for w in (4,8,16)}
        state=n.p.parameters(models[16])
        data=(torch.randn(12,3,32,32),torch.arange(8),torch.randn(10,3,32,32),np.arange(10),np.arange(10)==0)
        for r in (129,192):
            saved={'s16.'+k:v for k,v in state.items()}
            record=dict(round=r,dispatch=r-1,evaluation_phase=r%64,models={})
            views,_=n.dispatch({16:state},[4,8,16]*10,'FedRolex',r)
            for w,net in models.items():
                m,pred,z=n.evaluate(net,views[w],*data)
                record['models'][str(w)]=m
                saved[f'prediction{w}']=pred
                if r%16==0:saved[f'logits{w}']=z
                for key,v in net.named_buffers():saved[f'bn{w}.{key}']=v.numpy().copy()
            saved['record']=n.encode(record)
            pair=a.evaluate_pair(saved,r,models,data)
            rows,classes=[],[]
            a.compare(pair,{},*data[3:],rows,classes)
            self.assertEqual((len(rows),len(classes)),(6,60))
            self.assertEqual(rows[0]['last_phase'],(r-1)%64)
            np.testing.assert_array_equal(pair['last16'],pair['next16'])
            views,_=n.dispatch({16:state},[4,8,16]*10,'FedRolex',r-1)
            for w in (4,8,16):
                np.testing.assert_array_equal(pair[f'last{w}'],n.evaluate(models[w],views[w],*data)[1])
            saved['prediction4'][0]+=1
            with self.assertRaises(ValueError):a.evaluate_pair(saved,r,models,data)
