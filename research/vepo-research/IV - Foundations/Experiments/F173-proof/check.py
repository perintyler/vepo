from itertools import product,combinations
from math import prod
units=0
def tick(k):
    global units
    units+=k
    assert units<490000
def test(n,edges,R,size):
    def cost(v):
        tick(1)
        return prod(size[i] for i in v)
    labels=min((cost(set(i for i,j in edges if r[i]>=r[j])),r) for r in product(range(R),repeat=n))
    path=[(i,) for i in range(n)]
    for _ in range(R):
        path=[p+(j,) for p in path for i,j in edges if p[-1]==i]
    hit=min(cost(i for i in range(n) if s>>i&1) for s in range(1<<n) if all(any(s>>i&1 for i in p[:-1]) for p in path))
    assert hit==labels[0]
    return labels
n=5
arcs=list(combinations(range(n),2))
for subset in range(1<<len(arcs)):
    edges=[e for j,e in enumerate(arcs) if subset>>j&1]
    for R in (1,2,3):
        test(n,edges,R,(2,3,2,5,2))
print('DAGs',1<<len(arcs),'prices',units)
# Actual entry verification on the four-stage diamond
edges=[(0,1),(0,2),(1,3),(2,3)]
parents=[[],[0],[0],[1,2]]
for R in range(1,5):
    price,r=test(4,edges,R,(2,)*4)
    adv=sorted(set(i for i,j in edges if r[i]>=r[j]))
    assert 1<<len(adv)==price
    hist=[0]*price
    for table in product(range(2),repeat=9):
        def read(i,d):
            j=sum(d[p]<<k for k,p in enumerate(parents[i]))
            return table[(0,1,3,5)[i]+j]
        true={}
        for i in range(4):true[i]=read(i,true)
        ways=0
        for k,msg in enumerate(product(range(2),repeat=len(adv))):
            tick(4)
            claim=dict(zip(adv,msg))
            seen={}
            for w in range(R):
                views=claim|seen
                seen.update({i:read(i,views) for i,v in enumerate(r) if v==w})
            if all(seen[i]==a for i,a in claim.items()):
                assert seen==true
                ways+=1
                hist[k]+=1
        assert ways==1
    assert len(set(hist))==1
    print('waves',R,'price',price,'claims',adv,'per message',hist)
print('units',units)
