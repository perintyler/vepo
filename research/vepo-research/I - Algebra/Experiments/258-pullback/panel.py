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
from pullback import floors
from writer import strongest,abstract
from itertools import combinations,islice
from bypass import two
from collections import Counter
freq=Counter(i for e in m for i in _bits(m[e]))
chosen=[i for i,_ in freq.most_common(6)]
print(TIP,chosen,flush=True)
def run(tag,z,small):
    L,H,_=abstract(base,weights,*strongest(base,z))
    try:
        t,h,stats=floors(base,z,weights,**({'limit':20000,'visits':60000} if small else {}))
        assert all(t[e]>=L[e] for e in m) and h>=H
        print(tag,stats,H,h,sum(v>L[e] for e,v in t.items()),sum(t.values())-sum(L.values()),flush=True)
    except OverflowError as err:print(tag,"capped",err,flush=True)
run("full",m,False)
for n in (2,3):
    for seq in islice(combinations(chosen,n),10):
        z={e:sum(1<<j for j,i in enumerate(seq) if k>>i&1) for e,k in m.items()}
        run(seq,z,True)
