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
        a=longest(d)
        f=(1<<n)-1
        z=sum(1<<i for i in a)
        def peak(shared,left):
            global tries
            tries+=1
            right=f^left^shared
            b=defaultdict(set)
            for x in ideals:
                b[x&shared,0].add(x&left)
                b[x&shared,1].add(x&right)
            return max(map(len,b.values()))
        opt=min(peak(z,t) for t in range(f+1) if not t&z)
        for cap in (2,3,4):
            masks,_=split(d,a,cap)
            assert bool(masks)==(opt<=cap)
            if masks is None:continue
            found+=1
            assert peak(z,masks[0])<=cap
            sub,ms,_=compact(d,a,masks,cap)
            assert peak(sum(1<<i for i in sub),ms[0])<=cap
            for states in product(range(3),repeat=len(a)):
                if states.count(0)>=len(sub):continue
                kept,left=0,masks[0]
                for i,s in zip(a,states):
                    if not s:kept|=1<<i
                    if s==1:left|=1<<i
                assert peak(kept,left)>cap
            codec=Broadcast(d,sub,ms,cap)
            tags={x:codec.encode(x) for x in ideals}
            for x in ideals:
                assert codec.decode(tags[x])==x
                for y in ideals:
                    assert codec.merge(tags[x],tags[y])==tags[x|y]
                    merges+=1
        orders+=1
print(orders,tries,found,merges)
