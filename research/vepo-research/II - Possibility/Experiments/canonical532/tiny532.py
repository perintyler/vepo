from canonical532 import *
from itertools import product
rng=Random(532)
w=Work()
unique=worlds=full=0
for _ in range(500):
    n=rng.randint(1,8)
    S=set(range(1,n+1))
    d=Diagram(n)
    V={1:1}
    for i in range(2,n+1):
        j=rng.randrange(1,i)
        V[i]=d.apply(V[j],d.literal(rng.choice([j,-j])))
    F=[tuple(j*rng.choice([-1,1]) for j in rng.sample(sorted(S),rng.randint(1,min(n,4)))) for i in range(rng.randrange(15))]
    steps,live=plan(S,F,d,V,w,True)
    out={}
    for x in product([False,True],repeat=n):
        X=dict(zip(sorted(S),x))
        if not all(holds(c,X) for c in F):continue
        worlds+=1
        Y=normalize(d,V,steps,X)
        assert all(holds(c,Y) for c in F) and normalize(d,V,steps,Y)==Y
        key=lambda X:tuple((i,X[i]) for i in sorted(S) if i in live or read(d,V[i],X))
        assert key(X)==key(Y)
        assert out.setdefault(key(X),Y)==Y
    unique+=len(out);full+=not live
d=Diagram(2)
assert plan({1,2},[(1,-2),(-1,2)],d,{1:0,2:0},w,True)[1]=={1,2}
print(worlds,unique,full,dict(w))
