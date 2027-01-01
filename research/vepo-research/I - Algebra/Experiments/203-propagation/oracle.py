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
        from propagation import Checker,events,optimize
        from chunks import plan,summary
        def shapes(i,j):
            if j==i+1:
                yield i,0
            else:
                for k in range(i+1,j):
                    for x,h in shapes(i,k):
                        for y,q in shapes(k,j):
                            yield (x,y),1+max(h,q)
        trace=list(range(n))
        f=events(d,trace)
        for s in range(1<<n):
            v=[summary(d,s,s&((1<<i)-1)) for i in range(n+1)]
            assert f(s)==sum(x!=y for x,y in zip(v,v[1:]))
            tries+=1
        best=1000
        for t,h in shapes(0,n):
            if h>(n-1).bit_length():continue
            z=Checker(d,t)
            best=min(best,sum(z.toggle(i)[1] for i in trace))
            found+=1
        assert optimize(trace,(n-1).bit_length(),f)[0]==best
        for ideal in ideals:
            z=Checker(d,plan(trace))
            for i in trace:
                if ideal>>i&1:assert z.toggle(i)[0]
            for i in trace:
                old=tuple(z.values)
                expected=(ideal^(1<<i)) in ideals
                assert z.toggle(i)[0]==expected
                if expected:assert z.toggle(i)[0]
                assert z.selected==ideal and tuple(z.values)==old
                merges+=1
        orders+=1
print(orders,tries,found,merges)
