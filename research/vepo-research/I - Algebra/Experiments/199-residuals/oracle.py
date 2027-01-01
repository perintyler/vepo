from itertools import combinations,product
from broadcast import Broadcast,compact,longest,split
from collections import defaultdict
merges=tries=found=0
orders=partitions=hits=0
for n in range(1,6):
    arcs=list(combinations(range(n),2))
    for m in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if m>>t&1:d[j]|=d[i]
        g=[sum(1<<j for j in range(n) if not (d[i]>>j|d[j]>>i)&1) for i in range(n)]
        ideals=[x for x in range(1<<n) if all(not x>>j&1 or not d[j]&~x for j in range(n))]
        from cutrank import Cut,optimize
        from itertools import permutations
        from residuals import search,check,upsets,advance
        z=search(d)
        check(d,z)
        assert z.peak==optimize(d)[0]
        u=upsets(d)
        expected={}
        for s in ideals:
            largest={}
            for x in ideals:largest[s&x]=largest.get(s&x,0)|x
            expected[s]={(((1<<n)-1)^s)&~x for x in largest.values()}
        for seq in permutations(range(n)):
            s=0
            a={0}
            for v in seq:
                s|=1<<v
                if s not in ideals:break
                a=advance(u,a,v)
                assert a==expected[s]
                tries+=1
            else:found+=1
        orders+=1
print(orders,tries,found)
