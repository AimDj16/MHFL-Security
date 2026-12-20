import io
import json
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
import numpy as np
import audit as a


def mark():
    owner = np.repeat(np.arange(30),1350)
    return dict(partition_sha256=a.PINS['cifar10'],owner=owner.tolist(),
                allocation=a.sha(owner.astype('<i4').tobytes()),counts=[[135]*10]*30,
                widths=[4]*30,calibration_ids=list(range(1024)),
                matching_strata=np.random.default_rng([42,90]).permutation(np.repeat(np.arange(3),10)).tolist(),
                calibration_positions=np.random.default_rng([42,817]).permutation(40500)[:1024].tolist())


class Contracts(unittest.TestCase):
    def test_design(self):
        jobs = list(a.jobs())
        self.assertEqual(len(jobs),12)
        self.assertEqual(sum(4*len(j[2])*len(j[4]) for j in jobs),64)

    def test_swapped_owners(self):
        m = mark()
        m['owner'][0],m['owner'][-1] = 29,0
        with self.assertRaisesRegex(ValueError,'Owner fingerprint'):
            a.validate_mark(m,'cifar10',42,'HOMO',4,False)

    def test_phase(self):
        with self.assertRaisesRegex(ValueError,'phase'):
            a.client_checks(dict(round=64,clients=[dict(client=i) for i in range(30)],
                                 dispatch=63,evaluation_phase=63),64,[4]*30,1350,False,'FedRolex',42)

    def test_dimension(self):
        clients = [dict(client=i,n=1350,loss=0,width=4,dimension=10,upload_bytes=40) for i in range(30)]
        with self.assertRaisesRegex(ValueError,'shape'):
            a.client_checks(dict(round=1,clients=clients,dispatch=0,evaluation_phase=0),
                            1,[4]*30,1350,False,'FedAvg',42)

    def test_wrong_macro(self):
        with self.assertRaisesRegex(ValueError,'Score'):
            a.scores(np.array([[500,500,0,0]]*10),1,.9,'cifar10','primary')

    def test_sidecar(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)/'Images192-v1-PC01.zip'
            p.write_bytes(b'original')
            Path(str(p)+'.sha256').write_text('0'*64)
            with self.assertRaisesRegex(ValueError,'Sidecar'):
                a.select(a.discover([Path(root)]),p.stem,'PC01',None)
            self.assertEqual(p.read_bytes(),b'original')

    def test_complete_history(self):
        labels = np.repeat(np.arange(10),500)
        metric = dict(confusion=(np.eye(10,dtype=int)*500).tolist(),macro_f1=1,accuracy=1)
        clients = [dict(client=i,n=1350,width=4,loss=0,dimension=17326,upload_bytes=69304,
                        base_l2=1,update_l2=0,rms=0) for i in range(30)]
        m = mark()
        def read(name):
            if name.endswith('.json'):
                return json.dumps(m).encode()
            r = int(name[-7:-4])
            row = dict(context='a',round=r,clients=clients if r else [],dispatch=r-1 if r else None,
                       evaluation_phase=0,models={'4':dict.fromkeys(a.SCOPES,metric)})
            values = {'record':json.dumps(row),'prediction4':labels.astype('u1'),
                      's4.w':np.zeros(17326,'f4'),'bn4.mean':np.zeros(4)}
            if r%16==0:
                values['logits4'] = np.eye(10,dtype='f4')[labels]
            stream = io.BytesIO()
            np.savez(stream,**values)
            return stream.getvalue()
        out = defaultdict(list)
        dev = {'cifar10':(labels,np.zeros(len(labels),bool))}
        history = list(a.full_case(None,'case',('cifar10',42,'HOMO','FedAvg'),4,False,dev,read,out))
        self.assertEqual(len(history),386)
        self.assertEqual(len(out['N_clients']),5760)
        self.assertEqual(len(out['M_support']),10)
        self.assertTrue(np.all(history[-1][1][:,3]==1))


if __name__=='__main__':
    unittest.main()
