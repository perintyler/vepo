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
        from ports import Ports
        f=(1<<n)-1
        for both in (False,True):
            p=Ports(d,both)
            labels={}
            for a in range(f+1):
                ext={}
                for x in ideals:ext.setdefault(x&a,set()).add(x&~a)
                labels[a]={x:p.encode(a,x) for x in ext}
                code=labels[a]
                profiles={}
                for x in ext:
                    profiles[x]=[ext[x|z] for z in ext]
                    if both:profiles[x]+=[ext[x&z] for z in ext]
                for x,y in product(ext,repeat=2):
                    assert (code[x]==code[y])==(profiles[x]==profiles[y])
                    assert p.union(code[x],code[y])==code[x|y]
                    if both:assert p.meet(code[x],code[y])==code[x&y]
                    tries+=1
            for a,b in product(labels,repeat=2):
                if a&b:continue
                for (x,l),(y,r) in product(labels[a].items(),labels[b].items()):
                    assert p.combine(a,l,b,r)==labels[a|b].get(x|y)
                    found+=1
        orders+=1
print(orders,tries,found)
