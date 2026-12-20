import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import e60r
import e60s as s
from e60m import matrix
from test_e60r import fixtures


def mock_clean():
    return [dict(clean_id=str(i),**dict(zip(s.FIELDS,fields)))
            for i,fields in enumerate(matrix())]


class Registry(unittest.TestCase):
    def test_matrix_and_reordering(self):
        clean = mock_clean()
        rows = s.registry(clean)
        self.assertEqual(rows,s.registry(clean[::-1]))
        self.assertEqual(sum(r["execution"]=="BLOCKED" for r in rows),576)
        self.assertEqual(len({r["logical_id"] for r in rows}),640)

    def test_missing_and_duplicate(self):
        clean = mock_clean()
        for bad in (clean[:-1],clean[:-1]+clean[:1]):
            with self.assertRaises(ValueError):
                s.registry(bad)

    def test_invalid_rows(self):
        clean = mock_clean()
        for edit in [dict(logical_id="duplicate"),dict(clean_id="missing"),dict(seed="0"),
                     dict(proportion_pct=0),dict(release=True),dict(assigned_host="PC02")]:
            rows = s.registry(clean)
            if "logical_id" in edit:
                rows[0].update(edit)
            rows[1].update(edit)
            with self.assertRaises(ValueError):
                s.validate(clean,rows)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)/"report"
            args = (out,{"attempts":[]},{},{},"test")
            path,h = s.publish(*args)
            with self.assertRaises(FileExistsError):
                s.publish(*args)
            self.assertEqual(s.sha(path),h)

    def test_failure_rechecks_inputs(self):
        with patch.object(s,"verify_inputs",return_value={}) as verify, patch.object(
                s,"audit",side_effect=ValueError("failed")):
            with self.assertRaisesRegex(ValueError,"failed"):
                s.run(Path("."),"test")
            self.assertEqual(verify.call_count,2)

    def test_changed_inputs_block_publication(self):
        with patch.object(s,"verify_inputs",side_effect=[{},{"changed":1}]), patch.object(
                s,"audit",return_value=({},{})), patch.object(s,"publish") as publish:
            with self.assertRaisesRegex(ValueError,"Prior evidence"):
                s.run(Path("."),"test")
            publish.assert_not_called()


def make_q(root,pins):
    folder = root/s.Q
    folder.mkdir()
    with ZipFile(root/s.K) as k:
        rows = s.index(k)
    reports = []
    for row in rows:
        name = row["experiment"]
        meta = dict(row=row,env={"host":"fixture"},transition=[128,129],reconstructed=True,
                    source_sha256=pins[s.K if row["archive"]=="E60K" else s.HI],
                    checkpoints={str(x):"dummy" for x in range(257)},development_sha256="dummy")
        with ZipFile(folder/(name+".zip"),"x") as z:
            z.writestr("manifest.json",s.encode(meta))
        reports.append(dict(file=name+".zip",experiment=name,method=row["method"],
                            content=s.digest(s.encode({k:v for k,v in meta.items() if k!="env"}))))
    (folder/"verification.json").write_bytes(s.encode(dict(
        status="PASS",pins=pins,reports=reports,host="fixture")))
    inventory = "".join(s.sha(p)+"  "+p.name+"\n" for p in folder.iterdir())
    (folder/"SHA256SUMS.txt").write_text(inventory)


class Integration(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fixtures(root)
            pins = {p.name:s.sha(p) for p in root.iterdir()}
            make_q(root,pins)
            with patch.object(s,"PINS",pins),patch.object(e60r,"PINS",pins):
                inputs = {k.replace("/",chr(92)):v for k,v in s.snapshot(root).items()}
                tables = {k:[{"fixture":1}]*n for k,n in
                          (("references",2),("controls",24),("windows",720))}
                archive,h = e60r.publish(root/Path(s.R).stem,tables,inputs,s.R_REV)
                self.assertEqual(archive.name,s.R)
                with patch.object(s,"R_HASH",h):
                    path = s.run(root,"synthetic")
                    with ZipFile(path) as z:
                        self.assertEqual(len(s.table(z,"clean_references.csv")),64)
                        self.assertEqual(len(s.table(z,"experiment_registry.csv")),640)
                        self.assertEqual(len(s.table(z,"workstations.csv")),8)
                        self.assertEqual(s.table(z,"attempts.csv"),[])
                        self.assertEqual(json.loads(z.read("readiness.json"))["counts"],
                                         dict(clean=64,A1=192,A2=192,A3=192))
                    (root/s.Q/"synthetic-0.zip").write_bytes(b"corruption")
                    with self.assertRaisesRegex(ValueError,"inventory mismatch"):
                        s.verify_inputs(root)
                with self.assertRaisesRegex(ValueError,"archive checksum"):
                    s.verify_inputs(root)
