from batch598 import *
from caller_rewards import Synthesis
from retention_proof import Certificate
from functools import cache
def verify(p,D,A,rows,dag,B,T,W,b,F,H,P,X):
    neg=negate(dag)
    def literal(t):
        return X[t] if t>0 else neg(X[-t])
    C=cached()[2]
    for c in C:
        assert reduce(lambda a,t:dag.apply(a,literal(t),True),c,0)==1
    for i,j in enumerate(D):
        for t in p.chunks[j][2:4]:
            assert not dag.apply(dag.literal(i+1),neg(literal(t)))
    for i,G in enumerate(T):
        u=0
        for c in G:
            y=1
            for t in c:y=dag.apply(y,neg(literal(t)))
            u=dag.apply(u,y,True)
        assert P.get(i,0)==u
    for row,u in H.items():
        for i in row:u=dag.apply(u,neg(P.get(i,0)))
        assert u==0
    for i,u in F.items():assert not dag.apply(u,neg(P.get(i,0)))
    print('universal',len(C),len(D),len(T),len(H),len(F),len(dag.nodes),len(dag.ops))
    d,Z=compact(dag,X|{pay+i:u for i,u in P.items()})
    print('selector',len(d.nodes),len(set(Z.values())),len(compact(dag,P)[0].nodes),len(compact(dag,X)[0].nodes))
    w=Work()
    rng=Random(598)
    tests=[0,(1<<len(D))-1]+[1<<D.index(i) for i in [924,1326,937,336,341]]+[sum(1<<D.index(i) for i in [924,j]) for j in [1591,1601,1605]]+[rng.getrandbits(len(D)) for _ in range(18)]
    for x in tests:
        y=active(dag,P,x)
        f=active(dag,F,x)
        Q=sorted(r for r in active(dag,H,x) if not f.intersection(r))
        v,c,h=hit(Q,W,w)
        z={j:bool(k) for j,k in zip(X,values(dag,X.values(),x))}
        score=b+sum(W[i] for i in y)
        assert score==cost(p,z)==b+v+sum(W[i] for i in f)
        assert all(satisfies(r,z) for r in C)
        if x in tests[:10]:print('sample',x.bit_count(),score/p.a.total,c)
    print('direct',len(tests),dict(w))
    return d,Z

def zero(dag,Q,w):
    def key(q):
        return tuple(sorted((u,a) for u,a in q.items() if a and u))
    @cache
    def test(q):
        w.charge('identity',1,100000)
        w.charge('terms',len(q),400000)
        if not q:return True
        k=min(dag.nodes[u][0] for u,a in q)
        if k>dag.n:return False
        lo=Counter()
        diff=Counter()
        for u,a in q:
            i,l,h=dag.nodes[u]
            if i!=k:lo[u]+=a
            else:
                lo[l]+=a
                diff[l]-=a
                diff[h]+=a
        return test(key(diff)) and test(key(lo))
    ans=test(key(Q))
    test.cache_clear()
    return ans

def compare(p,D,A,dag,P,W,b):
    _,_,C,J,_,ix,_=cached()
    doc=json.loads(Path('research/possibility/retention_proof.json').read_text())
    idx=Certificate(doc,set(ix.reference),C,p.chunks,p.a.total,Work())
    engine=Synthesis(SimpleNamespace(index=idx,clauses=C,newer=set(D),problem=p))
    first,second=engine.branches
    @cache
    def restrict(u):
        if u<2:return u
        i,l,h=dag.nodes[u]
        if D[i-1] not in second.domain:return restrict(l)
        return dag.make(i,restrict(l),restrict(h))
    def union(g):
        u=0
        for i in sorted((D.index(j)+1 for j in g),reverse=True):u=dag.make(i,u,1)
        return u
    Q=Counter({1:b-idx.loss})
    for j,u in P.items():Q[restrict(u)]+=W[j]
    gate=union(second.domain-first.domain)
    for branch in engine.branches:
        for g,a in branch.terms.items():
            u=union(g)
            if branch is first:
                Q[u]-=a
                Q[dag.apply(gate,u)]+=a
            else:Q[dag.apply(gate,u)]-=a
    w=Work()
    print('compare',len(engine.domain),len(Q),sum(a!=0 and u!=0 for u,a in Q.items()))
    assert zero(dag,Q,w)
    print('match',dict(w))
if __name__=='__main__':
    args=loop()
    p,D,A,rows,dag,B,T,W,b,F,H,P,X=args
    d,Z=verify(*args)
    compare(p,D,A,dag,P,W,b)
