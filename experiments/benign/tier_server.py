"""Clean E6.0D.3B source-disjoint server adapters for the W profile."""
from dataclasses import asdict
import hashlib
import numpy as np
import torch
from fedagghub.averaging import ClusterFedAvg
from fedagghub.backends.torch import TorchBackend
from fedagghub.backends.dcfl_torch import TorchS4
from fedagghub.core import (ArchitectureRelation,Assignment,Contribution,ModelSpec,
                            ModelState,RoundPlan,run_round)
from fedagghub.dcfl import S4,verify_report
from fedagghub.feddf import FedDF,Distillation
from homo_clean import check,measure
from torch_device import arrays

ORDER=("small","medium","large")
METHODS=("ClusterFedAvg","FedDF","DCFL-S4")
ABLATION="DCFL-S4-F1"


class ClusterBackend(TorchBackend):
    # Same weighted parameter reduction as S4 without any server examples.
    weighted_mean=TorchS4.weighted_mean


def server(method,device,kd=None,val=None,labels=None):
    if method=="ClusterFedAvg":
        return ClusterBackend(device)
    if method=="FedDF":
        return TorchBackend(device)
    check(method in ("DCFL-S4",ABLATION),"Unknown method")
    return TorchS4(kd,val,labels,device=device)


def groups_for(widths):
    groups={w:[i for i,v in enumerate(widths) if v==w] for w in sorted(set(widths))}
    check(list(map(len,groups.values()))==[10,10,10],"Expected three tiers of ten")
    return groups


def aggregate(model,states,groups,rows,ids,names,method,backend,seed,r,kd=None):
    keys=dict(zip(groups,ORDER,strict=True))
    models={}
    assignment={}
    for w,key in keys.items():
        net=model.restore(states[w])
        spec=ModelSpec(key,str(w),r-1,tuple(backend.describe(net)))
        models[key]=ModelState(spec,net)
        for i in groups[w]:
            assignment[i]=Assignment(f"{i:02}",spec)
    plan=RoundPlan(str(r),r,ArchitectureRelation.ARBITRARY,tuple(assignment[i] for i in range(30)))
    check([row[0] for row in rows]==list(range(30)),"Missing or reordered upload")
    uploads=[Contribution(str(r),r,assignment[i],len(ids[i]),model.restore(local))
             for i,_,_,local,_ in rows]
    counts={keys[w]:sum(len(ids[i]) for i in members) for w,members in groups.items()}
    classes=dict.fromkeys(ORDER,tuple(names))
    evidence=dict(samples=counts)
    if method in ("DCFL-S4",ABLATION):
        metric="accuracy" if method=="DCFL-S4" else "macro_f1"
        strategy=S4(backend,order=ORDER,class_orders=classes,seed=seed,metric=metric)
        result,report=strategy.run(plan,models,uploads)
        verify_report(report,order=ORDER,samples=counts,metric=metric)
        evidence["decision"]=asdict(report)
    else:
        if method=="FedDF":
            order=np.random.default_rng([seed,r,603]).permutation(len(kd))
            batches=kd.index_select(0,torch.as_tensor(order,device=kd.device)).split(256)
            config=Distillation()
            strategy=FedDF(backend,batches,class_orders=classes,config=config)
            evidence.update(teachers=30,teacher_weight=1/30,steps=len(batches),
                            config=asdict(config),order_hash=hashlib.sha256(order.astype("<i8").tobytes()).hexdigest())
        else:
            check(method=="ClusterFedAvg","Method")
            strategy=ClusterFedAvg(backend)
        result=run_round(plan,models,uploads,backend=backend,strategy=strategy)
    check(result.total_samples==sum(counts.values()) and not result.inactive_model_ids
          and all(v.spec.version==r for v in result.models),"Server accounting")
    delivered={v.spec.model_id:arrays(v.state) for v in result.models}
    check(all(np.isfinite(a).all() for s in delivered.values() for a in s.values()),"Nonfinite state")
    return {w:delivered[key] for w,key in keys.items()},evidence


def evaluate(model,states):
    y=torch.as_tensor(model.labels,device=model.device)
    tiers={key:measure(model.restore(states[w]),model.dev,y,model.k)
           for w,key in zip(sorted(states),ORDER,strict=True)}
    metrics={k:float(np.mean([row[k] for row in tiers.values()]))
             for k in ("macro_f1","accuracy","loss","weighted_f1")}
    return dict(**metrics,tiers=tiers,worst_tier_f1=min(v["macro_f1"] for v in tiers.values()))
