from signed640 import *
def joint(V,F,q,w,h,ordering=0,cut=3):
    C=simplify_prices(normalize(F),[],w)[0]
    T=[]
    H=set()
    for c in C:
        if len(c)<=cut:T.append(c)
        else:
            i=max(V)+1+len(H)
            H.add(i)
            T.extend((-i,-t) for t in c)
    X=V|H
    O=order(X,T,w)
    U=q.U if q else set()
    elim=[i for i in O if i not in U]
    freq=Counter(abs(t) for r in T for t in r)
    N=(sorted(elim,key=lambda t:(-freq[t],t)) if not ordering else list(reversed(elim)))+sorted(U)
    m=len(elim)
    rank={t:i for i,t in enumerate(N)}
    by={i:j for j,i in enumerate(elim)}
    pool=defaultdict(list)
    dag=Limited(w)
    def add(R,z):
        j=min((by[t] for t in R if t in by),default=m)
        pool[j].append((R,z))
    for c in T:
        z=ZERO
        for x in sorted(c,key=lambda t:-rank[abs(t)]):
            i=rank[abs(x)]
            z=dag.mk(i,z,ONE) if x>0 else dag.mk(i,ONE,z)
        add(scope(c),z)
    for i in sorted(H):add({i},dag.mk(rank[i],ONE,(-1,0)))
    nextgc=65000
    for j,t in enumerate(elim):
        w['step']=j
        z=ONE
        mask=set()
        for R,edge in sorted(pool.pop(j,[]),key=lambda z:len(z[0])):
            z=dag.apply(True,z,edge)
            mask.update(R)
        mask.discard(t)
        add(mask,dag.remove(z,rank[t]))
        if len(dag.nodes)>nextgc or len(dag.memo)>180000:
            dag.collect(pool)
            nextgc=min(145000,len(dag.nodes)+50000)
    edges=[edge for R,edge in pool[m]]
    if q is None:
        assert not any(i for x,i in edges)
        return prod(x for x,i in edges)
    out=classify(q,N,m,dag,edges,h)
    out={k:v for k,v in out.items() if v}
    assert out and all(z and z[2]>=0 and v>0 for z,v in out.items())
    return out
if __name__=='__main__':
    for p,V,F,G,D in each():
        gc.collect()
        w,h=Work(),Work()
        try:
            q=observed(V,F,G,D,Work())
            result=joint(V,F,q,w,h)
            print('result',*p,'joint',result)
        except (OverflowError,RecursionError) as exc:print('limit',*p,'joint',str(exc))
        print('work',*p,'joint',dict(w),dict(h))
