"""Recompute B3 from the verified PC02 B1 and the six compact exports."""
from pathlib import Path
import sys
import numpy as np
import rolex_b3 as b
from night192 import archive,immutable,identity,check,f

if __name__=='__main__':
    check(identity()=='PC02','Wrong host')
    root=Path.home()/'MHFL-results'
    folder=Path.home()/'OneDrive - UWE Bristol'/'MHFL-Transfer'
    out=root/'Rolex-B3-v1-PC02'
    target=out.with_suffix('.zip')
    if target.exists():
        check((out/'complete.json').is_file(),'Missing B3 directory')
        archive(out,target)
    else:
        out.mkdir(exist_ok=True)
        immutable(out/'run.json',dict(b1=b.B1,inputs=b.INPUTS,numpy=np.__version__,
            revision=f.git(Path(__file__).resolve().parent,'rev-parse','HEAD'),
            training_performed=False,reserved_test_accessed=False))
        b.analyse(folder,b.find(root,'Rolex-B1-PC02-20261220-111023-949391.zip',b.B1),out)
        immutable(out/'complete.json',dict(class_rows=720,summary_rows=72,paired_rows=48))
        archive(out,target)
