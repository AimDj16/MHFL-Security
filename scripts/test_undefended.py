"""Offline fixtures. No data, models or training dependencies."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import evaluate_undefended as ev


def sample(metric="macro_f1"):
    for seed in ev.SEEDS:
        for cond, drop in zip(ev.CONDITIONS, (.01,.02,.03,.08)):
            for i in ev.ROUNDS:
                yield metric,"clean",0,seed,cond,i,.8,.8
                yield metric,"example",10,seed,cond,i,.8,.8-(drop if i>=29 else 0)


class Checks(unittest.TestCase):
    def test_window_and_interaction(self):
        tables = ev.evaluate(sample())
        row = tables["paired"][0]
        self.assertAlmostEqual(row["effect_pp"],1)
        self.assertAlmostEqual(row["mean32_pp"],.125)
        self.assertAlmostEqual(next(r["interaction_pp"] for r in tables["contrasts"]
                                    if r["scenario"]=="example"),4)

    def test_direction(self):
        for metric in ("tmr","asr"):
            self.assertAlmostEqual(ev.evaluate(sample(metric))["paired"][0]["effect_pp"],-1)

    def test_missing_seed(self):
        tables = ev.evaluate(r for r in sample() if r[3]==42)
        self.assertTrue(all(r["effect_pp"] is None for r in tables["summary"]))

    def test_invalid(self):
        rows = list(sample())
        for bad in (rows[1:], rows+[rows[0]], rows[:-1], rows[2::2],
                    [(*rows[0][:-1],float("nan"))]+rows[1:],
                    [rows[0],(*rows[1][:-2],.9,.7)]+rows[2:]):
            with self.assertRaises(ValueError):
                ev.evaluate(bad)

    def test_csv(self):
        text = ("dataset,defence,split,aggregation,condition,seed,scenario,percent,round,metric,clean,observed\n"
                "ton-iot,none,development,FedAvg,HS,42,example,10,1,accuracy,0.75,0.65\n")
        for change in ("none","filter","wrong"):
            s = text.replace("none","filter") if change=="filter" else text.replace("FedAvg","FedRolex") if change=="wrong" else text
            rows = ev.convert(ev.read_csv(io.StringIO(s)), "ton-iot")
            if change=="none":
                self.assertEqual(next(rows)[4],"HS")
            else:
                with self.assertRaises(ValueError):
                    next(rows)

    def test_fashion_archive(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"fixture.zip"
            out = Path(d)/"report.zip"
            with ZipFile(path,"w") as z:
                z.writestr("manifest.json",json.dumps(dict(source="Fashion-MNIST", defence=False,
                    propagated=True,full_participation=True,rounds=32,seeds=[42,211])))
                z.writestr("curves.csv","seed,condition,scenario,percent,round,clean,observed,drop_pp\n"+
                    "".join(f"{s},{c},{k},{p},{i},0.8,0.8,0\n" for s in ev.SEEDS for c in ev.CONDITIONS
                            for k,p in ev.BASE_CASES|{("clean",0)} for i in ev.ROUNDS))
            original=ev.digest(path)
            ev.run([path],"fashion-mnist",out)
            self.assertEqual(ev.digest(path),original)
            with ZipFile(out) as z:
                self.assertEqual(json.loads(z.read("manifest.json"))["missing"],0)
            with self.assertRaises(ValueError):
                ev.run([path],"fashion-mnist",out)


if __name__ == "__main__":
    unittest.main()
