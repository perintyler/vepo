from itertools import combinations,product
from routing import Routing

units=pairs=tests=batches=unsafe=0
def verify(T,E):
    global units,pairs,tests,batches,unsafe
    tests+=1
    assert units+1+27+27**2<=750000
    g=Routing(T,E)
    def valid(p):
        for i in range(len(p)):
            for _ in p:
                if i is None:break
                i=T[i][p[i]]
            if i is not None:return False
        return True
    V=list(product(range(3),repeat=3))
    V={p for p in V if valid(p)}
    units+=1+27+len(V)**2
    pairs+=len(V)**2
    links={p:set() for p in V}
    for p,q in product(sorted(V),repeat=2):
        D=[i for i in range(3) if p[i]!=q[i]]
        if any(tuple(sorted((p[i],q[i]))) not in E[i] for i in D):continue
        if len(D)==1:links[p].add(q)
        b=g.batch(p,q)
        batches+=1
        assert sorted(b.order)==D
        r=list(p)
        for i in b.order:
            r[i]=q[i]
            assert tuple(r) in V
        ok=all(x in V for x in product(*zip(p,q)))
        assert b.independent==ok
        unsafe+=not ok
    for p in sorted(V):
        H={p}
        for _ in V:H|=set.union(*(links[x] for x in H))
        C=g.component(p)
        assert H=={q for q in V if all(s in a for s,a in zip(q,C))}
E=list(combinations(range(3),2))
T=tuple(tuple([None]+[j for j in range(3) if i!=j]) for i in range(3))
for m in product(range(8),repeat=3):
    verify(T,tuple(tuple(e for j,e in enumerate(E) if b>>j&1) for b in m))
for x in product(range(3),repeat=3):
    verify(tuple((None,T[i][1],T[i][j]) for i,j in enumerate(x)),(((0,1),(1,2)),)*3)
print(tests,pairs,batches,unsafe,'units with replay',2*units)
