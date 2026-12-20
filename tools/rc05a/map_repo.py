"""Static, read-only repository mapping. Never import a study or run a launcher."""
import ast
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath as P
import posixpath
import re
import subprocess
import sys
from collections import Counter,defaultdict

ROOT=Path(__file__).resolve().parents[2]
BASE='be1e26898400f7d346a357c4d5efdd6c392362a4'
HERE='tools/rc05a/'
ADDED={HERE+p for p in ['README.md','map_repo.py','test_map.py','files.csv','dependencies.csv']}
LEGACY='experiments/benign/'
IMAGE=('image','a1_','vision','fashion','cifar','resnet','night','pc03','pc01','rolex','kd192','smoke_',
       'unified_resnet','capacity_checks','e510','e511','e52','e55','e56','e58','prepare_e56','frozen_rolex')
def check(value,why):
    if not value:
        raise ValueError(why)

def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args]).decode().strip()

def classify(path):
    p=P(path)
    stem=p.stem.lower().removeprefix('test_').removeprefix('run_')
    if path.endswith('/test_capacity.py'):
        return 'images','test','tests/images'
    if '/snapshots/' in path:
        return 'archive','source snapshot','archive/references'
    if path.startswith('tools/'):
        return 'repository','audit','tools/'+p.parts[1]
    if path.startswith(('scripts/','src/attacks/','tests/test_')) or path.startswith('fashion'):
        return 'legacy','historical reference','archive/references'
    domain='shared'
    if path.startswith(LEGACY):
        domain='images' if stem.startswith(IMAGE) or 'image' in path.lower() or stem=='status_night192' else 'ids'
        if path==LEGACY+'README.md' or stem in {'gpu_meter','torch_device','convergence','homo_clean','severity'}:
            domain='shared'
    elif 'image' in path.lower() or 'cifar' in path.lower():
        domain='images'
    elif '/ids/' in path or '/ids-' in path or stem.startswith(('e60','e6.0d.1-b')):
        domain='ids'
    if '/history/' in path or stem in {'e6.0','e6.0d'}:
        return domain,'provenance','docs/history'
    if path.startswith('configs/') or 'e60v_records/' in path:
        return domain,'configuration',str(p.parent) if path.startswith('configs/') else 'configs/policies/ids'
    if p.suffix in {'.md','.tex'}:
        return domain,'documentation',str(p.parent) if not path.startswith(LEGACY) else 'docs/'+domain
    if path.startswith('launchers/') or p.suffix=='.ps1':
        return domain,'launcher','launchers/windows' if p.suffix=='.ps1' else 'launchers/python'
    if path.startswith('src/mhfl_security/'):
        return domain,'package',str(p.parent)
    if path.startswith(LEGACY):
        if p.name.startswith('test_') or stem.startswith('smoke_'):
            return domain,'test','tests/'+domain
        if p.suffix=='.json':
            return domain,'reference','configs/policies/'+domain
        if domain=='shared':
            return domain,'shared candidate','src/mhfl_security/core'
        if stem in ('image_fl','image_hs','night_maps','tier_server','capacity_checks','resnet_pilot'):
            return domain,'domain candidate','src/mhfl_security/'+domain
        return domain,'study','experiments/'+domain
    return domain,'repository',str(p.parent)

