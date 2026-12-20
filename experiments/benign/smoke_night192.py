"""Optional CPU restart test using synthetic inputs and the pinned DataHub."""
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import torch

import night192 as n
from image_attacks import ImageAttack


def main():
    n.f.bind(Path(os.environ['E58_HUB']))
    n.f.c7.base.configure(False)
    torch.manual_seed(42)
    with tempfile.TemporaryDirectory() as folder:
        clean_methods = [] if '--attacks-only' in sys.argv else [
            ('FedAvg',4),('ClusterFedAvg',0),('HeteroFL',0),('FedRolex',0)]
        for method,w in clean_methods:
            x = torch.randn(60,3,32,32)
            data = (x,torch.arange(60)%10,x[:20],np.arange(20)%10,np.arange(20)==0)
            mark = dict(matching_strata=np.arange(30)%3,owner=np.arange(60)%30,
                        calibration_positions=np.arange(20))
            mark,widths,groups = n.ownership('cifar10',42,'HM' if not w else 'HOMO',None,mark,w)
            path = Path(folder)/method
            def run(dest,r):
                return n.trajectory(dest,42,data,mark,widths,groups,dict(method=method),r)
            run(path,1)
            run(path,2)
            other = Path(folder)/(method+'other')
            run(other,2)
            a,b = (n.load(q/'round-002.npz') for q in (path,other))
            for v in (a,b):
                v.pop('record')
            n.check(n.signature(a)==n.signature(b),'Resume drift')
            print('PASS CPU resume',method,flush=True)

        # Exercise the actual image worker's opt-in intervention boundary.
        x = torch.randn(60,3,32,32)
        y = torch.tensor(np.r_[np.arange(30)%10, np.repeat(2,30)])
        data = (x,y,x[:20],np.arange(20)%10,np.arange(20)==0)
        mark = dict(matching_strata=np.arange(30)%3,owner=np.arange(60)%30,
                    calibration_positions=np.arange(20))
        mark,widths,groups = n.ownership('cifar10',42,'HOMO',None,mark,4)
        configs = (dict(kind='A1',percent=10,fraction=1.0),
                   dict(kind='A2',percent=10,fraction=1.,source=2,target=7),
                   dict(kind='A3',percent=10,mode='additive',sigma=.01))
        if '--a1-only' in sys.argv:
            configs = configs[:1]
        for config in configs:
            attack = ImageAttack(config,mark['owner'],mark['matching_strata'],y.numpy(),42)
            path = Path(folder)/config['kind']
            def run(dest,limit):
                return n.trajectory(dest,42,data,mark,widths,groups,
                                    dict(method='FedAvg'),limit,attack=attack)
            run(path,1)
            history = run(path,2)
            other = Path(folder)/(config['kind']+'other')
            run(other,2)
            a,b = (n.load(q/'round-002.npz') for q in (path,other))
            for item in (a,b):
                item.pop('record')
            n.check(n.signature(a)==n.signature(b),'Attack resume drift')
            n.check(len(history[1]['clients'])==30,'Missing attacked client diagnostics')
            if config['kind']=='A3':
                n.check(all('submitted_l2' in row for row in history[1]['clients']),
                        'Missing submitted A3 norm')
            else:
                n.check(sum(map(len,attack.positions.values()))>0,'No flipped training rows')
            print('PASS CPU attack resume',config['kind'],flush=True)


if __name__=='__main__':
    main()
