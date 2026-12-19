import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import numpy as np
import e60j as j


class ValidationBackend(j.NumPyBackend):
    kd_size = 1

    def confusion(self, model, classes):
        return ((1,0),(0,1))

    def digest(self, model):
        return j.hashlib.sha256(b''.join(v.tobytes() for v in model.values())).hexdigest()

    def train_candidate(self, *args):
        raise AssertionError('Single cluster must never distil')


class Audit(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(211)
        self.p = {k:rng.normal(size=shape).astype('f4') for k,shape in
                  [('0.weight',(8,4)),('0.bias',(8,)),('2.weight',(4,8)),
                   ('2.bias',(4,)),('4.weight',(2,4)),('4.bias',(2,))]}
        self.n = [9]*15+[10]*15

    def local(self, state):
        return [{k:v+i for k,v in state.items()} for i in range(30)]

    def test_full_width_permutation_and_reduction(self):
        for method,r in product(j.METHODS[:2],(1,2,3,8,9)):
            base, combine = j.dispatch(self.p,method,r)
            self.assertEqual(np.array_equal(base['0.bias'],self.p['0.bias']),
                             method=='HeteroFL' or r in (1,9))
            out, gap = combine(self.local(base),[1]*30)
            self.assertEqual(gap,0)
            expected = j.average(self.p,self.local(self.p),[1]*30,r)
            self.assertEqual(j.difference(out,expected),0)
            self.assertGreater(combine(self.local(base),self.n)[1],0.1)

    def test_cluster_and_s4(self):
        states = self.local(self.p)
        for method in j.METHODS[2:]:
            actual = j.single(self.p,states,self.n,2,ValidationBackend(),method,['a','b'],42)
            self.assertEqual(j.difference(actual,j.average(self.p,states,self.n,2)),0)

    def test_reject_bad_input(self):
        with self.assertRaises(ValueError):
            j.average(self.p,self.local(self.p),[1]*29,1)
        with self.assertRaises(ValueError):
            j.difference(self.p,{k:v*np.nan for k,v in self.p.items()})

    def test_summary(self):
        rows = [dict(dataset=d,seed=s,condition=c,capacity=w,method=m,round=r,
                     state_gap=0.,upload_gap=0.,changed=0,delta_pp=0.)
                for d,s,c,w,m,r in product(('5g-nidd','ton-iot'),(42,211),('HOMO','HS'),
                                            j.CAPS,j.METHODS,(1,2,3))]
        self.assertEqual(len(rows),288)
        self.assertTrue(all(a['status']=='MATCH_ON_PROBE' for a in j.report(rows)))
        rows[0]['changed']=1
        self.assertEqual(next(j.report(rows))['status'],'DIFFERENCE')
        rows[0]=rows[-1]
        with self.assertRaises(ValueError):
            list(j.report(rows))

    def test_immutable_seal(self):
        with TemporaryDirectory() as folder:
            out=Path(folder)/'E60J-test'
            out.mkdir()
            for name in ('run.json','rounds.csv','summary.csv'):
                (out/name).write_text('test')
            j.seal(out)
            with self.assertRaises(ValueError):
                j.seal(out)

    def test_one_hidden_layer_with_one_sample_imbalance(self):
        state = {k:v for k,v in self.p.items() if not k.startswith('4.')}
        for method in j.METHODS[:2]:
            base, combine = j.dispatch(state,method,32)
            local = self.local(base)
            for n in ([25532]*9+[25533]*21, [4431]*29+[4432]):
                out, gap = combine(local,n)
                self.assertGreater(gap,0)
                self.assertEqual(j.difference(out,j.average(state,self.local(state),[1]*30,32)),0)

    @unittest.skipUnless(j.sys.platform == 'win32', 'PC02 CUDA smoke test')
    def test_cuda_case(self):
        import torch
        import ids_matrix as m
        from tier_server import server
        rng = np.random.default_rng(42)
        x = rng.normal(size=(90,4)).astype('f4')
        y = np.arange(90)%2
        data = (x,y,x,y,None,['a','b'])
        model = m.TierMLP(x,x,y,42,'cuda')
        model.k, model.hidden = 2,(8,4)
        model.set_policy('base')
        servers = {'ClusterFedAvg':server('ClusterFedAvg','cuda'),
                   'DCFL-S4':server('DCFL-S4','cuda',torch.from_numpy(x.copy()),
                                     torch.from_numpy(x.copy()),torch.tensor(y,dtype=torch.long))}
        records = j.case(model,self.p,np.split(np.arange(90),30),data,42,servers,{})
        self.assertEqual(len(records),12)
        self.assertTrue(all(v['upload_gap'] <= 1e-7 for v in records))
