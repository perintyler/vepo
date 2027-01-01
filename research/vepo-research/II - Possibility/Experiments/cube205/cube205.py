from engine194 import W,bits,inverse,union,inputs
from math import comb
from functools import cache
from types import SimpleNamespace
from ideal_index import Ideals
from collections import Counter

@cache
def phi(d):
    if d<2:return 0
    return sum(comb(d,i)*(2*i-d-1) for i in range((d+1)//2+1,d+1))

def cube(p):
    s=inverse(p)
    U=sum(p)
    idx=Ideals(SimpleNamespace(pred=p,succ=s,universe=U),W)
    adj={b:p[b]|s[b] for b in p}
    direct=sum(idx.size(U&~(adj[b]|b)) for b in p)
    mins=sum(b for b in p if not p[b])
    maxs=sum(b for b in p if not s[b])
    @cache
    def rec(M):
        W.charge("splits",1,200000)
        W.charge("pivot",M.bit_count())
        d=M.bit_count()
        b=max(bits(M),key=lambda j:(adj[j]&M).bit_count(),default=0)
        if b and adj[b]&M:
            left=M&(b|p[b])
            right=M&(b|s[b])
            a1,c1,F1,D1=rec(M^left)
            a2,c2,F2,D2=rec(M^right)
            hist=Counter()
            W.charge("merge",len(D1)+len(D2))
            for (i,j),n in D1.items():hist[i+(left&mins).bit_count(),j]+=n
            for (i,j),n in D2.items():hist[i,j+(right&maxs).bit_count()]+=n
            return a1+a2,c1+c2,F1+F2,hist
        W.charge("support",2*len(p))
        bulk={(r&M,v)for v,T in enumerate((s,p))for r in T.values() if (r&M).bit_count()>=2}
        masks={r for r,v in bulk}
        penalty=0
        for mask,v in bulk:
            rest={mask}
            for other in masks:
                if mask!=other:
                    W.charge("residue",len(rest))
                    rest|={r&~other for r in rest}
                    if len(rest)>100000:raise OverflowError("residue")
            for r in rest:
                k=r.bit_count()
                penalty+=phi(k)<<(d-k)
        lo=(d*2**d)//2
        weak=((M&~union(masks)).bit_count()*2**d)//2
        a=(M&mins&~maxs).bit_count()
        b=(M&maxs&~mins).bit_count()
        c=(M&maxs&mins).bit_count()
        k=d-a-b-c
        hist=Counter()
        W.charge('terminal',(a+1)*(b+1)*(c+1))
        for i in range(a+1):
            for j in range(b+1):
                for t in range(c+1):hist[i+t,j+c-t]+=comb(a,i)*comb(b,j)*comb(c,t)<<k
        return weak,max(weak,lo-penalty),lo,hist
    weak,lower,plain,table=rec(U)
    rec.cache_clear()
    n=sum(table.values())
    assert idx.size(U)==n
    r=min(max(k) for k in table)
    ties=sum(count for k,count in table.items() if max(k)==r)
    return n,r,ties,direct,weak,lower,plain
