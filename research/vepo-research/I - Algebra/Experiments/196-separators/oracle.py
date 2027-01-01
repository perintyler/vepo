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
        from separators import choose,components
        f=(1<<n)-1
        a=longest(d)
        h=sum(1<<i for i in a)
        ch=components(d,h)
        off=sum(ch[::2])
        best=None
        blocks={i:components(d,i) for i in range(1<<n)}
        for colors in product(range(3),repeat=n):
            pub,left,right=[sum(1<<i for i,c in enumerate(colors) if c==j) for j in range(3)]
            fibers={}
            for x in ideals:
                b=fibers.setdefault(x&pub,[set(),set(),0])
                b[0].add(x&left)
                b[1].add(x&right)
                b[2]+=1
            ok=all(len(l)*len(r)==z for l,r,z in fibers.values())
            assert ok==all(not (s&left and s&right) for s in blocks[pub])
            tries+=1
            if ok:found+=1
            if not ok or pub&~h or left&~h!=off:continue
            if any(max(len(l),len(r))>8 for l,r,z in fibers.values()):continue
            cost=sum(max(4,1<<((len(l)-1).bit_length()+(len(r)-1).bit_length()))
                     for l,r,z in fibers.values())
            if best is None or cost<best:best=cost
        ans=choose(d,a,(off,(f^h)^off),cap=8,minimum=4)
        assert (ans and ans[0])==best
        orders+=1
print(orders,tries,found)
