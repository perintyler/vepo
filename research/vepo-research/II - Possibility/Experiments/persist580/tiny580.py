from persist580 import *
from random import Random
r=Random(580)
w=Work()
A={1:True,2:False}
rows=[(1,2)]
assert fire(deps(A,rows,[]),{2},w)=={2}
assert fire(deps(A,rows,[{1,2}]),{2},w)=={1,2}
cases=checks=0
for _ in range(120):
    V=set(range(1,8))
    costs={j:r.randint(1,5) for j in [5,6,7]}
    C=[tuple(r.choice([i,-i]) for i in r.sample(range(1,5),r.randint(1,3))) for q in range(3)]
    for j in costs:
        C.extend([(r.choice([i,-i]),j) for i in r.sample(range(1,5),2)])
    val=lambda a:sum(costs[j] for j in costs if a[j])
    models=[]
    for b in product([True,False],repeat=7):
        m=dict(zip(sorted(V),b))
        if all(satisfies(c,m) for c in C):models.append(m)
    if not models:continue
    x=min(models,key=val)
    G=deps(x,C,[set(costs)])
    D=[r.choice([i,-i]) for i in range(1,5)]
    S=fire(G,{abs(j) for j in D if x[abs(j)]!=(j>0)},w)
    cases+=1
    for m in models:
        z={i:m[i] if i in S else x[i] for i in V}
        assert all(satisfies(c,z) for c in C) and val(z)<=val(m)
        assert all(m[abs(t)]!=(t>0) or z[abs(t)]==(t>0) for t in D)
        checks+=1
print('checked',cases,checks,dict(w))
