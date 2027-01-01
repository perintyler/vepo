from basis492 import *
rng=Random(492)
L=Work()
for it in range(80):
    s=rng.randint(1,31)
    P=[{m:rng.choice([-2,-1,1,2]) for m in subsets(s) if rng.random()<.4} for i in range(4)]
    F=discover(P,L)
    G=factors(F,L)
    z,a=solve(G,L)
    values={}
    for x in subsets(s):
        Q=convert(P,x,L)
        values[x]=measure(Q,L)[0]
        assert values[x]==sum(fee(m,r,x) for m,r in F.items())
        def val(r,y):return sum(w for k,w in r.items() if k&y==k)
        for y in subsets(s):
            assert all(val(p,y)==val(q,y^x) for p,q in zip(P,Q))
    assert z==min(values.values())==values[a]
assert convert([{3:1}],1,L)==[{2:1,3:-1}]
assert convert([{1:1,3:-1}],2,L)==[{3:1}]
print(80,dict(L))
