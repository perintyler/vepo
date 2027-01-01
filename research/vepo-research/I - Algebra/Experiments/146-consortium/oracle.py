from consortium import check, product_plan, cover_instance
from audits import lifetimes
from itertools import combinations,product
from random import Random
from collections import Counter
rng=Random(146)
stats=Counter()
def subsets(items):
    for k in range(len(items)+1):yield from combinations(items,k)
def exact(authors,rows,probes):
    for i,j,k in rows:
        for bits in range(1,1<<(authors-1)):
            if all(not i<=t<=j or (bits>>u&1)==(bits>>v&1) for t,u,v in probes):
                return False
    return True
for _ in range(160):
    k=3
    n=rng.randint(1,4)
    frames=rng.choices(['x','y','xy',''],k=n)
    rows=lifetimes(frames)
    dates=rng.choices(range(1,7),k=n)
    network=[(u,v,rng.randrange(6)) for u,v in combinations(range(k),2)]
    probes={(t,u,v):dates[t]*w for u,v,w in network for t in range(n)}
    plan=product_plan(k,frames,dates,network)
    best=10**6
    greedy=0
    chosen=[]
    need=set(range(len(rows)*(2**(k-1)-1)))
    scopes={}
    for t,u,v in probes:
        scopes[t,u,v]={3*r+s-1 for r,(a,b,key) in enumerate(rows) for s in [1,2,3]
                         if a<=t<=b and (s>>u&1)!=(s>>v&1)}
    while need:
        e=min((p for p in probes if need&scopes[p]),key=lambda p:probes[p]/len(need&scopes[p]))
        greedy+=probes[e]
        need-=scopes[e]
    for subset in subsets(list(probes)):
        ok=exact(k,rows,subset)
        assert ok==(check(k,frames,subset) is None)
        if ok:best=min(best,sum(probes[p] for p in subset))
        stats['subsets']+=1
    assert plan.cost==best<=greedy
    stats['greedy_losses']+=greedy>best
    stats['product']+=1
for m in range(1,4):
    for sets in product(list(map(set,subsets(range(m)))),repeat=3):
        if set.union(*sets)!=set(range(m)):continue
        k,f,free,paid=cover_instance(sets,m)
        for ids in subsets(range(len(sets))):
            ok=check(k,f,free+[paid[i] for i in ids]) is None
            assert ok==(set().union(*(sets[i] for i in ids))==set(range(m)))
            stats['reductions']+=1
print(stats)
