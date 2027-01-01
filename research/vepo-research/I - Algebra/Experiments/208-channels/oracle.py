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
        from itertools import permutations
        from channels import Channels
        for seq in permutations(range(n)):
            prefix=[sum(1<<j for j in seq[:t]) for t in range(n+1)]
            if not set(prefix)<=set(ideals):continue
            for owners in product(range(3),repeat=n):
                if tuple(dict.fromkeys(owners))!=tuple(range(max(owners)+1)):continue
                h=Channels(d,owners,seq)
                actual=h.changes(seq)
                assert len(actual)==len(set(actual)) and set(actual)==h.triggers
                for x in ideals:
                    c=h.labels(x)
                    for j,t in enumerate(owners):
                        assert h.permits(j,x&h.masks[t],c)==(not x>>j&1 and (x|1<<j) in ideals)
                        tries+=1
                necessary=set()
                for q,i in enumerate(seq):
                    s=h.masks[owners[i]]
                    for x in ideals:
                        if x&s!=prefix[q]&s or x|1<<i not in ideals:continue
                        for j,t in enumerate(owners):
                            if t==owners[i] or x>>j&1:continue
                            if (x|1<<j) not in ideals and (x|1<<j|1<<i) in ideals:
                                necessary.add((i,t))
                assert necessary==h.triggers
                found+=len(necessary)
                orders+=1
print(orders,tries,found)
