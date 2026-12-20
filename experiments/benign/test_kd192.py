import unittest
import torch
from kd192 import ImageServer, JOBS, p, n


class KD(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(42)
        self.kd,self.val = torch.randn(2,12,3,32,32)
        self.labels = torch.arange(12)%10

    def test_pools(self):
        with self.assertRaises(ValueError):
            ImageServer('FedDF',42,self.kd,self.val,self.labels)

    def test_servers(self):
        groups = {w:list(range(i*10,i*10+10)) for i,w in enumerate((4,8,16))}
        states = {w:p.parameters(p.network(42,'cpu',w)) for w in groups}
        rows = {i:(states[w],0.) for w,clients in groups.items() for i in clients}
        before = {w:n.signature(s) for w,s in states.items()}
        for method in JOBS.values():
            val = (None,None) if method=='FedDF' else (self.val,self.labels)
            server = ImageServer(method,42,self.kd,*val)
            got,trace = server(states,groups,rows,[range(2)]*30,1)
            self.assertEqual({w:n.signature(s) for w,s in states.items()},before)
            self.assertEqual(set(got),set(states))
            for w in groups:
                self.assertEqual(set(got[w]),set(states[w]))
                self.assertEqual(server.restore(got[w])(self.val).shape,(12,10))
            if method=='FedDF':
                self.assertEqual((trace['teachers'],trace['steps']),(30,1))
            else:
                report = trace['decision']
                self.assertEqual(sorted(v['steps'] for v in report['decisions']),[0,3,3])
                self.assertEqual(report['metric'],'accuracy')
            self.assertEqual(sum(trace['samples'].values()),60)
            n.encode(trace)
