"""Check the clean reconciliation without importing any experiment."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = '497f66ff247feaaa18f290c6cffbd6358b0deada'
SOURCE = '0e8580fb362aea7f09158fa57f2c53adf65f90f6'
P = 'experiments/benign/'
BLOBS = {
    "IMAGES_KD192.md": "21283fc15b902e31e33cc5d462bd44100deb46e6",
    "kd192.py": "2d749e867763696e24e980f80299b132ba9d6ca8",
    "night192.py": "6ea7720873245a8a7b5aed62be40301d8ff99f23",
    "rolex_phase.py": "94c14221e43e58b744fa9661737eac528d9bb913",
    "run_kd192.ps1": "e4008276fc1560e3c2af7fae6ebdb64bbf1c296d",
    "smoke_kd192.py": "cfbf823d2168a168a4e7003100b55ef6cb871e37",
    "test_kd192.py": "229fdee0340755d52c34836ea88bef09f81396cb",
    "test_rolex_cycle.py": "4494e0479ca0acff4fe621d2f05d04bfc4cfbce5"
}

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def check(base):
    require(not git('status','--porcelain'), 'Dirty checkout')
    files = {P + ('night192_kd.py' if n=='night192.py' else n) for n in BLOBS}
    files.update('tools/rc03b1/'+n for n in ('README.md','check.py','run_pc02.ps1'))
    require(set(git('diff','--name-status',base,'HEAD').splitlines()) ==
            {'A\t'+p for p in files}, 'Unexpected change to tree')
    pins = json.loads((ROOT/'tools/rc02/sources.json').read_text())['decision_records_sha256_lf']
    require(len(pins)==24, 'Decision inventory')
    for path, sha in pins.items():
        require(hashlib.sha256((ROOT/path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,path)
    for name, sha in BLOBS.items():
        dest = 'night192_kd.py' if name=='night192.py' else name
        data = (ROOT/P/dest).read_bytes()
        if dest.endswith('.py'):
            ast.parse(data)
        if name in ('kd192.py','smoke_kd192.py'):
            require(data.count(b'night192_kd')==(2 if name=='kd192.py' else 1),name)
            data = data.replace(b'night192_kd',b'night192')
        if name=='kd192.py':
            guard = b'    raise SystemExit("RC-03B.1 review only. Use the original revision for existing runs.")\n'
            require(b'def main():\n'+guard in data,name)
            data = data.replace(guard,b'')
        if name=='run_kd192.ps1':
            lines = data.splitlines(True)
            require(lines[2].startswith(b'throw "RC-03B.1'),name)
            data = b''.join(lines[:2]+lines[3:])
        if name=='IMAGES_KD192.md':
            data = data.split(b'\n',2)[2]
        require(hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()==sha,name)
    print('PASS | additions only | 24 decisions | 8 KD source blobs reconciled')

if __name__=='__main__':
    require(git('rev-parse','HEAD^')==BASE,'Unexpected parent')
    check(BASE)
