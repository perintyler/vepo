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
        from blind import square,table,contract
        f=(1<<n)-1
        for s in range(f+1):
            h=Warm(d,s)
            colors,_=contract(h)
            table(h,colors)
            ext={}
            for x in ideals:ext.setdefault(x&s,set()).add(x&~s)
            sq=square(h.edges)
            index={v:i for i,v in enumerate(h.keys)}
            k={x:index[h.ports.encode(s,x)] for x in ext}
            for x,y in product(ext,repeat=2):
                if k[x]==k[y] or ext[x]&ext[y]:continue
                for z in ext:
                    if ext[x]&ext[z] and ext[y]&ext[z]:
                        hits+=1
                        assert sq[k[x]]>>k[y]&1
                        assert ext[x|z]&ext[y|z] and k[x|z]!=k[y|z]
            orders+=1
            if n<=3 or len(ext)<=5:
                xs=list(ext)
                def partitions(prefix=()):
                    if len(prefix)==len(xs):
                        yield dict(zip(xs,prefix))
                    else:
                        for i in range(max(prefix,default=-1)+2):
                            yield from partitions(prefix+(i,))
                pairs=[(x,y) for x in xs for y in xs if ext[x]&ext[y]]
                for c in partitions():
                    tries+=1
                    assert tries<=250000
                    if any(c[x]==c[y] and ext[x]!=ext[y] for x,y in pairs):continue
                    tab={}
                    if any(tab.setdefault((c[x],c[y]),c[x|y])!=c[x|y] for x,y in pairs):continue
                    assert all(c[x]!=c[y] for x in xs for y in xs if sq[k[x]]>>k[y]&1)
                    found+=1
print(orders,hits,tries,found)
from blind import cyclic
checks=0
for n in range(1,5):
    for x in product(range(5),repeat=n):
        for y in product(*(range(max(t-1,0),min(5,t+2)) for t in x)):
            assert cyclic(tuple(t%3 for t in x),tuple(t%3 for t in y))==tuple(max(i,j)%3 for i,j in zip(x,y))
            checks+=1
print(checks)
