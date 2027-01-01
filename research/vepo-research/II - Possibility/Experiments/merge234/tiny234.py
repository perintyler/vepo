from merge234 import *
from itertools import product,combinations
from front233 import explicit
rng=Random(234)
w=Work()
extra=cnt=0
for it in range(128):
    d=rng.randint(1,5)
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(1,d)for i in range(j)if i==0 or rng.randrange(3)==0])
    s=[rng.randint(1,3)for _ in range(d)]
    A=[tuple(rng.randint(-4,4)if i==0 or not g.succ[1<<i] else rng.randint(0,4)for i in range(d))for _ in range(3)]
    I=[x for x in range(1<<d)if all(not g.pred[b]&~x for b in bits(x))]
    tables=[{x:sum(r[i]for i in g.ids if x>>i&1)for x in I}for r in A]
    ok=compatible(g,g.universe,w)
    good=True
    for a in I:
        for b in I:
            if a&~b:continue
            cnt+=1
            J=[x for x in I if not a&~x and not x&~b]
            top=[max(t[x]for x in J)for t in tables]
            good &= any([t[x]for t in tables]==top for x in J)
    test=all(ok(a,b)for a,b in combinations(A,2))
    assert test==good
    extra+=test and any(x*y<0 for a,b in combinations(A,2)for x,y in zip(a,b))
    if d<=4:
        direct=True
        for x,y,z in product(I,repeat=3):
            w.charge('triples',1)
            v=tables[0][x]+tables[1][y]+tables[2][z]
            direct &= any(sum(t[p]for t in tables)>=v for p in I if not (x&y&z)&~p and not p&~(x|y|z))
        assert direct==good
    cls=groups(A,ok)
    Z=[[sum(A[t][i]for t in z)for i in g.ids]for z in cls]
    front=lambda Q:{c:v for c,(v,p)in explicit(s,Q,I,0,len(Q)-1,w).items()}
    assert front(A)==front(Z)
print(cnt,extra,w)
