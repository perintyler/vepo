from universal import Frontier
from itertools import product,permutations
from math import prod
from random import Random
rng=Random(185)
cases=plans=queries=0
for k in (1,2,3,4):
    for sizes in product(range(1,5),repeat=k):
        if sorted(sizes,reverse=True)!=list(sizes) or sum(sizes)>9:continue
        t=sorted(rng.randrange(0,6) for _ in sizes)
        f=Frontier(sizes,t)
        candidates={}
        cases+=1
        for m in sorted(set(permutations(sizes))):
            for r in product(*(range(x+1) for x in m)):
                states=prod(2**(x-y)+int(y!=0) for x,y in zip(m,r))
                work=sum(u*v for u,v in zip(t,r))
                candidates[states]=min(candidates.get(states,10**9),work)
                s=sorted(r,reverse=True)
                assert all(a>=b for a,b in zip(sizes,s))
                assert prod(2**(x-y)+int(y!=0) for x,y in zip(sizes,s))<=states
                later=sorted(a+rng.randrange(3) for a in t)
                for time in range(8):
                    assert sum(x for x,y in zip(s,t) if y>time)<=sum(x for x,y in zip(r,later) if y>time)
                plans+=1
        best=10**9
        for lab in range(1<<k,(1<<sum(sizes))+1):
            best=min(best,candidates.get(lab,10**9))
            assert f.at(lab).work==best
            queries+=1
print(cases,plans,queries)
