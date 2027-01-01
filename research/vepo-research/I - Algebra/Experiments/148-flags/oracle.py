from flags import solve,bound
from consortium import check,cover_instance
from collections import Counter
from itertools import combinations,product
from random import Random
rng=Random(148)
stats=Counter()
for _ in range(420):
    k=rng.randint(2,4)
    n=rng.randint(1,6)
    frames=rng.choices(['x','y','xy',''],k=n)
    universe=[(t,u,v) for t in range(n) for u,v in combinations(range(k),2)]
    p=rng.sample(universe,rng.randint(0,min(len(universe),11)))
    prices={e:rng.randrange(9) for e in p}
    offers=[[] for i in frames]
    for (t,u,v),c in prices.items():offers[t].append((u,v,c))
    z=solve(k,frames,offers)
    optimum=[]
    for size in range(len(p)+1):
        for sub in combinations(p,size):
            stats['sets']+=1
            if check(k,frames,sub) is None:
                optimum.append(sum(prices[x] for x in sub))
    assert (z is None)==(not optimum)
    if z is not None:
        assert z.cost==min(optimum)==sum(prices[x] for x in z.probes)
        assert check(k,frames,z.probes) is None
        assert z.peak<=bound(k,z.width)
    stats['cases']+=1
    stats['infeasible']+=not optimum
for h in range(1,5):
    for k in range(2,6):
        f=[(i,) for i in range(h)]+[()]+[(i,) for i in range(h)]
        z=solve(k,f,[[(a,b,1) for a,b in combinations(range(k),2)] for t in f])
        assert z.peak==bound(k,h)
        stats['tight']+=1
print(stats)
