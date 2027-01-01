from direct679 import *
from types import SimpleNamespace
def small():
    rng=Random(679)
    V={1,2,3,4}
    grid=[dict(zip(sorted(V),z)) for z in product([False,True],repeat=4)]
    literal=lambda:rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    masks=0
    w=Work()
    for _ in range(350):
        x=rng.choice(grid)
        F={tuple(literal() for j in range(3)) for i in range(6)}
        D={i:(literal(),literal()) for i in range(3)}
        K=[(rng.randrange(2),(literal(),literal()),rng.randrange(1,8)) for i in range(7)]
        entries=[]
        for y in grid:
            if not valid(y,F) or labels(y,D)!=labels(x,D):continue
            z=frozenset(i for i in V if x[i]!=y[i])
            costs=[(p,n) for p,q,n in K if all(holds(x,t) for t in q)!=all(holds(y,t) for t in q)]
            entries.append(((len({p for p,n in costs}),sum(n for p,n in costs),len(z)),z))
        for c,m in entries:
            if not m or any(d!=c and all(i<=j for i,j in zip(d,c)) for d,z in entries):continue
            masks+=1
            a=SimpleNamespace(F=F,D=D,prices={i:q for i,(p,q,n) in enumerate(K)},K=K,reference={c:[m]})
            C,W=build(a,set())
            assert valid(x,C)
            assert all(any(all(holds(x,t) for t in s) for s in terms) for terms in W)
            assert close({i if x[i] else -i for i in V},sorted(C),W,w)
            assert lower(a,m,{TRUE}|{i if x[i] else -i for i in V})==c[1]

    print("verified",masks,dict(w))
if __name__=='__main__':small()
