from input import *
from overlaps import Notice,bounds
from ports import Ports
from propagation import events
from random import Random
n=len(d)
f=(1<<n)-1
cnt=events(d,range(n))
p=Ports(d)
rng=Random(204)
print(TIP)
budget=250000
pairs=steps=0
for blocks in [2,3,4,5,6,8]:
    a=sum(1<<i for i in range(n) if (i*blocks//n)%2==0)
    edges=sum((g & (a if not a>>i&1 else f^a)).bit_count() for i,g in enumerate(p.parents))
    pair=[]
    for s in (a,f^a):
        h=Notice(d,s,budget,1000000-steps,4000000-pairs)
        steps+=h.rows
        budget-=h.calls
        pairs+=len(h.labels)**2
        assert pairs<=4000000
        clique=bounds(h.edges).clique
        assert len(clique)==len(h.groups) and all(h.edges[i]>>j&1 for i in clique for j in clique if i!=j)
        assert all(h.colors[i]!=h.colors[j] for i,g in enumerate(h.edges) for j in range(i) if g>>j&1)
        labels=[h.encode(((1<<i)-1)&s) for i in range(n+1)]
        cost=sum(x!=y for x,y in zip(labels,labels[1:]))
        assert cost==cnt(s)
        for _ in range(250):
            i=rng.randrange(n+1)
            v=(1<<i)-1
            target=v^(1<<rng.choice([j for j in range(n) if not s>>j&1]))
            assert h.permits(labels[i],v&~s,target&~s)==all(not x&~target for j,x in enumerate(d) if target>>j&1)
        pair.append((len(h.labels),len(h.groups),len(bounds(h.edges).clique),cost,h.calls))
    print(blocks,edges,pair,flush=True)
print(budget,pairs,steps)
