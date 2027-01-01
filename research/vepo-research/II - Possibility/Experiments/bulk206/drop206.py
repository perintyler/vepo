from shape206 import *
from paired_costs import Costs,ZERO,shift
from collections import deque

class Max(Costs):
    def __init__(self,n):
        self.size=n
        self.order=[1<<j for j in range(n)]
        self.position={b:i for i,b in enumerate(self.order)}
        self.level=[n,n]
        self.edges=[None,None]
        self.maximum=[0,0]
        self.unique={}
        self.entries=0
        self.work=Work()

    def minimum(self,patterns):
        H=ZERO
        for m,v in patterns:
            term=(v,0)
            for j in reversed(list(bits(m))):
                a=shift(term,-1)
                b=shift(term,1)
                term=self._make(j.bit_length()-1,[a,b,a,b])
            H=self.relax(H,term,1,0,0)
        @cache
        def total(t):
            if t==0:return 0
            i=self.level[t]
            return sum((c<<(self.size-i-1))+(total(u)<<(self.level[u]-i-1)) for c,u in self.edges[t][:2])
        W.charge('apply',self.entries)
        W.charge('nodes',len(self.edges))
        return -((H[0]<<self.size)+(total(H[1])<<self.level[H[1]]))

from order_blocks import Work
@cache
def gain(rows,drop=0):
    if not rows:return 0,0
    dist={(0,0):0}
    todo=deque(dist)
    while todo:
        a,b=todo.popleft()
        W.charge('trans',len(rows))
        for m,v in rows:
            t=(a&~m,b|m) if v else (a|m,b&~m)
            if t not in dist:
                dist[t]=dist[a,b]+1
                todo.append(t)
                if len(dist)>175000:raise OverflowError()
    codes={}
    for k,(a,b) in enumerate(dist):
        for v,m in enumerate((a,b)):
            for j in bits(m):codes[j,v]=codes.get((j,v),0)|(1<<k)
    both=[b for b,v in codes if not v and (b,1) in codes]
    if both:
        j=max(both,key=lambda b:codes[b,1].bit_count()*codes[b,0].bit_count())
        del codes[j,drop]
    signatures=Counter(codes.values())
    ms=[0]*len(dist)
    n=0
    for k,m in sorted(signatures.items(),key=lambda p:p[1]):
        for j in bits(k):ms[j.bit_length()-1]|=((1<<m)-1)<<n
        n+=m
    patterns=sorted(zip(ms,dist.values()),key=lambda p:(p[1],p[0]))
    return Max(n).minimum(patterns),n

def lower(p):
    s=inverse(p)
    total=0
    for M,num in blocks(p).items():
        bulk=sorted({(r&M,v)for v,T in enumerate((s,p))for r in T.values() if (r&M).bit_count()>=2})
        cols=sorted(tuple(i for i,(r,v) in enumerate(bulk)if r&b) for b in bits(union(r for r,v in bulk)))
        rows=tuple((sum(1<<j for j,z in enumerate(cols) if i in z),v)for i,(r,v)in enumerate(bulk))
        saving,n=max(gain(rows,v) for v in (0,1))
        d=M.bit_count()
        total+=num*((d*2**d//2)*(1<<(n-d)) -saving if n>=d else (d*2**d//2)-(saving<<(d-n)))<< (len(p)-max(n-d,0))
    return total
if __name__=='__main__':
    for t,p,_ in reversed(list(inputs())):
        if t=='513':
            n,r,k,u,*_=cube(p)
            b=lower(p)
            assert b<=15763371568*(1<<len(p))
            print(t,(u-b/(1<<len(p)))/n,u*(1<<len(p))-b<=r*n*(1<<len(p)),W,gain.cache_info(),flush=True)
