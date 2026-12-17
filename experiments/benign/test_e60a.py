import tempfile
from pathlib import Path
from zipfile import ZipFile
import unittest

import e60a as a
import ids_matrix as m


class Checks(unittest.TestCase):
    def test_synthetic(self):
        a.synthetic()

    def test_thresholds(self):
        self.assertEqual(a.verdict(True,0,0),'EXACT')
        self.assertEqual(a.verdict(False,0,0),'NEAR')
        self.assertEqual(a.verdict(False,1e-5,0),'NEAR')
        self.assertEqual(a.verdict(False,1.01e-5,0),'DIFFERENT')
        self.assertEqual(a.verdict(False,0,1),'DIFFERENT')

    def test_clean_pair(self):
        for d in m.MODELS:
            with self.subTest(dataset=d), tempfile.TemporaryDirectory() as temp:
                out = Path(temp)/'run'
                out.mkdir()
                data = m.load(d,None,True)
                model,state,ids,tiers,mark,_ = m.setup(data,d,42,'HM',dict(device='cpu'),None)
                with self.assertRaises(ValueError):
                    a.planner('FedRolex')(state,1,tiers)
                args = out,'demo',model,state,ids,data[1],mark,3
                folders = a.train_pair(*args)
                old = m.read(folders[1]/'history.json')[-1]
                (folders[1]/'round-003.npz').unlink()
                a.train_pair(*args)
                self.assertEqual(old['confusion'],m.read(folders[1]/'history.json')[-1]['confusion'])
                with self.assertRaises(ValueError):
                    a.train_pair(*args[:-1],4)
                avg = Path(temp)/'avg'
                avg.mkdir()
                m.train(avg,model,state,ids,data[1],42,[model.hidden[0]]*30,[],'test',3)
                with ZipFile(Path(temp)/'old.zip','w') as z:
                    for p in avg.glob('*.npz'):
                        z.write(p,'avg/'+p.name)
                    rows,summary = a.compare(model,state,folders,z,'avg',3)
                    self.assertEqual(len(rows),12)
                    self.assertEqual(len(summary),3)
                    self.assertEqual(summary[0]['decision'],'KEEP_SEPARATE')
                    self.assertEqual(rows[2]['status'],'EXACT')
                    (folders[0]/'deltas-001.json').unlink()
                    with self.assertRaises(FileNotFoundError):
                        a.compare(model,state,folders,z,'avg',3)
                a.seal(out)
                with self.assertRaises(ValueError):
                    a.seal(out)
