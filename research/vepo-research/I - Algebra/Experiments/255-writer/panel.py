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
slim=synthesize(base,m)[0]
grown=extend(*compatible(base,m),slim)
full=strongest(base,m)
top=abstract(base,weights,*full)[0]
for name,plan in [('real',(m,m)),('synthetic',(slim,slim)),('grown',(grown,grown)),('directed',(w,r)),('strong',full)]:
    assert verify(pairs,bad,*plan)
    v,h,a=abstract(base,weights,*plan)
    assert all(v[e]<=top[e] for e in m)
    print(name,h,a,sum(v.values()),sum(v[e]<top[e] for e in m),flush=True)
print('colors',colors)