def chart(files,pins):
    names=defaultdict(list)
    for p in sorted(files):
        names[P(p).name].append(p)
    edges=set()
    def put(p,k,t,line):
        if t and t!=p:
            edges.add((p,k,t,line))
    def locate(p,raw,line,kind):
        raw=raw.replace(chr(92),'/').lstrip('/').removeprefix('PSScriptRoot/')
        for x in [posixpath.normpath(posixpath.join(str(P(p).parent),raw)),raw]:
            if x in files:
                put(p,kind,x,line)
                return
        if raw.startswith('./') and raw[2:] in files:
            put(p,kind,raw[2:],line)
            return
        if p.endswith('run_e60j.ps1') and raw in {'averaging.py','heterofl.py','fedrolex.py','mapping.py','backends/numpy.py','core/contracts.py'}:
            put(p,'external','fedagghub/'+raw,line)
            return
        if raw.endswith('/.py'):
            return
        opts=names.get(P(raw).name,[])
        if raw.startswith('github.com/'):
            put(p,'historical-link',raw,line)
            return
        if '/scripts/image_adapter_v1.py' in raw or raw=='image_adapter_v1.py':
            put(p,'external','AI-Security-DataHub/scripts/image_adapter_v1.py',line)
            return
        if raw in ('.py','.ps1'):
            return
        if not opts and HERE not in p and 'tools/rc03b2/snapshots/'+P(raw).name+'.txt' in files:
            put(p,'archived-reference','tools/rc03b2/snapshots/'+P(raw).name+'.txt',line)
            return
        if len(opts)==1:
            put(p,'candidate',opts[0],line)
        else:
            put(p,'ambiguous' if opts else 'unresolved-reference',raw,line)
    def module(p,m,line):
        if m=='scripts' and P(p).name in {'image_fl.py','prepare_e56.py'}:
            put(p,'external','AI-Security-DataHub/scripts',line)
            return
        key=m.replace('.','/')
        roots=[str(P(p).parent),'src','.']
        if m=='pc03_transfer':
            put(p,'historical-import',m,line)
            return
        if p.startswith('tools/rc04cd/') and m=='qualify':
            roots.insert(0,'tools/rc04')
        if p.startswith(('tools/','fashion')):
            roots.append('experiments/benign')
        for base in roots:
            for suffix in ['.py','/__init__.py']:
                target=posixpath.normpath(base+'/'+key+suffix)
                if target in files:
                    put(p,'import',target,line)
                    parent=P(target).parent
                    for folder in [parent,*parent.parents]:
                        init=str(folder/'__init__.py')
                        if init in files and init!=target:
                            put(p,'package',init,line)
                    return
        root=m.split('.')[0]
        kind='stdlib' if root in sys.stdlib_module_names else 'external'
        if root in {'src','mhfl_security'}:
            kind='missing-import'
        put(p,kind,m,line)
    for p,text in files.items():
        suf=P(p).suffix
        if '/snapshots/' in p:
            continue
        if p in pins:
            put('tools/rc02/sources.json','frozen-pin',p,0)
        if suf=='.py':
            for n in ast.walk(ast.parse(text,filename=p)):
                if isinstance(n,ast.Import):
                    for a in n.names:
                        module(p,a.name,n.lineno)
                elif isinstance(n,ast.ImportFrom):
                    if n.level:
                        parent=P(p).parents[n.level-1]
                        for m in ([n.module] if n.module else [a.name for a in n.names]):
                            locate(p,m.replace('.','/')+'.py',n.lineno,'import')
                    else:
                        module(p,n.module,n.lineno)
                elif isinstance(n,ast.Call):
                    fn=ast.unparse(n.func)
                    if fn in ('importlib.import_module','__import__','importlib.util.spec_from_file_location','sys.path.insert','sys.path.append'):
                        put(p,'dynamic-review',fn,n.lineno)
        if p=='tools/rc04cd/test_audit.py':
            put(p,'suite','tools/rc04cd/audit.py',0)
        if p=='tools/rc03c/test_check.py':
            put(p,'suite','tools/rc03c/check.py',0)
        if p=='tools/rc04/test_qualification.py':
            put(p,'suite','tools/rc04/qualify.py',0)
        if p=='tools/rc04/qualify.py':
            for node in ast.walk(ast.parse(text)):
                if isinstance(node,ast.Constant) and isinstance(node.value,str) and node.value.startswith('test_'):
                    target=LEGACY+node.value+'.py'
                    if target in files:
                        put(p,'suite',target,node.lineno)
        if p=='tools/rc03b2/register.json':
            for rec in json.loads(text):
                if rec['scope']=='snapshot':
                    put(p,'snapshot',rec['stored'],0)
        if suf=='.txt' and p.startswith('requirements'):
            for i,s in enumerate(text.splitlines(),1):
                if s.startswith('-r '):
                    locate(p,s[3:],i,'reference')
                elif s and not s.startswith('#'):
                    put(p,'requirement',s,i)
        for i,line in enumerate(text.splitlines(),1):
            if suf=='.ps1':
                for m in re.findall(r'(?<![.\w])test_[a-zA-Z0-9_]+\b(?!\.py)',line if 'unittest' in line else ''):
                    locate(p,m+'.py',i,'launcher')
                for m in re.finditer(r'(?:^|[;\x22\x27])\s*(?:from +([\w.]+) +import |import +([\w., ]+))',line):
                    for word in (m[1] or m[2]).split(','):
                        if word.strip():
                            module(p,word.strip().split()[0],i)
            if suf in ('.md','.py','.ps1','.json','.toml','.tex'):
                if 'run_ton_iot_back door_demo.py' in line:
                    locate(p,'scripts/run_ton_iot_back door_demo.py',i,'reference')
                    line=line.replace('run_ton_iot_back door_demo.py','')
                for dep in re.findall(r'(?<![\w.-])([\w./\\-]+\.(?:py|ps1|md|json|toml|tex|txt))\b',line):
                    if dep.endswith(('.py','.ps1')) or P(dep.replace(chr(92),'/')).name in names:
                        locate(p,dep,i,'reference' if suf!='.ps1' else 'launcher')
            for repo in re.findall(r'github.com/AimDj16/([\w-]+)',line):
                put(p,'repository',repo,i)
            if suf in ('.py','.ps1'):
                for package in re.findall(r'\b[\w.-]+==[0-9]+(?:\.[\w+]+)+',line):
                    put(p,'version-literal',package,i)
                for pin in re.findall(r'\b[a-f0-9]{40}\b',line):
                    put(p,'revision-literal',pin,i)
    return sorted(edges)

