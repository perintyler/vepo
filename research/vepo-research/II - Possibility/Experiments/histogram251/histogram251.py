from mass250 import *

def histogram(g,P,Q,w):
    A=g.A
    out=Counter()
    @lru_cache(25000)
    def count(S):
        w.charge('cache',1,250000)
        return score(g,S,w)
    def rec(L,R,H):
        w.charge('boxes',1,200000)
        w.charge('visit',len(H)+sum(map(len,H.values())))
        sets=[]
        arcs=set()
        live={}
        for comp in scc(H):
            if len(comp)<=1:continue
            K=set(comp)
            paths={v[0]for v in comp}
            E=set()
            for v in comp:
                live[v]=[z for z in H[v]if z in K]
                E.update((v[0],z[0])for z in live[v])
            arcs.update(E)
            sets.append((len(paths),sorted(E)))
        low={i:[]for i in range(len(L))}
        certain=set()
        for i,j in sorted(arcs):
            w.charge('rows',L[i].bit_count())
            if not any(A[i][j][a]&R[j]for a in indices(L[i])):
                low[i].append(j)
                certain.add((i,j))
        lo=size(scc(low))
        if not sets or max(sets)[0]<=lo:
            a,b=count(L),count(R)
            if a*b:out[lo]+=a*b
            return
        _,events=max(sets)
        nbr=defaultdict(list)
        for i,j in events:
            if (i,j)not in certain:
                nbr[0,i].append(j)
                nbr[1,j].append(i)
        choice=None
        D=(L,R)
        for (side,i),near in nbr.items():
            U,V=D[side],D[1-side]
            if U[i].bit_count()<=1:continue
            groups=defaultdict(int)
            w.charge('class',U[i].bit_count()*len(near))
            for a in indices(U[i]):
                sig=tuple(A[i][j][a]&V[j]for j in near)
                groups[sig]|=1<<a
            if len(groups)<2:continue
            key=len(near),-len(groups),len(A[i]),-i,-side
            if choice is None or choice[0]<key:choice=key,side,i,groups
        assert choice
        w.charge('split',1)
        key,side,i,groups=choice
        for mask in groups.values():
            S=D[side]
            T=g.close(S[:i]+(mask,)+S[i+1:],[i])
            if not T:continue
            K={v for v in live if T[v[0]]>>v[side+1]&1}
            w.charge('restrict',len(live)+sum(len(live[v])for v in K))
            sub={v:[z for z in live[v]if z in K]for v in live if v in K}
            if side:rec(L,T,sub)
            else:rec(T,R,sub)
    rec(P,Q,envelope(P,Q,A,w))
    assert sum(out.values())==count(P)*count(Q)
    return out
if __name__=='__main__':
    S,A,g,X,B,w=real(sys.argv[1:])
    L,R=sorted(partition(S,A,w),key=lambda Q:not inside(X[0],Q))
    total=Counter()
    for P,Q in [(L,L),(R,R),(L,R)]:
        try:ans=histogram(g,P,Q,w)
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
