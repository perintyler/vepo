from geodesic258 import *

def loss(a,b,u,v):
    return (a!=u)+(u!=v)+(v!=b)-(a!=b)

def close(D,H,w):
    g=Graph.__new__(Graph);g.w=w;g.A=H
    return g.close(tuple(D),list(range(len(D))))

def synth(L,R,A,V,D,H,w,cost=loss):
    opts=[]
    keys=[]
    price=[]
    ids=[{}for _ in L]
    for i,m in enumerate(D):
        c={}
        for a,b in product(indices(L[i]),indices(R[i])):
            row={k:cost(a,b,*V[i][k])for k in indices(m)}
            w.charge('costs',len(row))
            p=c[a,b]=min(row.values())
            ids[i][a,b]=len(keys)
            keys.append((i,a,b))
            opts.append(sum(1<<k for k,t in row.items()if t==p))
        price.append(c)
    E=[{}for _ in opts]
    for t,(i,a,b)in enumerate(keys):
        for j,T in A[i].items():
            if i>=j or all(not D[j]&~H[i][j][k]for k in indices(opts[t])):continue
            for pair in product(indices(L[j]&T[a]),indices(R[j]&T[b])):
                z=ids[j][pair]
                w.charge('cmp',opts[t].bit_count())
                if any(opts[z]&~H[i][j][k]for k in indices(opts[t])):
                    E[t][z]=H[i][j]
                    E[z][t]=H[j][i]
                    w.charge('links',2,250000)
    todo=[tuple(opts)]
    while todo:
        w.charge('steps',1,200000)
        X=close(todo.pop(),E,w)
        if not X:continue
        pick=None
        for i,m in enumerate(X):
            if m.bit_count()<2:continue
            w.charge('probe2',len(E[i])*m.bit_count())
            degree=sum(any(X[j]&~T[a]for a in indices(m))for j,T in E[i].items())
            if degree and (not pick or degree>pick[0]):pick=degree,i
        if not pick:
            sol=[(m&-m).bit_length()-1 for m in X]
            for i,G in enumerate(E):
                assert all(T[sol[i]]>>sol[j]&1 for j,T in G.items())
            return price,{key:sol[i]for i,key in enumerate(keys)}
        i=pick[1]
        for k in indices(X[i]):todo.append(X[:i]+(1<<k,)+X[i+1:])
        assert len(todo)*len(X)<1500000
    return price,None

def policies(L,R,A,w,cost=loss):
    V,D,H=paired(L,R,A,w,True)
    C=close(D,H,w)
    if not C:return
    pivots=sorted([i for i,x in enumerate(L)if not x&R[i] and len({V[i][k][1]for k in indices(C[i])})>1],key=lambda i:-len(A[i]))
    for i in [None]+pivots:
        cases=[]
        masks=[None]if i is None else sorted({V[i][k][1]for k in indices(C[i])})
        for m in masks:
            P=list(C)
            if i!=None:P[i]=sum(1<<k for k in indices(C[i])if V[i][k][1]==m)
            U=close(P,H,w)
            if U:
                c,r=synth(L,R,A,V,U,H,w,cost)
                cases.append((m,c,r,U))
        yield i,cases,V,H
        if cases and all(r for m,c,r,U in cases):break

def scope(cases):
    return {i for _,cost,_,_ in cases for i,c in enumerate(cost)if len(set(c.values()))>1}

if __name__=='__main__':
    S,A,L,R=inputs252()
    w=Work()
    for i,cases,V,H in policies(L,R,A,w):
        print('pivot',i,'scope',sorted(scope(cases)),w)
        for m,c,r,U in cases:
            print('mask',m,'proof',bool(r),'nonzero',[(j,dict(Counter(t.values())))for j,t in enumerate(c)if any(t.values())])
