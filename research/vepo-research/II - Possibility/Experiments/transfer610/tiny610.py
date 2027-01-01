from reduce610 import *
from cost600 import read
p,D,dag,b,Q,ix=read()
K,n,D0,C,A,z,T,W,rows,units,d,B=fresh()
S=set(D0)&set(D)
x=sum(1<<i for i,j in enumerate(D) if j in S)
a=[0,1]
for i,l,h in dag.nodes[2:]:a.append(a[h] if x>>(i-1)&1 else a[l])
assert b+sum(v*a[u] for u,v in Q.items())==ix.loss
print('free',len(S))
w=Work()
rng=Random(610)
for trial in range(14):
    d=Diagram(8)
    Q={(0,i+1):d.literal(i%8+1) for i in range(36)}
    W=[79]+[rng.randint(1,10) for _ in range(36)]
    X=optimize(d,Q,{},W,w)
    for x in range(256):
        paid={i for i,u in X.items() if next(values(d,[u],x))}
        req={i+1 for i in range(36) if x>>(i%8)&1}
        assert 0 in paid or req<=paid
        assert sum(W[i] for i in paid)==min(79,sum(W[i] for i in req))
    assert w['pivots']==trial+1
for trial in range(100):
    d=Diagram(7)
    T={d.cube(k,k&rng.randrange(128)):rng.randint(-10,10) for k in rng.sample(range(128),15)}
    u=cheaper(d,Counter(T),w)
    for x in range(128):
        assert next(values(d,[u],x))==(sum(v*a for v,a in zip(values(d,T,x),T.values()))<0)
print('tiny',dict(w))
