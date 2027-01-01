from once248 import *
from functools import lru_cache

def histo(g,P,Q,w):
    @lru_cache(None)
    def count(S):
        w.charge('cache',1,250000)
        return score(g,S,w)
    n=len(P)
    @lru_cache(50000)
    def supports(i,j,x,y):
        w.charge('compare',x.bit_count())
        vals={g.A[i][j][a]&y for a in indices(x)}
        return 0 if vals=={y} else 2 if vals=={0} else 1
    out=Counter()
    stack=[(P,Q)]
    while stack:
        L,R=stack.pop()
        w.charge('boxes',1,200000)
        if not L or not R:continue
        D=[L,R]
        upper={i:[]for i in range(n)}
        lower={i:[]for i in range(n)}
        for i,row in enumerate(g.A):
            w.charge('edges_checked',len(row))
            for j in row:
                t=supports(i,j,L[i],R[j])
                if t:upper[i].append(j)
                if t==2:lower[i].append(j)
        lo=size(scc(lower))
        big=[C for C in scc(upper)if len(C)>lo]
        if not big:
            a,b=count(L),count(R)
            if a*b:out[lo]+=a*b
            continue
        # Only unresolved arcs inside a large SCC can determine the maximum.
        C=max(big,key=len)
        choice=None
        for side in range(2):
            U,V=D[side],D[1-side]
            for i in C:
                if U[i].bit_count()<2:continue
                nbr=[j for j in C if j in g.A[i] and supports(i,j,U[i],V[j])==1]
                if not nbr:continue
                groups=defaultdict(int)
                w.charge('class',U[i].bit_count()*len(nbr))
                for a in indices(U[i]):
                    sig=tuple(g.A[i][j][a]&V[j]for j in nbr)
                    groups[sig]|=1<<a
                if len(groups)<2:continue
                key=(len(nbr),-len(groups),len(g.A[i]),-i,-side)
                if choice is None or key>choice[0]:
                    choice=key,side,i,groups
        assert choice
        key,side,i,groups=choice
        for mask in groups.values():
            child=list(D)
            S=child[side]
            child[side]=g.close(S[:i]+(mask,)+S[i+1:],[i])
            if child[side]:stack.append(child)
        w.charge('split',1)
        assert len(stack)<10000
    assert sum(out.values())==count(P)*count(Q)
    return out
if __name__=='__main__':
    S,A,g,X,B,w=real(sys.argv[1:])
    L,R=sorted(partition(S,A,w),key=lambda Q:not inside(X[0],Q))
    total=Counter()
    for P,Q in [(L,L),(R,R),(L,R)]:
        try:ans=histo(g,P,Q,w)
        except OverflowError:
            print('cap',w,flush=True)
            raise
        if P==Q:ans[1]-=score(g,P,w)
        total.update(ans)
        if P!=Q:total.update(ans)
        print('result',sum(ans.values()),dict(sorted(ans.items())),w,flush=True)
    N=score(g,S,w)
    assert sum(total.values())==N*(N-1)
    print('full',dict(sorted(total.items())),w)
