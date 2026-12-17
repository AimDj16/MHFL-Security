import unittest
import tempfile
from pathlib import Path
import epoch_two as e


class Tests(unittest.TestCase):
    def test_policy(self):
        a=dict(settings=["SGD",.05,2,128],allocation="a")
        e.match(a,a)
        with self.assertRaises(ValueError):
            e.match(a,dict(a,allocation="b"))

    def test_restart(self):
        e.m.configure_device("cpu")
        datasets={d:e.m.load(d,None,True) for d in e.DATA}
        old=e.m.POLICY.copy()
        env=dict(device="cpu",rounds=1)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            names=e.queue(out,datasets,env)
            self.assertEqual(len(set(names)),20)
            self.assertEqual(old,e.m.POLICY)
            for name in names:
                self.assertEqual(e.read(out/name/"manifest.json")["settings"],["SGD",.05,2,128])
            target=out/names[-1]
            before=e.read(target/"history.json")[-1]["confusion"]
            (target/"round-001.npz").unlink()
            e.queue(out,datasets,env)
            self.assertEqual(before,e.read(target/"history.json")[-1]["confusion"])
