from bridge import *
from candidates import corpus
from math import prod
def solve_hist(U,A,B):
    c=Counter(sum(1<<i for i,(m,v) in enumerate(A+B) if b&m) for b in bits(U))
    z=c.pop(0,0)
    N=prod(v+1 for v in c.values())
    info=z,len(c),N*(z+1),N
    if N>50000:return info,None
    dims=list(c)
    @cache
    def dp(sig):
        if not any(sig):return 0,0
        left=sum(v for i,(m,v) in enumerate(A) if any(k and x>>i&1 for x,k in zip(dims,sig)))
        right=sum(v for i,(m,v) in enumerate(B,len(A)) if all(k==c[x] or not x>>i&1 for x,k in zip(dims,sig)))
        cut=left-right
        costs=[dp(sig[:i]+(v-1,)+sig[i+1:]) for i,v in enumerate(sig) if v]
        return max(cut,min(t[0] for t in costs)),cut
    s=tuple(c.values())
    P=dp(s)[0]
    @cache
    def best(sig):
        if not any(sig):return 0
        p,x=dp(sig)
        if p>P:return inf
        return x+min(best(sig[:i]+(v-1,)+sig[i+1:]) for i,v in enumerate(sig) if v)
    out=P,best(s)
    dp.cache_clear()
    best.cache_clear()
    return info,out
def run():
    for tag,f,_ in corpus():
        pairs=Counter((a,b) for a,b in zip(f.a,f.b) if (a|b).bit_count()>1)
        select=sorted(pairs,key=lambda pair:(-pairs[pair],pair))[:6]
        old,new=Counter(),Counter()
        for a,b in select:
            old[a]+=pairs[a,b]
            new[b]+=pairs[a,b]
        A,B=list(old.items()),list(new.items())
        info,target=solve_hist(f.U,A,B)
        w=Counter()
        try:
            G=Bridge(f.U,A,B,w)
            P=G.peak()
            t,q=G.solve(P)
            check=[sum(pairs[a,b] for a,b in select if a&x and b&~x) for x in accumulate(q,or_)]
            assert (P,t)==(max(check),sum(check))
            if target:assert target==(P,t)
            print(tag,f.n,old.total(),pairs.total(),len(A)+len(B),info,P,t,w['links'],w['intervals'],w['splits'],flush=True)
        except OverflowError as err:print(tag,info,'cap',err,w,flush=True)
if __name__=='__main__':run()
