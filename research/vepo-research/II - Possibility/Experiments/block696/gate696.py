from block696 import *
from copy import copy
A={290,300,301}
P={293,294,295,296,298,299}
L={197,2188,2189}|set(range(267,310))
H={304,2189}
def conditional(p,doc,x,V):
    w=Work()
    results={}
    for t in [-2189,2189]:
        q=copy(p)
        q.final=p.final|{(t,)}
        for R in subsets(A):
            out,work=solve(q,doc,x,V,R)
            for k,n in work.items():w.charge(k,n)
            print('gate',t,sorted(R),[(c,sorted(d),sorted(m)) for (c,d),m in sorted(out.items())])
            results[t,R]=out
    print('work',len(V),dict(w))
    return results
def check(p,doc,x):
    V=L-P
    res=conditional(p,doc,x,V)
    by={j for j,r in p.obs.items() if scope(r)&P}
    assert by=={i+39 for i in P}
    assert all(p.obs[i+39]==(-2189,i) and not x[i] for i in P)
    assert not by&p.callers.keys()
    assert all(p.chunks[i+39][0]==p.chunks[329][0] for i in P)
    for R in subsets(A):
        z=toggle(x,R)
        assert whole(z,P,p.base)
        for t,m in [(-2189,R),(2189,H)]:
            u=toggle(z,m)
            delta=frozenset(labels(z,p.obs)^labels(u,p.obs))
            price=(len({p.chunks[j][0] for j in delta}),sum(p.chunks[j][2] for j in delta),len(m))
            assert set(res[t,R])=={(price,delta)}
            assert delta.isdisjoint(p.callers.keys()|by)
            for c,d,mask in p.records:
                y=toggle(u,mask)
                assert whole(y,P,p.final)
                for j,r in p.obs.items():
                    a,b=truth(z,P,r),truth(y,P,r)
                    if j in by and t>0:assert a and b is None
                    elif j in delta|d:assert not a and not b and a!=b
                    else:assert a==b
    return res
if __name__=='__main__':
    p,doc=instance()
    check(p,doc,p.witness(p.anchor))
