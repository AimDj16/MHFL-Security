from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import hashlib
import rolex_transfer as t
import frozen_rolex as r


class Transfer(unittest.TestCase):
    def test_route(self):
        for pc,origin in [('PC05','PC04'),('PC07','PC02')]:
            self.assertEqual(t.PAIRS[pc],origin)
            self.assertEqual(t.HASH[origin],r.PINS[origin][1])
            for host in (pc,origin):
                self.assertEqual(r.n.HOSTS[t.HOST[host]],host)

    def test_copy_and_conflict(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            source = root/'one.zip'
            source.write_bytes(b'parent')
            pin = t.digest(source)
            source.with_suffix('.zip.sha256').write_text(pin.upper()+'\n')
            for _ in range(2):
                t.transfer(source,root/'two',pin)
            dest = root/'two'/source.name
            dest.write_bytes(b'conflict')
            with self.assertRaises(ValueError):
                t.transfer(source,root/'two',pin)
            self.assertEqual(dest.read_bytes(),b'conflict')
            with self.assertRaises(ValueError):
                t.transfer(source,root/'three','0'*64)
            self.assertEqual(source.read_bytes(),b'parent')

    def test_roundtrip(self):
        with TemporaryDirectory() as d,patch.object(t.Path,'home',return_value=Path(d)):
            cloud = Path(d)/'OneDrive - UWE Bristol'/'MHFL-Transfer'
            cloud.mkdir(parents=True)
            results = Path(d)/'MHFL-results'
            results.mkdir()
            for pc,origin in t.PAIRS.items():
                name = f'Images192-v1-{origin}.zip'
                payload = origin.encode()
                pin = hashlib.sha256(payload).hexdigest()
                def setup(name):
                    (results/name).write_bytes(payload)
                    (results/(name+'.sha256')).write_text(pin)
                setup(name)
                with patch.dict(t.HASH,{origin:pin}):
                    for host,action in ((origin,'export'),(pc,'import'),(pc,'return')):
                        if action=='return':
                            output = f'RolexBN-v1-{origin}-on-{pc}.zip'
                            setup(output)
                        with patch.object(t.platform,'node',return_value=t.HOST[host]),patch('sys.argv',['t',action]):
                            t.main()
                self.assertEqual((results/'FedRolex-imports-v1'/name).read_bytes(),payload)
                self.assertEqual((cloud/'FedRolex-192-v1'/'audits'/output).read_bytes(),payload)
