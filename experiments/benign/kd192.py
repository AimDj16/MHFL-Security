"""Paired clean image KD. The IDS server strategies are imported unchanged."""
import argparse
import copy
from pathlib import Path
import platform
import shutil
import subprocess
import sys

import numpy as np
import torch

import night192_kd as n
from night192_kd import (identity, check, digest, read, f, p, save, write, monitor, replay,
                      prepare, immutable, DATASETS, SEEDS, PINS, verify_partitions,
                      ownership, trajectory, summarise, archive)
from e510_checks import images
from tier_server import aggregate, TorchBackend, TorchS4

JOBS = {'PC03':'FedDF','PC04':'DCFL-S4'}
OLD = {'PC03':'e9908e6a3bfbe43d05ed44d0eb41bf6a8a43b94b17629b0c82373ab446105884',
       'PC04':'260bebc12acf9cf1c97f5ae1801ccfa033a14eee5ca6ebbfcd16eab2b1c5d409'}


def previous(pc,root):
    n.previous(pc,root)
    path = root/f'Images192-v1-{pc}.zip'
    check(digest(path)==OLD[pc]==Path(str(path)+'.sha256').read_text().strip().lower(),
          'Overnight evidence mismatch')
    print('PASS prior archive',path,flush=True)


def server_data(args,d,method):
    a = read(args.out/(d+'-adapter.json'))
    manifest = read(args.out/(d+'-partition.json'))
    roles = manifest['roles']
    total = {'cifar10':45000,'fashion-mnist':54000}[d]
    x,y,ids = f.adapter.read(args.root/'processed'/d/a['version'],'train',total,tuple(a['shape']))
    pos = {k:np.array(roles[k]['positions']) for k in ('client_training','server_kd','server_validation')}
    check(np.array_equal(np.sort(np.concatenate(list(pos.values()))),np.arange(total))
          and len(np.unique(ids))==total and all(np.array_equal(ids[v],roles[k]['source_ids'])
          for k,v in pos.items()),'Server partition drift')
    stats = manifest['normalisation']
    def tensor(role):
        check(len(pos[role])==total//20,'Wrong server pool')
        return torch.tensor(images(f.adapter.transform(x[pos[role]],stats),d,stats),device='cuda')
    kd = tensor('server_kd')
    if method=='FedDF':
        return kd,None,None
    return kd,tensor('server_validation'),torch.tensor(y[pos['server_validation']],device='cuda',dtype=torch.long)


@torch.no_grad()
def calibrate(net,inputs):
    net.train()
    for layer in net.modules():
        if isinstance(layer,torch.nn.BatchNorm2d):
            layer.reset_running_stats()
            layer.momentum = None
    for chunk in inputs.split(256):
        net(chunk)
    return net.eval()


class ImageS4(TorchS4):
    def weighted_mean(self,source,updates):
        return calibrate(super().weighted_mean(source,updates),self.cal)

    def train_candidate(self,student,teacher,classes,seed):
        trace = super().train_candidate(student,teacher,classes,seed)
        calibrate(student,self.cal)
        return trace


class ImageServer:
    def __init__(self,method,seed,kd,val,labels):
        self.method,self.seed,self.kd = method,seed,kd
        self.templates = {w:p.network(seed,kd.device,w)[:-1] for w in (4,8,16)}
        order = np.random.default_rng([seed,6001,817]).permutation(len(kd))[:1024]
        self.cal = kd.index_select(0,torch.as_tensor(order,device=kd.device))
        if method=='FedDF':
            check(val is None and labels is None,'FedDF must not receive validation')
            self.backend = TorchBackend(kd.device)
        else:
            check(method=='DCFL-S4','Unknown method')
            self.backend = ImageS4(kd,val,labels,device=kd.device,buffers='source')
            self.backend.cal = self.cal

    @torch.no_grad()
    def restore(self,state):
        net = copy.deepcopy(self.templates[len(state['0.weight'])])
        f.restore(net,state,1)
        return calibrate(net,self.cal) if self.method=='FedDF' else net.eval()

    def __call__(self,state,groups,rows,ids,r):
        check(list(groups)==[4,8,16] and sorted(rows)==list(range(30)),'Missing tier or client')
        uploads = [(i,None,None,rows[i][0],None) for i in range(30)]
        full,trace = aggregate(self,state,groups,uploads,ids,tuple(map(str,range(10))),
                               self.method,self.backend,self.seed,r,self.kd)
        delivered = {w:{k:full[w][k] for k in state[w]} for w in state}
        return delivered,dict(round=r,method=self.method,calibration=len(self.cal),**trace)


def main():
    raise SystemExit("RC-03B.1 review only. Use the original revision for existing runs.")
    ap = argparse.ArgumentParser()
    for field in ('repo','root','out'):
        ap.add_argument('--'+field,type=Path,required=True)
    args = ap.parse_args()
    pc = identity()
    check(pc in JOBS,'Only PC03 and PC04')
    method = JOBS[pc]
    stage = 'KD192'
    modes = ('HM','HSM')
    here = Path(__file__).resolve().parent
    out = args.out
    target = out.with_suffix('.zip')
    previous(pc,out.parent)
    for repo in (here,args.repo):
        check(not f.git(repo,'status','--porcelain','--untracked-files=no'),'Tracked changes')
    check(f.git(args.repo,'rev-parse','HEAD')==f.DH,'DataHub revision mismatch')
    check(out.name=='ImagesKD192-v1-'+pc,'Output assignment')
    if target.exists():
        check((out/'complete.json').is_file(),'Missing local results')
        archive(out,target)
        return
    check(shutil.disk_usage(out.parent).free>12*1024**3,'Need 12 GiB available for results')
    folder,doc = f.handoff(args.root)
    f.bind(args.repo)
    f.c7.base.configure(True)
    check(torch.cuda.device_count()==1,'Expected one GPU')
    proof = here/'pc01_e58_reference.json'
    ref = read(proof)
    check(ref['archive']==replay.PIN58,'Wrong replay reference')
    runtime = dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
        cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),fedagghub=f.fedagghub.__version__,
        gpu=torch.cuda.get_device_name(),datahub=f.DH,handoff=f.LOCK)
    for k,v in runtime.items():
        check(('0.1.0.dev9' if k=='fedagghub' else ref['runtime'][k])==v,'Runtime mismatch '+k)
    env = dict(runtime,host=platform.node(),workstation=pc,stage=stage,modes=list(modes),
        method=method,alpha=dict(HM=None,HSM=.1),server_bn='kd1024-b256',clients=30,full_participation=True,
        split_seed=6001,split=[90,5,5],seeds=list(SEEDS),datasets=list(DATASETS),
        targets=[4,8,16],batch=64,epochs=2,rounds=192,lanes=1,logits_interval=16,
        commit=f.git(here,'rev-parse','HEAD'),reference_sha256=digest(proof),
        driver=subprocess.check_output(['nvidia-smi','--query-gpu=driver_version','--format=csv,noheader'],text=True).strip(),
        fed_commit='2a8bec72d33fe835b2f3c56e4e175a8232dd6927',reserved_test_accessed=False,
        partition_sha256=PINS,architecture='ResNet-20 Option A',lr='cosine192',command=sys.argv[1:])
    out.mkdir(exist_ok=True)
    immutable(out/'run.json',env)
    print('Assignment',env,flush=True)
    prepared = {d:prepare(args,folder,doc,d,None) for d in DATASETS}
    immutable(out/'partitions.json',verify_partitions(out))
    for d,(cpu,marks) in prepared.items():
        immutable(out/(d+'-development.json'),dict(labels=cpu[3],flags=cpu[4]))
        for seed in SEEDS:
            mark,_,_ = ownership(d,seed,'HSM',cpu[1],marks[seed],0)
            print('PASS ownership',d,seed,mark['allocation'],flush=True)
    print('PASS both PC01 partitions. Starting qualification only.',flush=True)
    immutable(out/'replay.json',replay.qualify(args,folder,doc,ref,env))
    torch.cuda.empty_cache()
    print('PASS qualification. Starting',pc,stage,modes,method,flush=True)
    summary,metrics,classes = [],[],[]
    cases = []
    for d in DATASETS:
        cpu,marks = prepared.pop(d)
        pools = server_data(args,d,method)
        data = tuple(torch.tensor(a,device='cuda') for a in cpu[:3])+cpu[3:]
        for seed in SEEDS:
            server = ImageServer(method,seed,*pools)
            for mode in modes:
                w = 0
                mark,widths,groups = ownership(d,seed,mode,cpu[1],marks[seed],w)
                name = f'{d}-{seed}-{mode}-{method}-'+(f'w{w}' if w else 'mixed')
                case = out/name
                if (case/'round-192.npz').exists():
                    history = trajectory(case,seed,data,mark,widths,groups,env,server=server)
                else:
                    with monitor(case,'training',save):
                        history = trajectory(case,seed,data,mark,widths,groups,env,server=server)
                check(all(bool(row['server']) for row in history[1:]),'Missing server decisions')
                immutable(case/'server.json',[row['server'] for row in history[1:]])
                summarise(case,history,cpu[3],cpu[4],groups,
                          dict(dataset=d,seed=seed,mode=mode,method=method),summary,metrics,classes)
                cases.append(name)
                print('VERIFIED',len(cases),'/',len(modes)*4,name,flush=True)
                del history
                torch.cuda.empty_cache()
        del cpu,data,server,pools
    check(len(cases)==4*len(modes) and len(list(out.glob('*/round-*.npz')))==193*len(cases),
          'Incomplete matrix')
    for key,rows in [('summary',summary),('metrics',metrics),('per_class',classes)]:
        write(out/(key+'.csv'),rows)
    immutable(out/'complete.json',dict(cases=cases,rounds=192,checkpoints=len(cases)*193,
              delivered_histories=len(summary)//2,logit_snapshots=len(summary)//2*13))
    previous(pc,out.parent)
    archive(out,target)


if __name__=='__main__':
    main()
