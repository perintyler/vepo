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
from routecover import covers
from synclabel import forbidden,color,seek,synthesize
from writer import graph,assign,verify,strongest,abstract
from enrich import compatible,extend
pairs=sorted(covers(base,m)[0])
bad=forbidden(base,m)[0]
adj=graph(pairs,bad)
clique,colors=color(adj)
print(TIP,len(pairs),sum(a.bit_count() for a in adj)//2,len(clique),len(set(colors)),flush=True)
try:
    exact,steps=seek(adj,colors)
    print("seek",exact,steps,flush=True)
    if exact is not None:
        assert len(exact)==len(set(colors))
        assert all(adj[i]>>j&1 for i in exact for j in exact if i!=j)
except OverflowError as e:print('seek capped',e,flush=True)
w,r=assign(m,pairs,colors)
from pathfloor import expand,cuts
top=abstract(base,weights,*strongest(base,m))[0]
wide=expand(base,r,bad)
for name,plan in [("raw",(w,r)),("wide",(wide,r))]:
    assert verify(pairs,bad,*plan)
    good,steps=cuts(base,weights,top,*plan)
    lo,h,accesses=abstract(base,weights,*plan)
    lost=[e for e,v in good.items() if not v]
    assert (not lost)==(lo==top)
    print(name,len(good),steps,accesses,len(lost),sum(lo[e]!=top[e] for e in m),h,lost[:8],flush=True)
assert lost==[(196,218)]
for k in range(14):
    rr=r.copy()
    rr[lost[0]]|=1<<k
    ww=expand(base,rr,bad)
    good,steps=cuts(base,weights,top,ww,rr)
    fail=sum(not x for x in good.values())
    missing=sum(not ww[a]&rr[b] for a,b in pairs)
    print("try",k,fail,missing,flush=True)
    if not fail and not missing:
        assert verify(pairs,bad,ww,rr)
        lo,h,accesses=abstract(base,weights,ww,rr)
        assert lo==top
        print("success",steps,h,accesses)
        break
