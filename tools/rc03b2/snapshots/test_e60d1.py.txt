"""CPU-only regression checks. No DataHub input required."""
import tempfile
import unittest
from unittest.mock import patch

import e60d1 as e
import numpy as np
from pathlib import Path


class StageA(unittest.TestCase):
    def test_counts(self):
        for name, expected in zip(e.PINS, [(132931,7385,7385), (765981,42555,42554),
                                           (48600,2700,2700), (40500,2250,2250)], strict=True):
            total = e.SIZES[name][0]
            q = e.quotas(np.bincount(np.arange(total) % e.SIZES[name][3]))
            self.assertEqual(tuple(q.sum(1)), expected)

    def test_links(self):
        a = np.array([0,0,1,2,3,4])
        b = np.array([4,2,2,1,1,0])
        c = np.array([1,2,3,3,4,5])
        np.testing.assert_array_equal(e.components([a,b,c]), [0,0,0,0,0,1])

    def test_float(self):
        x = np.array([[0.], [-0.]], dtype=">f4")
        self.assertEqual(*e.fingerprints(x))
        self.assertTrue(np.signbit(x[1,0]))
        with self.assertRaises(ValueError):
            e.fingerprints(np.array([[np.inf]]))

    def test_full_counts_replay(self):
        for name, counts in [
            ("ton-iot", [34233,14118,14219,14256,14228,744,13992,13935,13995,13981]),
            ("5g-nidd", [334405,809,320139,6805,98569,51187,14030,14037,11109]),
            ("fashion-mnist", [5400]*10), ("cifar10", [4500]*10)]:
            y = np.repeat(np.arange(len(counts)), counts)
            groups = np.arange(len(y))
            groups[:100] = groups[-1]  # mixed-label component
            owners, q = e.assign(name, y, groups)
            np.testing.assert_array_equal(owners, e.assign(name, y, groups)[0])
            self.assertTrue((owners[:100] == owners[-1]).all())
            for i in range(3):
                np.testing.assert_array_equal(np.bincount(y[owners == i]), q[i])

    def test_impossible(self):
        y = np.arange(200) % 2
        owners, target = e.assign("fixture", y, y)
        self.assertFalse(owners.any())
        self.assertTrue(target[1:].all())

    def test_evidence(self):
        def batch(start, n):
            ids = np.arange(start, start+n)
            return (ids[:, None].astype("f4"), ids % 2, ids, np.zeros(n, bool), [])
        train, dev = batch(0, 200), batch(200, 20)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(e.PINS, toy="fixture"), \
                patch.dict(e.SIZES, toy=(200,20,(1,),2,0)):
            out = Path(tmp) / "new"
            out.mkdir()
            r = e.qualify("toy", train, dev, out)
            self.assertFalse(r["review"])
            e.archive(out)
            before = e.digest(out.with_suffix(".zip"))
            with self.assertRaises(FileExistsError):
                e.archive(out)
            self.assertEqual(before, e.digest(out.with_suffix(".zip")))
            with self.assertRaisesRegex(ValueError, "Source overlap"):
                e.qualify("toy", train, batch(198,20), out)
            dev[0][0] = train[0][0]
            again = Path(tmp) / "again"
            again.mkdir()
            self.assertTrue(e.qualify("toy", train, dev, again)["review"])
            for role in e.ROLES:
                p = "toy/" + role + ".npy"
                self.assertEqual(e.digest(out / p), e.digest(again / p))


if __name__ == "__main__":
    unittest.main(verbosity=2)
