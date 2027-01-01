from cross602 import *
def project(dag,Q,S):
    @cache
    def rec(u):
        if u<2:return u
        i,l,h=dag.nodes[u]
        if S>>(i-1)&1:return rec(l)
        return dag.make(i,rec(l),rec(h))
    H=Counter()
    for u,a in Q.items():H[rec(u)]+=a
    rec.cache_clear()
    return {u:a for u,a in H.items() if u>=2 and a}
def parts(dag,Q,D,n):
    S=0
    w=Work()
    for iteration in range(60):
        L=factors(dag,Q)
        T,F=L[0]
        if T.bit_count()<=n:return S,L
        G={i:0 for i in bits(T)}
        for u in F:
            for i in bits(dag.supports[u]):G[i]|=dag.supports[u]
        j=max(G,key=lambda i:G[i].bit_count())
        print('drop',T.bit_count(),D[j],G[j].bit_count(),len(L))
        S|=1<<j
        Q=project(dag,Q,1<<j)
    raise OverflowError()
if __name__=='__main__':
    p,D,dag,b,Q,ix=read()
    S,L=parts(dag,Q,D,12)
    print([(t.bit_count(),len(H)) for t,H in L if t.bit_count()>1])
