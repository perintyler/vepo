from source import *
from guards import apply,compose,Plan
from git_replay import Index
from ancestral import first_path,arcs
from conditional import frontier
from depthroute import frontier as unit
from progress import _bits
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
m={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
def cost(p,x,y):
    depth=p.count(b'/')+1
    return 2+(depth if y is None else 0) if x else 1+2*depth
weights={e:sum(cost(*x) for x in edits) for e,edits in scripts.items()}
fp=first_path(base)
key=0
for e in arcs(fp):key|=m[e]
unit_points=unit(base,m,key)[0]
print(TIP,flush=True)
from opspan import Label
def control(z):
    times={}
    total=span=0
    mask=0
    for e in arcs(z.path):
        mask|=m[e]
        total+=weights[e]
        end=max((times.get(i,0) for i in _bits(m[e])),default=0)+weights[e]
        span=max(span,end)
        for i in _bits(m[e]):times[i]=end
    assert mask==key
    return Label(0,total,span,{},z.path)
controls=[control(z) for z in unit_points]
f=[]
for trim in (False,True):
    try:
        f,stats=frontier(base,m,weights,key,trim=trim,incumbents=controls)
    except OverflowError as err:
        print(trim,'capped',err,flush=True)
        continue
    print(trim,len(f),stats,[(s.work,s.span) for s in f],flush=True)
    if not trim:raw=[(s.work,s.span) for s in f]
    elif 'raw' in globals():assert raw==[(s.work,s.span) for s in f]
def replay(path):
    index=Index()
    times={}
    total=span=0
    plan=Plan()
    for e in arcs(path):
        before=sum(index.work.values())
        index.serial(scripts[e])
        v=sum(index.work.values())-before
        assert weights[e]==v
        start=max((times.get(p,0) for p,x,y in scripts[e]),default=0)
        for p,x,y in scripts[e]:times[p]=start+v
        span=max(span,start+v)
        total+=len(scripts[e])
        plan=compose(plan,job(*e))
        assert plan is not None
    assert index.files==target
    print(len(path),total,sum(index.work.values()),span,dict(index.work),flush=True)
    return plan,sum(index.work.values()),span
reference=replay(fp)[0]
for p in unit_points:
    assert replay(p.path)[0]==reference
for i,z in enumerate(f[:12]):
    assert replay(z.path)==(reference,z.work,z.span)
    print("path",i,z.path)
fused=Index()
assert fused.execute(reference) and fused.files==target
print("fused",sum(fused.work.values()),dict(fused.work))
