import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import numpy as np

import e60hi as h


class Contracts(unittest.TestCase):
    def test_matrix(self):
        jobs=list(h.plan())
        self.assertEqual(len(jobs),48)
        self.assertEqual(len({j[-1] for j in jobs}),48)
        self.assertTrue(h.REUSE.issubset(jobs))
        self.assertEqual(len(h.REUSE),14)
        self.assertEqual(Counter(h.method(j) for j in jobs if j not in h.REUSE),
            {'FedAvg':4,'HeteroFL':8,'FedDF':8,'ClusterFedAvg':8,'DCFL-S4':6})

    def test_predictions(self):
        p=np.arange(385)
        h.check_predictions(p[:257],p[:193],p)
        for pos in (192,256):
            bad=p[:257].copy()
            bad[pos]=-1
            with self.assertRaises(ValueError):
                h.check_predictions(bad,p[:193],p)

    def test_round_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for t in range(257):
                (folder/h.member(t)).touch()
            h.coverage(folder)
            (folder/h.member(257)).touch()
            with self.assertRaises(ValueError):
                h.coverage(folder)
            (folder/h.member(191)).unlink()
            with self.assertRaises(ValueError):
                h.coverage(folder)

    def test_window(self):
        job=next(j for j in h.plan() if j[0]=='ton-iot' and h.method(j)=='FedRolex')
        records=[dict(round=i,axes=i%128,metrics={},common_macro_f1=i/1000) for i in range(257)]
        ref=dict(common_macro_f1=.1765,condition=job[3])
        row=h.summarise(job,records,ref)
        self.assertAlmostEqual(row['mean256'],.2405)
        self.assertAlmostEqual(row['cycle_mean'],.1925)
        self.assertAlmostEqual(row['gain_pp'],6.4)
        records[256]['axes']=1
        with self.assertRaises(ValueError):
            h.summarise(job,records,ref)

    def test_reuse_cutoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            buf=io.BytesIO()
            with ZipFile(buf,'w') as z:
                for n in ['manifest.json','qualification.json']+[h.member(i) for i in range(385)]:
                    z.writestr('training/t/'+n,n)
            with ZipFile(buf) as z:
                folder=Path(tmp)/'t'
                h.g.stage(h.Previous(z),folder,256)
                h.coverage(folder)
                self.assertFalse((folder/h.member(257)).exists())

    def test_matching(self):
        rows=[dict(experiment=key,dataset=d,seed=s,condition='HOMO' if mode=='IID' else mode,
                   allocation=mode in ('HS','HSM'),initial=s) for d,s,i,mode,key in h.plan()]
        h.validate(rows)
        rows[0]['allocation']='wrong'
        with self.assertRaises(ValueError):
            h.validate(rows)
        with self.assertRaises(ValueError):
            h.validate(rows[:-1])
