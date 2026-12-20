"""Verify the RC-03C source reconciliation. No study imports or result access."""
from pathlib import Path
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'e88f85ff9089dce3bf57874452d49a57327b7c04'
PIN = 'c0856be16759f8ee044fe29f6f28944db9dc249774bb08670188e953928a9886'

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def verify(rows, source, base_paths, resolve):
    expected = {(ref['tip'],ref['common'],p) for ref in source['refs']
                for status,p in ref.get('changes',[]) if p in base_paths}
    require(len(rows)==len(expected)==10 and len({r['path'] for r in rows})==10,
            'Wrong coverage or duplicate path')
    require({(r['tip'],r['common'],r['path']) for r in rows}==expected,'Inventory mismatch')
    split = []
    for r in rows:
        path=r['path']
        for key,ref in [('common',r['common']),('tip',r['tip']),('parent',PARENT)]:
            require(resolve(ref,path)==r[key+'_blob'],key+' drift '+path)
        require(r['tip_blob'] not in (r['common_blob'],r['parent_blob']),path)
        if r['parent_blob']==r['common_blob']:
            require(r['action']=='retain_historical_revision',path)
        else:
            split.append(path)
            require(r['action']=='retain_both_workers' and
                    resolve(PARENT,'experiments/benign/night192_kd.py')==r['tip_blob'],path)
    require(split==['experiments/benign/night192.py'],'Worker split')

def main():
    require(git('rev-list','--parents','-1','HEAD').split()[1:]==[PARENT],'Incorrect parent')
    require(not git('status','--porcelain'),'Dirty checkout')
    require(set(git('diff','--name-status',PARENT,'HEAD').splitlines())==
            {'A\ttools/rc03c/'+p for p in ('README.md','check.py','register.json','test_check.py')},
            'Unexpected source changes')
    register=(HERE/'register.json').read_bytes()
    require(hashlib.sha256(register).hexdigest()==PIN,'Register changed')
    source=json.loads((ROOT/'tools/rc02/sources.json').read_bytes())
    paths=set(git('ls-tree','-r','--name-only',source['baseline_commit']).splitlines())
    require(len(paths)==source['baseline_files']==281,'Baseline changed')
    verify(json.loads(register),source,paths,lambda ref,p:git('rev-parse','--verify',ref+':'+p))
    pins=source['decision_records_sha256_lf']
    require(len(pins)==24,'Incorrect number of frozen decisions')
    for p,h in pins.items():
        require(hashlib.sha256((ROOT/p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,p)
    require(not git('status','--porcelain'),'Checkout changed')
    print('PASS RC-03C | 10 paths | 9 historical | 1 dual worker | 24 decisions | additions only')

if __name__=='__main__':
    main()
