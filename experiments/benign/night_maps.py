"""Option A residual-aware coordinate maps for the image matrix."""
from dataclasses import replace
import numpy as np
from fedagghub.heterofl import HeteroFL, Layer
from fedagghub.fedrolex import FedRolex
from fedagghub.mapping import ClientMap, FieldMap, MappedPlan
import resnet_pilot as p
from resnet_pilot import f, check

WIDTHS = (4, 8, 16)
COUNTS = {4:17326, 8:68050, 16:269722}
SHARED = ('FedRolex','HeteroFL')


def conv(key,bn):
    return Layer(key+'.weight',(bn+'.weight',bn+'.bias'))


LAYERS = (conv('0','1'),) + tuple(
    conv(f'{i}.branch.{j}',f'{i}.branch.{j+1}')
    for i in range(3,12) for j in (0,3)
) + (Layer('14.weight',('14.bias',)),)


def axes(width,phase):
    """At a transition local [a, zeros] must embed into global [A, zeros]."""
    check(width in WIDTHS and phase>=0,'Invalid width or phase')
    def select(n):
        return tuple((phase+i)%n for i in range(n*width//16))
    fields = {}
    def add(layer,out,inp):
        fields[layer.weight] = (out,inp)+((tuple(range(3)),)*2 if layer!=LAYERS[-1] else ())
        for v in layer.vectors:
            fields[v] = (out,)
    current = select(16)
    add(LAYERS[0],current,(0,1,2))
    for block in range(9):
        n = 16 << (block//3)
        inner = select(n)
        add(LAYERS[1+block*2],inner,current)
        if block in (3,6):
            current = current + tuple(n//2+i for i in select(n//2))
        add(LAYERS[2+block*2],current,inner)
    add(LAYERS[-1],tuple(range(10)),current)
    return fields


def dispatch(parent,widths,method,r):
    if method not in SHARED:
        return parent,None
    state = parent[16]
    spec = f.ModelSpec('resnet20','resnet20',r,tuple(f.BACKEND.describe(state)))
    source = f.ModelState(spec,state)
    plan = f.RoundPlan(str(r),r,f.ArchitectureRelation.STRUCTURALLY_RELATED,
                       tuple(f.Assignment(str(i),spec) for i in range(len(widths))))
    rates = {str(i):w/16 for i,w in enumerate(widths)}
    op = (FedRolex.prepare(plan,LAYERS,rates,convention='paper')
          if method=='FedRolex' else HeteroFL.prepare(plan,LAYERS,rates))
    phase = r%64 if method=='FedRolex' else 0
    maps = {w:tuple(FieldMap(k,v) for k,v in axes(w,phase).items()) for w in WIDTHS}
    clients = tuple(ClientMap(str(i),maps[w]) for i,w in enumerate(widths))
    op = replace(op,mapped=MappedPlan(plan,clients))
    bases = {w:op.extract(source,str(widths.index(w)),backend=f.BACKEND) for w in WIDTHS}
    def merge(rows,sizes):
        items = [f.Contribution(str(r),r,a,int(sizes[i]),rows[i][0])
                 for i,a in enumerate(plan.assignments)]
        result = op.aggregate(source,items,backend=f.BACKEND).result
        check(result.total_samples==sum(sizes),'Wrong aggregation denominator')
        return {16:result.models[0].state}
    return bases,merge


def combine(parent,groups,rows,sizes,merge,r):
    check(sorted(rows)==list(range(len(sizes))),'Missing client')
    if merge:
        return merge(rows,sizes)
    return {w:p.aggregate(parent[w],{j:rows[i] for j,i in enumerate(ids)},
                          [sizes[i] for i in ids],r) for w,ids in groups.items()}


def coverage(method):
    reports = {}
    for w in WIDTHS:
        hits = {}
        for t in range(64 if method=='FedRolex' else 1):
            for k,v in axes(w,t).items():
                shape = tuple(map(len,axes_full[k]))
                if k not in hits:
                    hits[k] = np.zeros(shape[:2],np.int32)
                hits[k][np.ix_(*v[:2])] += 3 if method=='FedRolex' else 192
        reports[w] = {k:dict(min=int(a.min()),max=int(a.max()),
                      covered=int(np.count_nonzero(a)),pairs=a.size) for k,a in hits.items()}
    return reports


axes_full = axes(16,0)
