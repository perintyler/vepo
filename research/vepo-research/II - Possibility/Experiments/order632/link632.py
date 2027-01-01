from core632 import *
from order632 import peel
def links(diag,M,w):
    states,u=diag
    def add(S,t):
        w.charge("insert",1,2000000)
        if t in S:return
        w.charge("test",len(S))
        if any(not z&~t for z in S):return
        S.difference_update([z for z in S if not t&~z])
        w.charge('allocated',1,1000000)
        S.add(t)
    def arcs(p,q):
        j,P=states[p]
        k,Q=states[q]
        assert j==k
        for a,b,r in P:
            for c,d,s in Q:
                if a!=c and not M&j:continue
                yield min(r,s),max(r,s),j*(a!=c),j if (a==c and b!=d and M&j) else 0
    @cache
    def tail(p,q):
        if not p:return {0}
        w.charge("pairs",1,200000)
        T=set()
        for r,s,d,t in arcs(p,q):
            for z in tail(r,s):add(T,z|d)
        return T
    out={b:set() for b in bits(M)}
    prefix={(u,u):{0}}
    while prefix and (0,0) not in prefix:
        new=defaultdict(set)
        for (p,q),A in prefix.items():
            for r,s,d,t in arcs(p,q):
                B=tail(r,s)
                if not B:continue
                for a in A:
                    add(new[r,s],a|d)
                    if t:
                        for b in B:add(out[t],a|b)
        prefix=new
    tail.cache_clear()
    return out
def checklinks(diag,o,key,M,show=True):
    w=Work()
    try:L=links(diag,M,w)
    finally:print("work",dict(w))
    rng=Random(632)
    rep={b:min(j for j in key if key[j]==b) for b in o}
    U=union(o)
    for i in range(20):
        R=M&rng.getrandbits(len(o))
        assert blocked(diag,U^R,Work())&R==union(b for b in bits(R) if any(not t&~R for t in L[b]))
    print('distribution',Counter(t.bit_count() for b in L for t in L[b]),Counter(map(len,L.values())))
    if show:
        for b in L:print("rule",rep[b],len(L[b]),[[rep[t] for t in bits(r)] for r in sorted(L[b])[:4]])
    return L
if __name__=="__main__":
    left,right,key,W,o,x,y,program,diag=findings()
    M=peel(diag,union(o))
    checklinks(diag,o,key,M)
