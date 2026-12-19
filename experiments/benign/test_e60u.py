import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import e60u as u


class Tests(unittest.TestCase):
    def test_numerical(self):
        result=u.fixtures()
        self.assertTrue(result["distribution"]["passed"])
        self.assertEqual(result,u.fixtures())
        self.assertEqual(u.rms(np.full(3,1e300)),1e300)
        self.assertEqual(u.rms([1e-300]),1e-300)
        self.assertFalse(u.distribution(np.zeros(u.N))["passed"])

    def test_selection(self):
        data=[dict(zip(u.q.FIELDS,key)) for key in u.q.matrix()]
        jobs=u.selection(data)
        self.assertEqual(len(jobs),16)
        self.assertEqual(sum(x["method"] in u.q.MULTI for x in jobs),6)
        with self.assertRaises(ValueError):
            u.selection(jobs[:-1])

    def test_scores(self):
        metric=dict(confusion=[[1,1],[0,1]],macro_f1=2/3)
        self.assertAlmostEqual(u.verify_scores([0,0,1],np.array([0,1,1]),2,metric),2/3)
        with self.assertRaisesRegex(ValueError,"Macro-F1"):
            u.verify_scores([0,0,1],np.array([0,1,1]),2,dict(metric,macro_f1=1))
        with self.assertRaisesRegex(ValueError,"Confusion"):
            u.verify_scores([0,0,1],np.array([0,0,1]),2,metric)

    def test_observer(self):
        base={1:{"w":np.array([1.,2.])}}
        local={"w":np.array([4.,6.])}
        clients=[(i,None,None,local,None) for i in range(30)]
        before=u.q.digest(local["w"].tobytes())
        self.assertTrue(np.allclose(u.monitor(clients,base,[1]*30),np.sqrt(12.5)))
        self.assertEqual(u.q.digest(local["w"].tobytes()),before)
        with self.assertRaises(ValueError):
            u.monitor(clients[:-1],base,[1]*30)

    def test_references(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            data=[]
            for values in u.q.matrix():
                row=dict(zip(u.q.FIELDS,values))
                if row["method"]=="FedAvg":
                    data.append(dict(row,experiment=str(len(data)),median=u.REF[row["dataset"]],
                                     rebuilt_median=u.REF[row["dataset"]],first=1,last=128))
            refs,controls=u.r.references(data)
            tables={"controls":controls,"references":refs}
            u.r.publish(root/Path(u.R).stem,tables,{},"fixture")
            with patch.object(u.r,"analyse",return_value=tables):
                self.assertEqual(set(u.references(root)),set(u.REF))
                refs[0]["reference"]+=0.0001
                with self.assertRaisesRegex(ValueError,"reference mismatch"):
                    u.references(root)

    def test_archive(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/"report"
            out.mkdir()
            u.q.save(out/"fixture.json",u.fixtures())
            path,checksum=u.seal(out)
            with self.assertRaises(FileExistsError):
                u.seal(out)
            self.assertEqual(u.sha(path),checksum)
            with u.ZipFile(path) as z:
                self.assertTrue(json.loads(z.read("fixture.json"))["distribution"]["passed"])

    def test_failure_preservation(self):
        with tempfile.TemporaryDirectory() as td, patch.object(u.subprocess,"check_output",return_value="rev"), patch.object(
                u,"snapshot",return_value={}) as check, patch.object(u,"references",side_effect=ValueError("drift")):
            root=Path(td)
            with self.assertRaisesRegex(ValueError,"drift"):
                u.run(root,root/"run",root/"pkg")
            self.assertEqual(check.call_count,2)
            self.assertFalse((root/"run.zip").exists())
            self.assertTrue((root/"run"/"fixtures.json").exists())
