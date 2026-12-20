"""Optional CPU restart test using synthetic inputs and the pinned DataHub."""
import os
import tempfile
from pathlib import Path

import numpy as np
import torch

import night192_kd as n
from kd192 import ImageServer


def main():
    n.f.bind(Path(os.environ['E58_HUB']))
    n.f.c7.base.configure(False)
    torch.manual_seed(42)
    with tempfile.TemporaryDirectory() as folder:
        for method,w in [('DCFL-S4',0),('FedDF',0)]:
            x = torch.randn(60,3,32,32)
            data = (x,torch.arange(60)%10,x[:20],np.arange(20)%10,np.arange(20)==0)
            mark = dict(matching_strata=np.arange(30)%3,owner=np.arange(60)%30,
                        calibration_positions=np.arange(20))
            mark,widths,groups = n.ownership('cifar10',42,'HM' if not w else 'HOMO',None,mark,w)
            path = Path(folder)/method
            kd,val = torch.randn(2,16,3,32,32)
            def run(dest,r):
                server = ImageServer(method,42,kd,*((val,torch.arange(16)%10) if method=='DCFL-S4' else (None,None)))
                return n.trajectory(dest,42,data,mark,widths,groups,dict(method=method),r,server=server)
            run(path,1)
            run(path,2)
            other = Path(folder)/(method+'other')
            run(other,2)
            a,b = (n.load(q/'round-002.npz') for q in (path,other))
            for v in (a,b):
                v.pop('record')
            n.check(n.signature(a)==n.signature(b),'Resume drift')
            print('PASS CPU resume',method,flush=True)


if __name__=='__main__':
    main()
