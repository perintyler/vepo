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
        from brackets import Prices,optimize
        from chunks import summary
        from ports import Ports
        p=Prices(d)
        ports=[Ports(d),Ports(d,True)]
        f=(1<<n)-1
        ref={}
        for s in range(1,1<<n):
            ref[s]=tuple(len({h(s,i&s) for i in ideals}) for h in
                         (lambda s,x:summary(d,s,x),ports[0].encode,ports[1].encode))
            assert ref[s]==p(s)
            tries+=1
        def costs(i,j,t):
            here=((1<<j)-(1<<i))
            k=ref[here][t]
            if j-i==1:
                yield 0,k,0
            else:
                for m in range(i+1,j):
                    charge=ref[(1<<m)-(1<<i)][t]*ref[(1<<j)-(1<<m)][t]
                    for a,b,u in costs(i,m,t):
                        for x,y,v in costs(m,j,t):
                            yield a+x+charge,max(b,y,k),1+max(u,v)
        for t in range(3):
            rows=list(costs(0,n,t))
            found+=len(rows)
            for height in range((n-1).bit_length(),n):
                z,_,_=optimize(range(n),height,lambda s:p(s)[t])
                assert z[:2]==min((a,b) for a,b,h in rows if h<=height)
                merges+=1
        orders+=1
print(orders,tries,found,merges)
