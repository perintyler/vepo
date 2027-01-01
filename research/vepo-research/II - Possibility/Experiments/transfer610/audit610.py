from reduce610 import *
from cost600 import read
from verify598 import zero
from scalar_costs import Scalar
def main():
    D,d,X,b,P,W,H=loop()
    p,N,g,z,Q,ix=read()
    S=sorted(set(N)&set(D))
    print('population',len(D),len(N),len(S),len(set(N)|set(D)))
    v=Diagram(len(S))
    def restrict(ids,dag):
        labels={j:i+1 for i,j in enumerate(S)}
        M=[0,1]
        for i,l,h in dag.nodes[2:]:
            j=ids[i-1]
            M.append(v.make(labels[j],M[l],M[h]) if j in labels else M[l])
        return M
    U=Counter({1:b-z})
    T=Counter()
    a=restrict(D,d)
    for j,u in P.items():
        U[a[u]]+=W[j]
        T[u]+=W[j]
    a=restrict(N,g)
    for u,loss in Q.items():U[a[u]]-=loss
    w=Work()
    assert zero(v,U,w)
    print('identical',len(U),len(v.nodes),dict(w))
    C=cached()[2]
    def check(x):
        A={j:bool(u) for j,u in zip(X,values(d,X.values(),x))}
        assert all(satisfies(r,A) for r in C)
        score=b+sum(W[j] for j,u in zip(P,values(d,P.values(),x)) if u)
        assert score==cost(p,A)
        present=labels(p.chunks,A)
        kept=sum(1<<i for i,j in enumerate(D) if present[j])
        assert x&kept==x
        w.charge('direct',2*len(p.chunks)+len(C))
        return score,kept
    for x in [0,(1<<len(D))-1]:
        u,k=check(x)
        print('score',x.bit_count(),u/p.a.total,k.bit_count())
    rng=Random(610)
    s=Scalar(d,T,b,w)
    for x in [1<<i for i in range(len(D))]+[rng.getrandbits(len(D)) for _ in range(48)]:
        assert s.evaluate(x)==check(x)[0]
    for k in range(18):
        gains=[p.a.total*p.chunks[j][4]*(1 if not k else rng.randrange(5)) for j in D]
        val,x=s.choose(gains,0)
        score,t=check(x)
        assert score-sum(gains[i] for i in bits(t))==val
        if not k:print('unit',score/p.a.total,x.bit_count(),t.bit_count())
    print('verified',dict(w))
if __name__=='__main__':main()
