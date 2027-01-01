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
        counts={}
        for s in ideals:
            cut=Cut(d,s)
            counts[s]=len(cut.values)
            a=sorted({x&s for x in ideals})
            b=sorted({x&~s for x in ideals})
            basis={}
            for y in b:
                v=sum(1<<j for j,x in enumerate(a) if x|y in ideals)
                while v and v.bit_length() in basis:v^=basis[v.bit_length()]
                if v:basis[v.bit_length()]=v
            assert len(basis)==counts[s]
            z={x:cut.encode(x) for x in ideals}
            for x,y in product(ideals,repeat=2):
                assert cut.merge(z[x],z[y])==z[x|y]
                if z[x][0]==z[y][0]:
                    assert z[(x&s)|(y&~s)][0]==z[x][0]
            tries+=1
        scores=[]
        for seq in permutations(range(n)):
            s=0
            costs=[counts[s]]
            for v in seq:
                s|=1<<v
                if s not in counts:break
                costs.append(counts[s])
            else:
                scores.append((max(costs),sum(costs),seq))
                found+=1
        assert optimize(d)==min(scores)
        merges+=max(scores)[0]>min(scores)[0]
        orders+=1
print(orders,tries,found,merges)
