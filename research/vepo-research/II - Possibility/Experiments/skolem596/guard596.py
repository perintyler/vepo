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
    for r in sorted(M,key=len):
        for a in M:
            if len(a)<len(r) and set(a)<=set(r):
                M[r]=dag.apply(M[r],neg(M[a]))
    M={r:u for r,u in M.items() if u}
    print('rows',len(M),len(dag.nodes),len(dag.ops),sorted([(len(S),len(R)) for S,R in groups(M)],reverse=True)[:6])
    def rec(R,ctx,depth):
        w.charge('nodes',1,200000)
        w['depth']=max(w['depth'],depth)
        w.charge('inspect',len(R))
        unknown=Counter()
        U=[]
        for r in R:
            a=M[r]
            if not dag.apply(ctx,a):continue
            if not dag.apply(ctx,neg(a)):U.append(r)
            else:unknown[a]+=1
        if not unknown:
            w.charge('covers',1)
            value,c,P=hit(U,W,w)
            if c>1:w['tied']+=1
            return {j:1 for j in P}
        G=groups(U+[r for r in R if M[r] in unknown])
        if len(G)>1:
            out={}
            for S,Q in G:out.update(rec(Q,ctx,depth+1))
            return out
        f=max(unknown,key=lambda a:(unknown[a],-dag.supports[a].bit_count()))
        y=rec(G[0][1],dag.apply(ctx,f),depth+1)
        n=rec(G[0][1],dag.apply(ctx,neg(f)),depth+1)
        return {j:dag.apply(dag.apply(y.get(j,0),f),dag.apply(n.get(j,0),neg(f)),True) for j in y.keys()|n.keys()}
    out=dict(F)
    for S,R in groups(M):
        for j,u in rec(R,1,0).items():out[j]=dag.apply(out.get(j,0),u,True)
    neg.cache_clear()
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
