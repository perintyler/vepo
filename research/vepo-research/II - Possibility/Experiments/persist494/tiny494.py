from persist494 import *
rng=Random(493)
L=Work()
for it in range(200):
    s=rng.randint(1,31)
    P=[{m:rng.choice([-3,-1,1,3]) for m in subsets(s) if rng.random()<.35} for i in range(4)]
    d=Solver(L)
    C=d.fees(P)
    costs={}
    for x in subsets(s):
        costs[x]=measure(convert(P,x,L),L)[0]
        assert costs[x]==sum(w*d.truth(q,x) for q,w in C.items())
    z,a=d.search(C)
    assert z==min(costs.values())==costs[a]
print(200,dict(L))
