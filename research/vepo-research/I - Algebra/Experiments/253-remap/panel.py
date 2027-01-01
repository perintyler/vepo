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
controls=[p.path for p in unit_points]
from remap import compile_routes
from cutcurve import check
from routecover import covers,minimum
from synclabel import synthesize
from ast import literal_eval
from pathlib import Path
points=[literal_eval(line.split(' ',2)[2]) for line in (Path(__file__).parent.parent/'248-conditional'/'panel.txt').read_text().splitlines() if line.startswith('path ')]
assert len(points)==11
def replay(path):
    times={}
    index=Index()
    span=0
    seen=0
    for e in arcs(path):
        seen|=m[e]
        before=sum(index.work.values())
        index.serial(scripts[e])
        delta=sum(index.work.values())-before
        assert delta==weights[e]
        h=delta+max((times.get(p,0) for p,x,y in scripts[e]),default=0)
        for p,x,y in scripts[e]:times[p]=h
        span=max(span,h)
    assert seen==key and index.files==target
    return sum(index.work.values()),span
basis=minimum(covers(base,m)[0].values())[0]
slim={e:mask&basis for e,mask in m.items()}
for labels in [m,slim,synthesize(base,m)[0]]:
    model=compile_routes(base,m,weights,key,labels)
    print("alphabet",model.alphabet.bit_count(),len(model.parents),len(model.masks),flush=True)
    try:
        f,stats=frontier(*model.args(),incumbents=list(map(model.lift,controls)))
        costs=[(s.work,s.span) for s in f]
        print("search",stats,costs,flush=True)
        assert len(f)==11
        assert [replay(model.decode(s.path)) for s in f]==costs
    except OverflowError as err:print("search capped",err,flush=True)
    try:
        route,counts=check(*model.args(),list(map(model.lift,points)))
        assert route is None
        print("proof",counts,flush=True)
    except OverflowError as err:print("proof capped",err,flush=True)
