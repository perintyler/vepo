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
        from prefixes import optimize,Prefixes
        a=longest(d)
        masks,_=split(d,a,8)
        if masks is None:continue
        size,keep,colors,_=optimize(d,a,masks,8)
        c=Prefixes(d,keep,colors,8)
        assert c.volume==size
        best=1<<30
        for states in product(range(3),repeat=len(a)):
            s,l,r=0,*masks
            for i,t in zip(a,states):
                if t==0:s|=1<<i
                if t==1:l|=1<<i
                if t==2:r|=1<<i
            b=defaultdict(set)
            for x in ideals:
                b[x&s,0].add(x&l)
                b[x&s,1].add(x&r)
            tries+=1
            if max(map(len,b.values()))>8: continue
            value=0
            for h in {x&s for x in ideals}:
                q=[len(b[h,i]) for i in range(2)]
                value+=min(z for z in (1,2,4,8) if z>=q[0])*min(z for z in (1,2,4,8) if z>=q[1])
            best=min(best,value)
        assert best==size
        tags={x:c.encode(x) for x in ideals}
        for x in ideals:
            assert c.decode(tags[x])==x
            for y in ideals:
                assert c.merge(tags[x],tags[y])==tags[x|y]
                merges+=1
        orders+=1
print(orders,tries,merges)
