from consortium import product_plan
from evidence import letter,then,regular,apply,accepts
from verify_prices import history
from collections import Counter,defaultdict
from itertools import combinations
from functools import reduce
jobs,edges,m=history()
n=len(jobs)
ids={p:i for i,p in enumerate(sorted({p for j in jobs for p,_,_ in j}))}
frames=[[ids[p] for p,_,_ in j] for j in jobs]
k=4
g=product_plan(k,frames,[1]*n,[(u,v,1) for u,v in combinations(range(k),2)])
checks=defaultdict(list)
for i,u,v in g.probes:checks[i].append((u,v))
letters=[letter(k,m,j,checks[i]) for i,j in enumerate(frames)]
f=reduce(then,letters)
assert accepts(apply(((0,)*k,)*m,f))
print(n,m,len(g.probes),min(i for i in checks if checks[i]),Counter(f))
first=[i for i,row in enumerate(f) if len(row)>1]
one=letter(k,m,first,[(0,i) for i in range(1,k)])
assert one==f
print('one',len(first),len(set().union(*map(set,frames[:5]))),regular(f))
for width in [1,2,4,8,16,32,64,128,n]:
    blocks=[reduce(then,letters[i:i+width]) for i in range(0,n,width)]
    assert reduce(then,blocks)==f
    print(width,len(blocks),len(set(blocks)),sum(regular(z) for z in blocks),sum(then(z,z) is None for z in blocks),sum(len(set(z)) for z in blocks))
