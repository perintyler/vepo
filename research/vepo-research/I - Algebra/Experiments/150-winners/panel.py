from winners import solve as exact
from parity import solve as reduce_flags,vector
from flags import solve,bound
from consortium import check,product_plan
from verify_prices import history
from itertools import combinations
from random import Random
from collections import Counter
jobs,edges,p=history()
f=[[p for p,_,_ in j] for j in jobs]
n=len(f)
for k in (3,4,5):
    rng=Random(148)
    dates=rng.choices(range(1,11),k=n)
    network=[(u,v,rng.randint(1,10)) for u,v in combinations(range(k),2)]
    for mode in (0,1,2):
        offers=[]
        for i in range(n):
            root=rng.randrange(k)
            offers.append([(u,v,(w*dates[i] if mode==0 else rng.randint(1,40))) for u,v,w in network
                           if mode!=2 or root in (u,v) or rng.random()<.2])
        z=solve(k,f,offers)
        assert z and check(k,f,z.probes) is None
        if mode==0:assert product_plan(k,f,dates,network).cost==z.cost
        price,q,stats=reduce_flags(k,f,offers)
        assert price==z.cost and check(k,f,q) is None
        x,pairs,peak,attempts=exact(k,f,offers)
        assert x==price and check(k,f,pairs) is None
        print(k,mode,stats.peak,peak,stats.attempts,attempts,x,flush=True)
