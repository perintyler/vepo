from itertools import combinations,product
from isolates import allocate,separate,packing
orders=partitions=hits=0
for n in range(1,6):
    arcs=list(combinations(range(n),2))
    for m in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if m>>t&1:d[j]|=d[i]
        g=[sum(1<<j for j in range(n) if not (d[i]>>j|d[j]>>i)&1) for i in range(n)]
        ideals=[x for x in range(1<<n) if all(not x>>j&1 or not d[j]&~x for j in range(n))]
        u=separate(g)
        p=[len({x&s for x in ideals}) for s in range(1<<n)]
        assert all(x==p[i&~u]<<(i&u).bit_count() for i,x in enumerate(p))
        cost,cs=packing(g,3)
        for a in product(range(3),repeat=n):
            masks=[0]*3
            for i,c in enumerate(a):masks[c]|=1<<i
            assert sum(p[s&~u] for s in masks)>=cost
            partitions+=1
        r=[len(range(i,u.bit_count(),3)) for i in range(3)]
        h=allocate(g,2,r)
        if h is not None:
            hits+=1
            assert sum(s.bit_count() for s in h)==n and h[0]|h[1]|h[2]==(1<<n)-1
            assert [ (s&u).bit_count() for s in h ]==r and max(p[s] for s in h)<=4
        orders+=1
print(orders,partitions,hits)
