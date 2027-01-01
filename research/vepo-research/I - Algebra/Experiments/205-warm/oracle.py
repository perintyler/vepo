from itertools import combinations,product
from broadcast import Broadcast,compact,longest,split
from collections import defaultdict
merges=tries=found=0
orders=partitions=hits=0
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    for m in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for t,(i,j) in enumerate(arcs):
            if m>>t&1:d[j]|=d[i]
        g=[sum(1<<j for j in range(n) if not (d[i]>>j|d[j]>>i)&1) for i in range(n)]
        ideals=[x for x in range(1<<n) if all(not x>>j&1 or not d[j]&~x for j in range(n))]
        from warm import Warm
        f=(1<<n)-1
        for s in range(f+1):
            h=Warm(d,s)
            ext={}
            for x in ideals:ext.setdefault(x&s,set()).add(x&~s)
            common={(x,y) for x,y in product(ext,repeat=2) if ext[x]&ext[y]}
            diff={(x,y) for x,y in common if ext[x]!=ext[y]}
            while True:
                nxt=diff|{(x,y) for x,y in common-diff if any(
                    ext[x]&ext[y]&ext[z] and (x|z,y|z) in diff for z in ext)}
                if nxt==diff:break
                diff=nxt
            for x,y in common:
                assert ((x,y) in diff)==(h.ports.encode(s,x)!=h.ports.encode(s,y))
                assert (h.encode(x)!=h.encode(y))==((x,y) in diff)
                for b in ext[x]&ext[y]:
                    assert h.merge(h.encode(x),h.encode(y),b)==h.encode(x|y)
                    tries+=1
            for x in ext:
                for b in ext[x]:
                    for target in range(1<<n):
                        if not target&s:
                            assert h.permits(h.encode(x),b,target)==(target in ext[x])
                            found+=1
            orders+=1
print(orders,tries,found)
