import io
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import image_two as m


class Replay(unittest.TestCase):
    def test_hosts(self):
        a=dict(host="STU-CZC623738D",torch="X")
        b=dict(host="STU-CZC6237384",torch="X")
        m.check_environment(a,b)
        with self.assertRaises(ValueError):
            m.check_environment(a,dict(b,torch="Y"))
        with self.assertRaises(ValueError):
            m.check_environment(a,a)

    def test_drift(self):
        buf=io.BytesIO()
        metric=dict(confusion=[[2,0],[0,1]])
        np.savez(buf,w=np.ones(2),prediction=np.array([0,0,1]),
                 record=json.dumps(dict(primary=metric,without_flags=metric)))
        src=SimpleNamespace(read=lambda key:buf.getvalue())
        args=[src,"prefix",3,dict(w=np.ones(2)),np.array([0,0,1]),(metric,metric)]
        m.compare_prefix(*args)
        for index,bad in [(3,dict(w=np.zeros(2))),(4,np.ones(3)),
                          (5,(metric,dict(confusion=[[1,1],[0,1]])))]:
            trial=args.copy()
            trial[index]=bad
            with self.assertRaises(ValueError):
                m.compare_prefix(*trial)

    def test_all_four(self):
        verified={d:((0,0),(0,0,0,0)) for d in m.SETTINGS}
        parts={(d,s):({None:(0,"sha")},[]) for d in verified for s in m.SEEDS}
        with tempfile.TemporaryDirectory() as tmp,patch.object(m.torch,"tensor",return_value=0),patch.object(
                m,"trajectory",return_value=[dict(round=i) for i in range(4)]) as runner:
            m.verify_replays(Path(tmp),None,verified,parts,dict(reference_host="a",host="b"))
            self.assertEqual(runner.call_count,4)
            self.assertTrue(all(c.args[3:5]==("HOMO","FedAvg") for c in runner.call_args_list))
