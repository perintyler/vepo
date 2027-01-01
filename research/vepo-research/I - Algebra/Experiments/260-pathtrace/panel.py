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
from pathtrace import plan
from routecover import covers,minimum
from synclabel import synthesize
from enrich import compatible,extend
from ast import literal_eval
from pathlib import Path
expected=literal_eval(next(x for x in (Path(__file__).parent.parent/'248-conditional'/'panel.txt').read_text().splitlines() if x.startswith("True 11")).split(") ",1)[1])
print(TIP,flush=True)
basis=minimum(covers(base,m)[0].values())[0]
thin={e:k&basis for e,k in m.items()}
s=synthesize(base,m)[0]
grown=extend(*compatible(base,m),s)
reference=Plan()
for e in arcs(fp):reference=compose(reference,job(*e))
assert reference is not None
def replay(path):
    clocks={}
    idx=Index()
    h=0
    partial=Plan()
    for e in arcs(path):
        partial=compose(partial,job(*e))
        assert partial is not None
        before=sum(idx.work.values())
        idx.serial(scripts[e])
        delta=sum(idx.work.values())-before
        assert delta==weights[e]
        end=delta+max((clocks.get(f,0) for f,x,y in scripts[e]),default=0)
        h=max(h,end)
        for f,x,y in scripts[e]:clocks[f]=end
    assert idx.files==target and partial==reference
    return sum(idx.work.values()),h
for name,labels in [('real',m),('thin',thin),('synthetic',s),('grown',grown)]:
    try:
        result,stats=plan(base,m,weights,key,labels)
        print(name,len(result),stats,flush=True)
        assert [(c,h) for c,h,p in result]==expected
        for c,h,p in result:
            assert replay(p)==(c,h)
            print("route",name,c,h,p)
    except OverflowError as err:print(name,'capped',err,flush=True)