def csvtext(rows):
    f=io.StringIO(newline='')
    csv.writer(f,lineterminator='\n').writerows(rows)
    return f.getvalue()

def outputs(files,pins):
    edges=chart(files,pins)
    forward=defaultdict(set)
    reverse=defaultdict(set)
    for p,k,t,i in edges:
        if t in files and k in {'import','package','launcher','reference','candidate','frozen-pin','snapshot','archived-reference','suite'}:
            forward[p].add(t)
            reverse[t].add(p)
    rows=[['path','domain','role','proposed_area','frozen_record','local_links','referenced_by','sha256_lf']]
    for p in sorted(files):
        h=hashlib.sha256(files[p].encode()).hexdigest()
        if p in pins:
            check(h==pins[p],p)
        rows.append([p,*classify(p),'yes' if p in pins else 'no',len(forward[p]),len(reverse[p]),h])
    return csvtext(rows),csvtext([['source','kind','target','line'],*edges]),edges

def read(paths):
    return {p:(ROOT/p).read_bytes().replace(b'\r\n',b'\n').decode('utf-8') for p in sorted(paths)}

def inventory(paths):
    files=read(paths)
    pins=json.loads(files['tools/rc02/sources.json'])['decision_records_sha256_lf']
    check(len(pins)==24 and pins.keys()<=paths,'Frozen records')
    return outputs(files,pins)

def files_at(ref):
    return set(git('ls-tree','-r','--name-only',ref).splitlines())

def guard(base):
    check(git('rev-list','--parents','-1','HEAD').split()[1:]==[base],'Unexpected parent')
    check(not git('status','--porcelain','--untracked-files=all'),'Dirty checkout')
    check(set(git('diff','--name-status',base,'HEAD').splitlines())=={'A\t'+p for p in ADDED},
          'Expected map additions only')
    paths=files_at(base)
    check(len(paths)==355 and len({p.casefold() for p in paths})==355,'Path inventory changed')
    return paths

def impact(paths,edges):
    rev=defaultdict(set)
    for p,k,t,_ in edges:
        if k in ('import','package','launcher','suite') and t in paths:
            rev[t].add(p)
    rows=[['path','direct_count','reachable_count','direct_dependants','all_dependants']]
    for p in sorted(paths):
        seen={p}
        todo=list(rev[p])
        while todo:
            n=todo.pop()
            if n not in seen:
                seen.add(n)
                todo.extend(rev[n])
        seen.remove(p)
        rows.append([p,len(rev[p]),len(seen),' | '.join(sorted(rev[p])),' | '.join(sorted(seen))])
    return csvtext(rows)

def export(out,base=BASE):
    paths=guard(base)
    check(out.parent==(Path.home()/'MHFL-audits').resolve() and
          not out.is_relative_to(ROOT) and not out.exists(),'Expected new audit folder')
    files,links,edges=inventory(paths)
    for f,s in [('files.csv',files),('dependencies.csv',links)]:
        check((ROOT/HERE/f).read_bytes()==s.encode(),f+' differs from published map')
    rows=[['source','kind','target','line']]+[e for e in edges if e[1] in
          {'dynamic-review','ambiguous','candidate','unresolved-reference','missing-import','historical-import'}]
    summary=dict(commit=git('rev-parse','HEAD'),baseline=base,files=len(paths),
                 additions=len(ADDED),total=len(files_at('HEAD')),frozen=24,
                 types=dict(Counter(e[1] for e in edges)),review_rows=len(rows)-1,
                 status='MAP_VERIFIED',move_authorised=False,release_authorised=False)
    out.mkdir(exist_ok=False)
    payload={'files.csv':files,'dependencies.csv':links,'impact.csv':impact(paths,edges),
             'review.csv':csvtext(rows),'summary.json':json.dumps(summary,indent=2)+'\n'}
    sums=[]
    for name,s in payload.items():
        path=out/name
        with path.open('xb') as f:
            f.write(s.encode())
        h=hashlib.sha256(s.encode()).hexdigest()
        check(hashlib.sha256(path.read_bytes()).hexdigest()==h,name)
        sums.append(h+'  '+name)
    guard(base)
    with (out/'SHA256SUMS.txt').open('x',encoding='ascii') as f:
        f.write('\n'.join(sums)+'\n')
    print(payload['summary.json'])

if __name__=='__main__':
    check(len(sys.argv)==2,'Expected one new audit destination')
    export(Path(sys.argv[1]).resolve())
