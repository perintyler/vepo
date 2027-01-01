from split810 import *
from random import Random
rng=Random(810)
for j in range(300):
    m=rng.randrange(9)
    ids=list(range(1,m+1))
    signs={i:i for i in ids}
    for i in ids:signs[m+i]=i if rng.randrange(2) else -i
    on={0}
    cost=rng.randrange(4)
    terms=[]
    for _ in range(rng.randrange(7)):
        scope=rng.sample(ids,rng.randrange(min(5,m)+1))
        terms.append((scope,[rng.choice([0,0,1,2,INF]) for i in range(1<<len(scope))]))
    eqs=[({i:rng.choice([1,2,-1]) for i in range(2*m+1) if rng.random()<.65},rng.randrange(-2,5)) for i in range(rng.randrange(4))]
    if m>=7 and j%3==0:eqs=[({i:1 for i in ids},4)]
    hist=Counter()
    for bits in product([0,1],repeat=m):
        true={i if b else -i for i,b in zip(ids,bits)}
        a=on|{i for i,s in signs.items() if s in true}
        if any(sum(v for i,v in c.items() if i in a)!=b for c,b in eqs):continue
        d=cost+sum(t[sum(1<<j for j,i in enumerate(scope) if i in true)] for scope,t in terms)
        if d<INF:hist[d]+=1
    assert solve(signs,on,eqs,cost,terms,Budget())==hist
print("300 exhaustive fee histograms")
