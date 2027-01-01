from main701 import build
from collections import defaultdict, Counter
from random import Random
from order_blocks import Work
from price_atlas import normalize
def half(items,ids,w):
    out=defaultdict(Counter)
    for m in range(1<<len(ids)):
        w.charge('terms',len(ids))
        paths=set()
        b=0
        for i,j in enumerate(ids):
            if m>>i&1:
                path,_,size=items[j]
                paths.add(path)
                b+=size
        out[len(paths),m.bit_count()][b]+=1
    return out
def hits(x,y,target,w):
    a,b,c=target
    n=0
    for (i,j),l in x.items():
        w.charge('keys',1)
        r=y.get((a-i,c-j))
        if not r:continue
        if len(l)>len(r):l,r=r,l
        w.charge('probes',len(l))
        for k,v in l.items():n+=v*r.get(b-k,0)
    return n
if __name__=='__main__':
    r,p,f=build()
    w=Work()
    g=defaultdict(list)
    for j,(path,_,size) in enumerate(r.items):g[path].append(j)
    ids=[]
    for group in sorted(g.values(),key=lambda l:-len(l)):
        if len(ids)+len(group)<=17:ids.extend(group)
    assert len(ids)==17
    x=half(r.items,ids,w)
    y=half(r.items,sorted(set(range(34))-set(ids)),w)
    print('meet',ids,sum(map(len,x.values())),sum(map(len,y.values())),dict(w))
    rng=Random(7011)
    ranks=[0,1,1480311,1480312,p.count-1,748852,2019346]
    ranks.extend(rng.randrange(a,b) for a,b in [(0,1480312),(1480312,p.count)] for i in range(60))
    for j in ranks:
        costs,_=p.select(j)
        v=min(costs)
        ans=[]
        for k,loc in enumerate(r.local):
            prices={c for c,d in loc}
            off=tuple(a-b for a,b in zip(v,min(prices)))
            if {tuple(a+b for a,b in zip(c,off)) for c in prices}==costs:
                ans.append(hits(x,y,off,w)*len(r.patterns[loc]))
        blocks=[n//r.passive_count for t,k,n in f.blocks(costs)]
        assert blocks==[i for i in ans if i]
        if j in [748852,2019346]:print('mode',j,ans,sum(ans))
    print('queries',len(ranks),dict(w),dict(f.work))
