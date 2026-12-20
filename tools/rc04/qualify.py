"""PC02 clean CPU qualification. Uses only synthetic fixtures and tracked sources."""
import hashlib
import importlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BENIGN = ROOT/'experiments/benign'
PARENT = 'aee1fde8e8dbf01f821a54ceebcbc7552303ea92'
HUB = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
FED = {'8':'6e49f2cc529520fed37ecca4af634550af3148ca',
       '9':'2a8bec72d33fe835b2f3c56e4e175a8232dd6927'}
# Module -> domain, FedAggHub revision family, expected CPU count.
PLAN = {
    'test_clean_matrix':('ids','8',1),
    'test_ids_matrix':('ids','8',2),
    'test_e60k':('ids','8',8),
    'test_e60p':('ids','8',6),
    'test_e60j':('ids','9',6),
    'test_tier_matrix':('ids','9',2),
    'test_image_e60a':('images','8',4),
    'test_image_e60b':('images','8',4),
    'test_capacity':('images','8',6),
    'test_resnet_pilot':('images','8',3),
    'test_night192':('images','8',6),
    'test_rolex_cycle':('images','8',1),
    'test_kd192':('images','9',2),
}
EXCLUDE = {'test_e60k.Tests.test_cuda_resume_replay',
           'test_e60j.Audit.test_cuda_case','test_capacity.Capacity.test_real_weights'}

def require(ok, why):
    if not ok:
        raise RuntimeError(why)

def git(folder,*args):
    return subprocess.check_output(['git','-C',str(folder),*args],text=True).strip()

def integrity():
    require(git(ROOT,'rev-list','--parents','-1','HEAD').split()[1:]==[PARENT],'Wrong parent')
    require(not git(ROOT,'status','--porcelain'),'Dirty checkout')
    require(set(git(ROOT,'diff','--name-status',PARENT,'HEAD').splitlines())==
            {'A\ttools/rc04/'+n for n in ('README.md','qualify.py','test_qualification.py')},
            'Expected qualification additions only')
    pins=json.loads((ROOT/'tools/rc02/sources.json').read_bytes())['decision_records_sha256_lf']
    require(len(pins)==24,'Policy count')
    for name,sha in pins.items():
        require(hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==sha,name)
    print('PASS | additions only | 24 decision records | clean checkout',flush=True)

def flatten(suite):
    for item in suite:
        if isinstance(item,unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item

def select(name):
    module=importlib.import_module(name)
    require(Path(module.__file__).resolve()==BENIGN/(name+'.py'),'Unexpected test module')
    cases=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(module)))
    expected={x for x in EXCLUDE if x.startswith(name+'.')}
    require(expected.issubset({t.id() for t in cases}),name+' exclusions changed')
    selected=[t for t in cases if t.id() not in expected]
    require(len(selected)==len({t.id() for t in selected})==PLAN[name][2],name+' test inventory')
    return unittest.TestSuite(selected)

def worker(work,version,name):
    deps=work/version
    sys.path[:0]=[str(deps),str(ROOT/'src'),str(BENIGN)]
    import numpy
    import torch
    import fedagghub
    import threadpoolctl
    import mhfl_security.core.provenance as provenance
    import mhfl_security.studies.ids
    import mhfl_security.studies.images
    require(Path(provenance.__file__).resolve().is_relative_to(ROOT/'src'),'Package shadowing')
    for module,expected in [(fedagghub,'0.1.0.dev'+version),(threadpoolctl,'3.6.0')]:
        require(Path(module.__file__).resolve().is_relative_to(deps) and
                module.__version__==expected,'Dependency mismatch '+module.__name__)
    require(os.environ.get('CUDA_VISIBLE_DEVICES')=='-1' and not torch.cuda.is_available(),
            'CPU isolation failed')
    if name=='probe':
        import image_fl
        image_fl.bind(work/'hub')
        for key,(_,v,_) in PLAN.items():
            if v==version:
                select(key)
        print('RC-04A PASS',platform.python_version(),numpy.__version__,torch.__version__,
              fedagghub.__version__,fedagghub.__file__,flush=True)
        return
    require(PLAN[name][1]==version,'Incorrect runtime')
    suite=select(name)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    require(result.wasSuccessful() and result.testsRun==PLAN[name][2] and
            not result.skipped and not result.expectedFailures,'Incomplete CPU suite '+name)
    if torch.cuda.is_initialized():
        raise RuntimeError('Unexpected CUDA initialisation')
    (work/(name+'.json')).write_text(json.dumps(dict(module=name,domain=PLAN[name][0],
        tests=result.testsRun,torch=str(torch.__version__),numpy=numpy.__version__,
        fedagghub=fedagghub.__version__)),encoding='utf8')

def run(out):
    require(platform.node().upper()=='STU-CZC623738D','Expected PC02')
    require(out.parent==(Path.home()/'MHFL-audits').resolve(),'Use the audit directory')
    out.mkdir(exist_ok=False)
    integrity()
    env=os.environ.copy()
    for key in ('PYTHONPATH','PYTHONHOME','E511_REFERENCE','E58_HUB','PIP_TARGET','PIP_USER'):
        env.pop(key,None)
    env.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
               OPENBLAS_NUM_THREADS='1',PYTHONNOUSERSITE='1')
    python=[sys.executable,'-I','-B']
    rows=[]
    try:
        with tempfile.TemporaryDirectory(prefix='rc04-') as tmp:
            work=Path(tmp).resolve()
            hub=work/'hub'
            env.update(E58_HUB=str(hub),TEMP=str(work),TMP=str(work),TMPDIR=str(work))
            def call(*args):
                subprocess.run(list(map(str,args)),check=True,env=env,cwd=work)
            call('git','clone','--no-checkout','https://github.com/AimDj16/AI-Security-DataHub.git',hub)
            call('git','-C',hub,'checkout','--detach',HUB)
            require(git(hub,'rev-parse','HEAD')==HUB and not git(hub,'status','--porcelain'),'DataHub pin')
            for v,pin in FED.items():
                call(*python,'-m','pip','--isolated','install','--no-deps','--target',work/v,
                     'git+https://github.com/AimDj16/FedAggHub.git@'+pin,'threadpoolctl==3.6.0')
                call(*python,__file__,'worker',work,v,'probe')
            for name,(domain,v,count) in PLAN.items():
                print('RC-04B',domain,name,'dev'+v,flush=True)
                call(*python,__file__,'worker',work,v,name)
                rows.append(json.loads((work/(name+'.json')).read_bytes()))
            require(not git(hub,'status','--porcelain'),'DataHub checkout changed')
    finally:
        integrity()
    require(len(rows)==len(PLAN) and sum(x['tests'] for x in rows)==51,'Incomplete report')
    report=dict(commit=git(ROOT,'rev-parse','HEAD'),host=platform.node(),python=platform.python_version(),
                datahub=HUB,fedagghub=FED,results=rows,excluded=sorted(EXCLUDE),
                scope='clean CPU synthetic only',release_authorised=False)
    path=out/'qualification.json'
    with path.open('x',encoding='utf8') as f:
        json.dump(report,f,indent=2)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    with (out/'qualification.sha256').open('x',encoding='ascii') as f:
        f.write(digest+'\n')
    print('PASS RC-04A/B | 25 IDS | 26 image | CPU only | no release',path,digest)

if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[1]=='worker':
        worker(Path(sys.argv[2]),*sys.argv[3:])
    else:
        require(len(sys.argv)==2,'Expected a new audit directory')
        run(Path(sys.argv[1]).resolve())
