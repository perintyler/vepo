from fix595 import *

def negate(dag):
    @cache
    def neg(u):
        if u<2:return 1-u
        i,l,h=dag.nodes[u]
        return dag.make(i,neg(l),neg(h))
    return neg

def groups(M):
    L=[]
    for row in sorted(M):
        scope=set(row)
        rows=[row]
        rest=[]
        for S,R in L:
            if scope.isdisjoint(S):rest.append((S,R))
            else:
                scope.update(S)
                rows+=R
        L=rest+[(scope,rows)]
    return L
def guard(dag,B,p):
    H=defaultdict(int)
    for D,V in cores():
        u=1
        for j in sorted(D):
            for t in p.chunks[j][2:4]:
                u=dag.apply(u,B.get(t,0))
        V=tuple(sorted(V))
        H[V]=dag.apply(H[V],u,True)
    return H
def charge(dag,F,H,W,w):
    M={}
    neg=negate(dag)
    for row,u in sorted(H.items()):
        for j in row:
            u=dag.apply(u,neg(F.get(j,0)))
        if u:M[row]=u
    out=dict(F)
    for iteration in range(300):
        incident=defaultdict(list)
        for r in M:
            w.charge('index',len(r))
            for j in r:incident[j].append(r)
        drop=None
        for j in sorted({j for r in M for j in r},key=lambda j:(-W[j],j)):
            L=incident[j]
            w.charge('dom',sum(map(len,L)))
            if (j,) in L:continue
            alt={min((i for i in r if i!=j),key=lambda i:W[i]) for r in L}
            if sum(W[i] for i in alt)<W[j]:
                drop=j
                break
        if drop is not None:
            Q=defaultdict(int)
            for r,u in M.items():
                s=tuple(i for i in r if i!=drop)
                Q[s]=dag.apply(Q[s],u,True)
            M=Q
            w['drop']+=1
            continue
        units={r[0]:v for r,v in M.items() if len(r)==1}
        if not units:break
        w['units']+=len(units)
        for j,v in units.items():out[j]=dag.apply(out.get(j,0),v,True)
        Q={}
        for r,u in M.items():
            for j in r:
                if j in units:u=dag.apply(u,neg(units[j]))
            if u:Q[r]=u
        M=Q
    else:raise OverflowError()
    neg.cache_clear()
    print('uncovered',len(M),len(dag.nodes),len(dag.ops))
    G=groups(M)
    print('components',len(G),sorted([(len(S),len(R),len({M[row] for row in R})) for S,R in G],reverse=True)[:10])
    for S,R in G:
        J=sorted(S)
        roots=sorted({M[r] for r in R})
        ids=[roots.index(M[r]) for r in R]
        cells=Work()
        @cache
        def rec(U):
            w.charge('tuple',1,200000)
            cells.charge('entries',len(U)+len(J),400000)
            w.charge('entries',len(U)+len(J))
            w['peak']=max(w['peak'],cells['entries'])
            k=min(dag.nodes[u][0] for u in U)
            if k>dag.n:
                w.charge('covers',1)
                value,c,P=hit([r for j,r in zip(ids,R) if U[j]],W,w)
                if c>1:w['tied']+=1
                return tuple(int(j in P) for j in J)
            def co(t):
                return rec(tuple(dag.nodes[u][t] if dag.nodes[u][0]==k else u for u in U))
            return tuple(dag.make(k,a,b) for a,b in zip(co(1),co(2)))
        A=rec(tuple(roots))
        rec.cache_clear()
        for j,u in zip(J,A):out[j]=dag.apply(out.get(j,0),u,True)
    return out
def instance():
    p,D,A,rows,dag,B=derived()
    dag.ops.clear()
    dag,B=compact(dag,B)
    T,W,b=price(p)
    F={t-pay:u for t,u in B.items() if pay<=t<TRUE}
    H=guard(dag,B,p)
    return p,D,A,rows,dag,B,T,W,b,F,H
def lower():
    p,D,A,rows,dag,B,T,W,b,F,H=instance()
    w=Work()
    try:P=charge(dag,F,H,W,w)
    finally:print('work',dict(w),len(dag.nodes),len(dag.ops))
    print('payments',len(P),len(set(P.values())),sum(v==1 for v in P.values()),sum(v!=0 for v in P.values()))
    return p,D,A,rows,dag,B,T,W,b,F,H,P

if __name__=='__main__':lower()
