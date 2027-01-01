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
        from overlaps import Notice
        f=(1<<n)-1
        for s in range(f+1):
            h=Notice(d,s)
            ext={}
            for x in ideals:ext.setdefault(x&s,set()).add(x&~s)
            assert len({frozenset(v) for v in ext.values()})==len(h.labels)
            for x,y in product(ext,repeat=2):
                conflict=any(((t^(1<<j)) in ext[x])!=((t^(1<<j)) in ext[y])
                    for t in ext[x]&ext[y] for j in range(n) if not s>>j&1)
                assert conflict==(bool(ext[x]&ext[y]) and ext[x]!=ext[y])
                assert not conflict or h.encode(x)!=h.encode(y)
                if (x^y).bit_count()==1:
                    assert (h.encode(x)!=h.encode(y))==(ext[x]!=ext[y])
                tries+=1
            for m in ideals:
                for j in range(n):
                    if s>>j&1:continue
                    z=m^(1<<j)
                    assert h.permits(h.encode(m&s),m&~s,z&~s)==(z in ideals)
                    found+=1
            orders+=1
print(orders,tries,found)
