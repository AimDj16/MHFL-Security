"""Read-only reconciliation and synthetic partition checks."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = '86265a092e860fd84d8a7c60319d13bce70be036'
PIN = '1d49d83e1f8116d3a9eef36311ca88c229ac0dc892a858f2632955a26c0100e7'
LINK = b'https://github.com/AimDj16/MHFL-Security/blob/2995f30340f1d721cd42dfb7859f2675d5857c8e/experiments/benign/audit_s4.py'

def require(ok, why):
    if not ok:
        raise ValueError(why)

def git(*args):
    return subprocess.check_output(['git', *args],cwd=ROOT).decode().strip()

def verify(parent):
    require(not git('status','--porcelain'),'Dirty clone')
    raw=(HERE/'register.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest()==PIN,'Register drift')
    rows=json.loads(raw)
    source=json.loads((ROOT/'tools/rc02/sources.json').read_bytes())
    pins=source['decision_records_sha256_lf']
    require(len(pins)==24,'Policy count')
    for p,h in pins.items():
        require(hashlib.sha256((ROOT/p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,p)
    refs={x['tip']:x for x in source['refs']}
    incoming=[r for r in rows if r['scope']!='RC-03B.1']
    require(len({r['path'] for r in incoming})==33 and len(incoming)==36,'Coverage')
    expected={r['stored'] for r in incoming}
    expected.update('tools/rc03b2/'+n for n in ('check.py','register.json','README.md'))
    expected.update('docs/methodology/'+n for n in ('E6.0.md','E6.0D.md','history/8a500448/E6.0.md'))
    require(set(git('diff','--name-status',parent,'HEAD').splitlines())==
            {'A\t'+p for p in expected},'Unexpected diff')
    for r in rows:
        for tip in r['sources']:
            require(['added',r['path']] in refs[tip]['changes'],tip)
        data=(ROOT/r['stored']).read_bytes()
        if r['scope']=='RC-03B.1':
            continue  # protected by parent diff
        if r['path'].endswith('AG6-S4.md'):
            require(LINK in data,'Missing historical audit link')
            data=data.replace(LINK,b'../../experiments/benign/audit_s4.py')
        require(hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()==r['blob'],r['stored'])
        if r['path'].endswith('.py'):
            tree=ast.parse(data)
            if r['path'].endswith('/frozen_rolex.py'):
                main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
                require(any(a.arg=='pc04_on_pc02' for a in main.args.kwonlyargs)==
                        r['blob'].startswith('98043e4'),'Central worker pairing')
    launcher=(ROOT/'experiments/benign/run_night192.ps1').read_text(encoding='utf8')
    require('28ea058f63b38eeec4f23b6da2e375a66ea7e252' in launcher,'Transfer pin')
    print('PASS | 33 additional paths | 36 source versions | 40 required paths covered | 24 decisions',flush=True)

def synthetic():
    with tempfile.TemporaryDirectory(prefix='RC03B2-') as tmp:
        for name in ('e60d1','e60b_split','e60b2','review_b2','test_e60d1','test_e60b_split','test_review_b2'):
            (Path(tmp)/(name+'.py')).write_bytes((HERE/'snapshots'/(name+'.py.txt')).read_bytes())
        subprocess.run([sys.executable,'-B','-m','unittest','-v','test_e60d1','test_e60b_split','test_review_b2'],cwd=tmp,check=True)

if __name__=='__main__':
    require(git('rev-parse','HEAD^')==BASE,'Wrong parent')
    verify(BASE)
    try:
        synthetic()
    finally:
        verify(BASE)
    print('PASS RC-03B.2 | no migration or release')
