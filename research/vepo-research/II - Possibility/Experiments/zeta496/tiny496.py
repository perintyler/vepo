from zeta496 import *
rng=Random(496)
L=Work()
for it in range(200):
    s=rng.randint(1,31)
    P=[{m:rng.choice([-3,-1,1,3]) for m in subsets(s) if rng.random()<.35} for i in range(4)]
    d=Layout(L)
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
# Two file switches. Incident cost difference 1-2*y.
r={0:1,1:-2}
transform(r,1,1,L)
assert r=={0:1,1:-1}
r={z:min(0,v) for z,v in r.items()}
transform(r,1,-1,L)
assert r=={0:0,1:-1}
print('clipping')
class Plain(Layout):
    def choose(self,C):return 0,0,0
    def stronger(self,C,depth):return 0,0
for it in range(100):
    s=rng.randint(1,63)
    P=[{m:rng.choice([-3,-1,1,3]) for m in subsets(s) if rng.random()<.35} for i in range(5)]
    d=Plain(L)
    C=d.fees(P)
    z,a=d.optimize(C)
    assert z==min(measure(convert(P,x,L),L)[0] for x in subsets(s))==measure(convert(P,a,L),L)[0]
print('unreduced',dict(L))
