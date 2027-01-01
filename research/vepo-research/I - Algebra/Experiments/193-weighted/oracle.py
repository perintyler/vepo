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
        from weighted import floor
        p=[len({x&s for x in ideals}) for s in range(1<<n)]
        weights=[(1,1,1),(1,1,5),(0,2,3)]
        opt=[10000]*len(weights)
        for a in product(range(3),repeat=n):
            masks=[0]*3
            for i,c in enumerate(a):masks[c]|=1<<i
            for i,(a,b,c) in enumerate(weights):
                opt[i]=min(opt[i],a*p[masks[0]]+b*p[masks[1]]+c*p[masks[2]])
            partitions+=1
        for v,w in zip(opt,weights):
            assert floor(g,w,n)[0]==v
            assert floor(g,w,2)[0]<=v
        orders+=1
print(orders,partitions)
