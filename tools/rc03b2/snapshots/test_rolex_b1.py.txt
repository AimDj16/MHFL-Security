import unittest
import numpy as np
import rolex_b1 as b
from unittest.mock import patch


class Audit(unittest.TestCase):
    def test_schedule(self):
        m=b.groups()
        np.testing.assert_array_equal(m.sum(0)[:,0],[16,32,64])
        np.testing.assert_array_equal(np.bincount(m[0].sum(0)),[0,32,16,16])

    def test_hm(self):
        for d,n in b.SIZES.items():
            seed=42
            strata=np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))
            mark=dict(counts=np.full((30,10),n//10),matching_strata=strata,
                      partition_sha256=b.PINS[d],owner=np.repeat(np.arange(30),n),
                      widths=np.array(b.WIDTH)[strata])
            b.validate(mark,d,seed,'HM')
            mark['counts'][0,0]+=1
            with self.assertRaises(ValueError):b.validate(mark,d,seed,'HM')

    def test_hsm_producer_roundtrip(self):
        from image_hs import skew
        import json
        for d,n in b.SIZES.items():
            for seed in (42,211):
                with self.subTest(dataset=d,seed=seed):
                    strata=np.random.default_rng([seed,90]).permutation(np.repeat(np.arange(3),10))
                    iid=dict(partition_sha256=b.PINS[d],allocation='synthetic',owner=np.tile(np.arange(30),n),
                             matching_strata=strata,widths=np.array(b.WIDTH)[strata])
                    mark,_=skew(d,seed,np.repeat(np.arange(10),3*n),iid)
                    mark=json.loads(json.dumps(mark,default=lambda a:a.tolist()))
                    # Only the synthetic fixture has a substitute pin.
                    with patch('builtins.print'),patch.dict(b.HS,{(d,seed):mark['allocation']}):
                        b.validate(mark,d,seed,'HSM')
                        ids=mark['owner']
                        j=next(i for i,x in enumerate(ids) if x!=ids[0])
                        ids[j],ids[0]=ids[0],ids[j]
                        with self.assertRaisesRegex(ValueError,'fingerprint'):
                            b.validate(mark,d,seed,'HSM')

    def test_absence(self):
        counts=np.ones((30,10),int)
        counts[20:,0]=0
        widths=np.repeat(b.WIDTH,10)
        hist={('cifar10',42,w,c):dict.fromkeys(range(129,193),(False,.9,.9)) for w in b.WIDTH for c in range(10)}
        rows={k:[] for k in ('summary','by_class','clients','head','contributors')}
        with patch('builtins.print'):
            b.analyse('HSM','cifar10',42,counts,widths,hist,b.groups(),rows)
        self.assertAlmostEqual(rows['head'][0]['weight_mass_without_examples_pct'],100*17/24)
        self.assertEqual(rows['contributors'][2]['zero_support_coordinate_rounds'],6144)
        self.assertEqual(rows['summary'][2]['absent_classes'],1)
        self.assertEqual(rows['by_class'][20]['unsupported_weight_contributions'],192*10*64)
