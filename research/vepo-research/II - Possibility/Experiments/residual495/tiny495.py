from residual495 import *
rng=Random(493)
L=Work()
for it in range(200):
    s=rng.randint(1,31)
    P=[{m:rng.choice([-3,-1,1,3]) for m in subsets(s) if rng.random()<.35} for i in range(4)]
    d=Reduced(L)
    C=d.fees(P)
    costs={}
    for x in subsets(s):
        costs[x]=measure(convert(P,x,L),L)[0]
        assert costs[x]==sum(w*d.truth(q,x) for q,w in C.items())
    z,a=d.optimize(C)
    assert z==min(costs.values())==costs[a]
    for b in bits(s):
        R=d.fix(C,b,b)
        R.subtract(d.fix(C,b,0))
        if d.nonneg(R,4):assert all(costs[x|b]>=costs[x] for x in subsets(s^b))
print(200,dict(L))
