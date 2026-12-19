import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch
import night192 as n
from night_maps import axes, dispatch, WIDTHS, COUNTS, SHARED, p, f


class Night(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(len(n.HOSTS),8)
        jobs = [(mode,m,d,s,w) for _,_,mode,m,ws in n.JOBS.values()
                for d in n.DATASETS for s in n.SEEDS for w in ws]
        self.assertEqual(len(jobs),40)
        self.assertEqual(len(set(jobs)),40)

    def test_option_a(self):
        for w in WIDTHS:
            model = p.network(42,'cpu',w)
            self.assertEqual(sum(t.numel() for t in model.parameters()),COUNTS[w])
            for r in range(64):
                fields = axes(w,r)
                self.assertEqual(fields,axes(w,r+64))
                self.assertEqual({k:tuple(map(len,v)) for k,v in fields.items()},
                                 {k:tuple(v.shape) for k,v in model.named_parameters()})
                for j in range(3,12):
                    inp = fields[f'{j}.branch.0.weight'][1]
                    out = fields[f'{j}.branch.3.weight'][0]
                    self.assertEqual(inp,out[:len(inp)])
                    if j in (6,9):
                        half = 16 if j==6 else 32
                        self.assertTrue(all(i>=half for i in out[len(inp):]))
                    else:
                        self.assertEqual(inp,out)
            self.assertEqual(len({axes(w,t)['9.branch.0.weight'][0] for t in range(64)}),64)

    def test_aggregation(self):
        s = p.parameters(p.network(42,'cpu'))
        torch.manual_seed(17)
        x = torch.randn(3,3,32,32)
        full = p.network(42,'cpu').eval()
        for method in SHARED:
            for r in (0,17,63):
                bases,merge = dispatch({16:s},list(WIDTHS),method,r)
                rows = {}
                sums = {k:np.zeros_like(v) for k,v in s.items()}
                counts = {k:np.zeros_like(v) for k,v in s.items()}
                for i,w in enumerate(WIDTHS):
                    maps = axes(w,r if method=='FedRolex' else 0)
                    local = {}
                    for k,v in bases[w].items():
                        ix = np.ix_(*maps[k])
                        np.testing.assert_array_equal(v,s[k][ix])
                        local[k] = v + np.float32(i+1)
                        sums[k][ix] += local[k]
                        counts[k][ix] += 1
                    rows[i] = (local,0)
                got = merge(rows,[1]*3)[16]
                for k,v in got.items():
                    np.testing.assert_allclose(v,sums[k]/counts[k],atol=1e-6)
                alt = p.network(42,'cpu').eval()
                f.restore(alt,bases[16],1)
                with torch.no_grad():
                    torch.testing.assert_close(alt(x),full(x),rtol=2e-4,atol=2e-4)

    def test_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'sample.npz'
            n.store(path,dict(x=np.arange(3)))
            np.testing.assert_array_equal(n.load(path)['x'],np.arange(3))
            np.savez(path,x=np.arange(4),checksum='wrong')
            with self.assertRaises(ValueError):
                n.load(path)

    def test_full_reporting(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)/'fixture'
            folder.mkdir()
            truth = np.arange(10)
            flags = truth==1
            result = {k:f.scores(np.diag(m.astype(int))) for k,m in
                      [('primary',truth>=0),('without_flags',~flags)]}
            rows = []
            for r in range(193):
                row = dict(round=r,clients=[0]*30 if r else [],models={'4':result})
                arrays = dict(record=n.encode(row),prediction4=truth)
                if r%16==0:
                    arrays['logits4'] = np.eye(10,dtype=np.float32)
                n.store(folder/f'round-{r:03}.npz',arrays)
                rows.append(row)
            a,b,c = [],[],[]
            n.summarise(folder,rows,truth,flags,[4],{},a,b,c)
            self.assertEqual((len(a),len(b),len(c)),(2,386,3860))
            self.assertEqual(a[0]['mean32'],1)
            n.write(folder/'summary.csv',a)
            with patch('sys.stdout'):
                n.archive(folder,Path(d)/'fixture.zip')
                n.archive(folder,Path(d)/'fixture.zip')

    def test_ownership(self):
        for (d,s),pin in n.HS.items():
            self.assertEqual(len(pin),64)
            y = np.repeat(np.arange(10),4050 if d=='cifar10' else 4860)
            owner,audit = f.assignment(y,s,False,.5)
            mark = dict(owner=owner,allocation=audit['allocation'],partition_sha256=n.PINS[d],
                        matching_strata=np.random.default_rng([s,90]).permutation(np.repeat(np.arange(3),10)))
            hs,_ = n.skew(d,s,y,mark)
            with self.assertRaises(ValueError):
                n.ownership(d,s,'HSM',y,mark,0)
            from unittest.mock import patch
            with patch.dict(n.HS,{(d,s):hs['allocation']}):
                a,_,_ = n.ownership(d,s,'HS',y,mark,4)
                b,_,_ = n.ownership(d,s,'HSM',y,mark,0)
                np.testing.assert_array_equal(a['owner'],b['owner'])
