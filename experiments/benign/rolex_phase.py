"""Read-only 64-phase diagnostic on compact Images192 evidence."""
import argparse
import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np


def residual(x):
    t = np.arange(64)
    return x-np.polyval(np.polyfit(t,x,1),t)


def audit(path):
    with ZipFile(path) as z:
        run = json.loads(z.read('run.json'))
        verification = json.loads(z.read('verification.json'))
        if (verification['status']!='PASS' or verification['pc']!=run['workstation']
                or run['rounds']!=192 or z.testzip() is not None):
            raise ValueError(path)
        def read(name):
            return csv.DictReader(io.StringIO(z.read(name+'.csv').decode('utf-8-sig')))
        def key(row):
            return row['dataset'],int(row['seed']),int(row['width'])
        series,missing = {},{}
        for row in read('metrics'):
            if row['scope']=='primary':
                s = series.setdefault(key(row),{})
                r = int(row['round'])
                if r in s:
                    raise ValueError('Duplicate round')
                s[r] = 100*float(row['macro_f1'])
        for row in read('per_class'):
            if row['scope']=='primary' and int(row['tp'])+int(row['fp'])==0:
                missing.setdefault(key(row),set()).add(int(row['round']))
        for k,s in sorted(series.items()):
            if set(s)!=set(range(193)):
                raise ValueError('Incomplete series')
            x = np.array([s[r] for r in range(1,193)])
            a,b = map(residual,(x[64:128],x[128:]))
            rho = np.corrcoef(a,b)[0,1]
            yield dict(dataset=k[0],mode=run['mode'],method=run['method'],width=k[2],seed=k[1],
                       mean32=x[-32:].mean(),mean64=x[-64:].mean(),sd64=x[-64:].std(),
                       min64=x[-64:].min(),max64=x[-64:].max(),phase_corr=rho,
                       missing32=len(missing.get(k,set()) & set(range(161,193))),
                       missing64=len(missing.get(k,set()) & set(range(129,193))))


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    args = ap.parse_args()
    rows = [row for i in (2,4,5,6,7,8) for path in args.folder.glob(f'PC0{i}-*.zip') for row in audit(path)]
    if len(rows)!=72 or len({tuple(list(v.values())[:5]) for v in rows})!=72:
        raise ValueError('Expected 72 unique paired histories')
    import sys
    writer = csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
