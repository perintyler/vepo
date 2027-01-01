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
        from notices import optimize,obligations,charges,completed
        from itertools import permutations
        f=(1<<n)-1
        seqs=[]
        for seq in permutations(range(n)):
            x=0
            for v in seq:
                x|=1<<v
                if x not in ideals:break
            else:seqs.append(seq)
        for a in range(1<<n):
            ext={}
            for x in ideals:ext.setdefault(x&a,set()).add(x&~a)
            req=obligations(d,a)
            for x,c in ext.items():
                for v in range(n):
                    y=x|(1<<v)
                    if y not in ext or x==y:continue
                    must=any((z|(1<<j)) in ext[y] and (z|(1<<j)) not in c
                             for z in c&ext[y] for j in range(n) if not a>>j&1)
                    assert must==(completed(req,x)!=completed(req,y))
                    tries+=1
            edges=tuple(req.values())+tuple(obligations(d,f^a).values())
            z=optimize(d,edges)
            assert z.order in seqs
            assert z.notices==len(charges(z.order,edges))==min(len(charges(q,edges)) for q in seqs)
            found+=len(seqs)
            orders+=1
print(orders,tries,found)
