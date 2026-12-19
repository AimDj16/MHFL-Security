import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

from image_hs import PINS, skew, verify_partitions


class MatchedHS(unittest.TestCase):
    def test_pins(self):
        self.assertEqual(PINS,{
            "cifar10":"211109293ee60a1b263a28b43fc849b49193a82c61d5ea5afde6d8161e585407",
            "fashion-mnist":"e2df51fc930c489fd79121aa4cdaf4b37fff8205413f233a5bf7d90939a55c99"})

    def test_partition_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = {}
            for name in PINS:
                path = root/(name+"-partition.json")
                path.write_bytes(name.encode())
                fixture[name] = hashlib.sha256(path.read_bytes()).hexdigest()
            with patch.dict(PINS,fixture):
                self.assertEqual(verify_partitions(root)["actual"],fixture)
                for name in PINS:
                    path = root/(name+"-partition.json")
                    path.write_bytes(b"changed")
                    with self.assertRaises(ValueError):
                        verify_partitions(root)
                    path.write_bytes(name.encode())

    def test_real_sizes(self):
        for name,n in (("cifar10",40500),("fashion-mnist",48600)):
            y = np.random.default_rng(19).permutation(np.repeat(np.arange(10),n//10))
            hashes = set()
            for seed in (42,211):
                iid = dict(partition_sha256=PINS[name],owner=np.arange(n)%30,
                           allocation="iid",widths=[64]*30,calibration_positions=np.arange(1024),
                           matching_strata=np.repeat(np.arange(3),10))
                result,audit = skew(name,seed,y,iid)
                replay,again = skew(name,seed,y,iid)
                self.assertEqual(audit,again)
                np.testing.assert_array_equal(replay["owner"],result["owner"])
                np.testing.assert_array_equal(result["counts"].sum(0),np.bincount(y))
                np.testing.assert_array_equal(result["counts"].sum(1),np.full(30,n//30))
                for field in ("widths","calibration_positions","matching_strata","partition_sha256"):
                    np.testing.assert_array_equal(result[field],iid[field])
                np.testing.assert_array_equal(iid["owner"],np.arange(n)%30)
                self.assertGreater(audit["tv_mean"],.1)
                self.assertTrue(np.isfinite(result["js_bits"]).all())
                json.dumps(result,default=lambda a:a.tolist(),allow_nan=False)
                hashes.add(audit["allocation"])
            self.assertEqual(len(hashes),2)

    def test_wrong_pool(self):
        with self.assertRaises(ValueError):
            skew("cifar10",42,np.arange(40500)%10,dict(partition_sha256="wrong"))
