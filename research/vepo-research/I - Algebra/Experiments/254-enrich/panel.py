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
from enrich import compatible,encode,maximal,extend
from floors import starts
from pathlib import Path
from ast import literal_eval
expected=literal_eval(next(x for x in (Path(__file__).parent.parent/'248-conditional'/'panel.txt').read_text().splitlines() if x.startswith("True 11")).split(") ",1)[1])
jobs,adj=compatible(base,m)
try:
    best=maximal(adj)
    print("maximal",len(best),flush=True)
except OverflowError as err:
    print("maximal capped",err,flush=True)
r=synthesize(base,m)[0]
merged={e:(m[e]<<19)|r[e] for e in jobs}
ids={e:i for i,e in enumerate(jobs)}
small=encode(jobs,[(1<<ids[a])|(1<<ids[b]) for a,b in covers(base,m)[0]])
keys=sorted(m,key=lambda e:e[1])
raw=starts(keys,m,weights)
for name,labels in [('real',m),('synth',r),('both',merged),('greedy',extend(jobs,adj,r)),('pairs',small)]:
    size=sum(x.bit_count() for x in labels.values())
    lo=starts(keys,labels,weights)
    gain=sum(lo[i]>raw[i] for i in lo)
    loss=sum(lo[i]<raw[i] for i in lo)
    print(name,max(labels.values()).bit_length(),size,sum(lo.values()),gain,loss,flush=True)
    if size>25000:continue
    model=compile_routes(base,m,weights,key,labels)
    assert model.alphabet.bit_count()<=(1200 if name=='pairs' else 1000)
    try:
        f,stats=frontier(*model.args(),incumbents=list(map(model.lift,controls)))
        assert [(s.work,s.span) for s in f]==expected
        print("frontier",len(f),stats,flush=True)
    except OverflowError as err:print("capped",err,flush=True)
