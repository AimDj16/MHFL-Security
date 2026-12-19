from contextlib import redirect_stdout
import csv
import io
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile
import numpy as np
import e60hi
import e60k as k


class Tests(unittest.TestCase):
    def test_plan(self):
        jobs=list(k.plan())
        self.assertEqual(len(jobs),16)
        self.assertEqual(len({j[-1] for j in jobs}),16)
        self.assertEqual({k.hidden(d,cap) for d,_,_,cap,_ in jobs},
                         {(8,),(16,),(32,16),(64,32)})
        self.assertEqual(k.POLICY['development_window'],[225,256])
        self.assertEqual(k.POLICY['rounds'],256)

    def test_fedavg_all_widths(self):
        ids=[range(i+1) for i in range(30)]
        expected=np.average(np.arange(30),weights=np.arange(1,31))
        for w in (8,16,32,64):
            s={'0.bias':np.zeros(w,dtype='f4'),'0.weight':np.zeros((w,3),dtype='f4')}
            groups,bases,agg=k.fedavg(s,2,[w]*30)
            self.assertEqual(groups,{w:list(range(30))})
            self.assertIs(bases[w],s)
            rows=[(i,None,None,{a:v+i for a,v in s.items()},0) for i in range(30)]
            for v in agg(rows,ids).values():
                np.testing.assert_allclose(v,expected,rtol=1e-7)
            with self.assertRaises(ValueError):
                agg(rows[:-1],ids)
            with self.assertRaises(ValueError):
                k.fedavg(s,1,[w]*29+[w+1])

    def test_fingerprints(self):
        owner=np.arange(30,dtype='<i4')
        ids=[np.array([i]) for i in range(30)]
        pin=hashlib.sha256(owner.tobytes()).hexdigest()
        k.verify_owner(owner,ids,pin)
        with self.assertRaises(ValueError):
            k.verify_owner(owner,ids[::-1],pin)
        state={'0.bias':np.zeros(8,dtype='f4')}
        block=dict(width=8,initial=k.initial_hash(state))
        k.check_initial(state,block,'5g-nidd','Small')
        state['0.bias'][0]=1
        with self.assertRaises(ValueError):
            k.check_initial(state,block,'5g-nidd','Small')

    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            state={'0.bias':np.zeros(8,dtype='f4')}
            np.savez(p/k.member(0),**state,record=json.dumps(dict(round=0,clients=[],context='a')),
                     cpu=np.array([1]),gpu=np.array([2]))
            self.assertEqual(k.checkpoint_gate(p,state,'a'),1)
            with self.assertRaises(ValueError):
                k.checkpoint_gate(p,state,'wrong')
            (p/k.member(2)).touch()
            with self.assertRaises(ValueError):
                k.checkpoint_gate(p,state,'a')

    def test_archived_references(self):
        buf=io.StringIO()
        cols=['experiment','dataset','seed','method','condition','initial','allocation']
        out=csv.writer(buf)
        out.writerow(cols)
        for job in e60hi.plan():
            d,s,i,c,n=job
            out.writerow([n,d,s,e60hi.method(job),'HOMO' if c=='IID' else c,'initial','same'])
        blocks=[dict(dataset=d,seed=s,condition=c,capacity=w)
                for d in k.POLICY['settings'] for s in (42,211)
                for c in ('HOMO','HS') for w in ('Small','Medium','Large')]
        run=dict(blocks=blocks,inputs={k.HI:k.PINS[k.HI]},policy=k.POLICY,development_only=True)
        def get():
            clean,audit=io.BytesIO(),io.BytesIO()
            with ZipFile(clean,'w') as z:
                z.writestr('summary.csv',buf.getvalue())
                z.writestr('policy.json',json.dumps(k.POLICY))
            with ZipFile(audit,'w') as z:
                z.writestr('run.json',json.dumps(run))
            with ZipFile(clean) as a, ZipFile(audit) as b:
                return k.refs(a,b)
        self.assertEqual(list(map(len,get())),[48,8,24])
        blocks[1]=blocks[0]
        with self.assertRaises(ValueError):
            get()

    def test_primary_index(self):
        old=[dict(experiment=j[-1],dataset=j[0],seed=j[1],condition='HOMO' if j[3]=='IID' else j[3],
                  method=e60hi.method(j),allocation='abc',initial='x',mean256=.91)
             for j in e60hi.plan()]
        rows=[dict(experiment=key,dataset=d,seed=s,condition=c,method='FedAvg',
                   capacity=cap,allocation='abc',initial='y',mean256=.9)
              for d,s,c,cap,key in k.plan()]
        e60hi.validate(old)
        index=k.combined(old,rows)
        self.assertEqual(len(index),64)
        self.assertEqual(sum(r['capacity']=='Large' for r in index),8)
        rows[0]['allocation']='wrong'
        with self.assertRaises(ValueError):
            k.combined(old,rows)

    def test_seal_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'E60K-test'
            out.mkdir()
            with self.assertRaises(ValueError):
                k.seal(out)
            for *_,key in k.plan():
                train=out/'training'/key
                train.mkdir(parents=True)
                for r in range(257):
                    (train/k.member(r)).write_bytes(b'fixture')
                folder=out/'evidence'/key
                folder.mkdir(parents=True)
                for n in ('predictions.npy','owner.npy','population.json','rounds.jsonl','local.npy'):
                    (folder/n).touch()
            with redirect_stdout(io.StringIO()):
                k.seal(out)
            with ZipFile(out.with_suffix('.zip')) as archive:
                self.assertEqual(len(archive.namelist()),4112+80+1)
            with self.assertRaises(ValueError):
                k.seal(out)

    def test_development_window(self):
        for rounds,first in [(1,1),(3,1),(31,1),(32,1),(33,2),(256,225)]:
            with self.subTest(rounds=rounds):
                history=[dict(round=i,macro_f1=i/256) for i in range(rounds+1)]
                result=dict(rounds=rounds,window=rounds-first+1,
                            common_macro_f1=(first+rounds)/512)
                k.verify_window(rounds,history,result)
                history[first-1]['macro_f1']=1.0
                k.verify_window(rounds,history,result)
                history[first]['macro_f1']=0.0
                with self.assertRaisesRegex(ValueError,'Development mean drift'):
                    k.verify_window(rounds,history,result)

    @unittest.skipUnless(sys.platform=='win32','PC02 GPU integration')
    def test_cuda_resume_replay(self):
        import ids_matrix as m
        import torch
        rng=np.random.default_rng(42)
        x=rng.normal(size=(120,4)).astype('f4')
        y=np.arange(len(x))%2
        ids=np.split(np.arange(len(x)),30)
        data=(x,y,x,y,None,['a','b'])
        for h in ((8,),(32,16)):
            model=m.TierMLP(x,x,y,42,'cuda')
            model.hidden,model.k=h,2
            model.set_policy('base' if len(h)==1 else 'epochs5')
            state=m.arrays(model.net(h[0]))
            widths=[h[0]]*30
            replay=m.qualify(model,state,ids,y,42,widths,k.fedavg)['replay']
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp)
                (out/'evidence').mkdir()
                folder=out/'training'/'fixture'
                folder.mkdir(parents=True)
                args=(folder,model,state,ids,y,42,widths,replay,'test')
                m.train(*args,1,planner=k.fedavg)
                self.assertEqual(k.checkpoint_gate(folder,state,'test'),2)
                hist=m.train(*args,3,planner=k.fedavg)
                owner=np.repeat(np.arange(30,dtype='<i4'),4)
                mark=dict(architecture='test-k',hidden=list(h),widths=widths,seed=42,method='FedAvg',
                          classes=['a','b'],rounds=3,mode='IID',
                          allocation=hashlib.sha256(owner.tobytes()).hexdigest())
                k.export(out,'fixture',mark,data,owner,hist)
                k.export(out,'fixture',mark,data,owner,hist)
                self.assertEqual(np.load(out/'evidence/fixture/predictions.npy').shape,(4,1,len(x)))
