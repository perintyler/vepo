from itertools import combinations
from frontiers import solve
orders=partitions=0
for n in range(1,6):
    arcs=list(combinations(range(n),2))
    for m in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if m>>t&1:d[j]|=d[i]
        g=[sum(1<<j for j in range(n) if not (d[i]>>j|d[j]>>i)&1) for i in range(n)]
        ideals=[x for x in range(1<<n) if all(not x>>j&1 or not d[j]&~x for j in range(n))]
        prices=[(len({x&s for x in ideals}),len({x&~s for x in ideals})) for s in range(1<<n)]
        frontier={(x,y) for x,y in prices if not any(a<=x and b<=y and a+b<x+y for a,b in prices)}
        z=solve(g)
        assert {(x,y) for x,y,_ in z.curve}==frontier and all(prices[s]==(x,y) for x,y,s in z.curve)
        assert max(z.costs)==min(map(max,prices))
        assert sum(solve(g,total=True).costs)==min(map(sum,prices))
        orders+=1;partitions+=len(prices)
print(orders,partitions)
