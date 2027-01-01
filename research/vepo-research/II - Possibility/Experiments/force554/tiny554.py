from force554 import *
from random import Random
rng=Random(552)
w=Work()
for trial in range(400):
    n=rng.randint(1,8)
    cost=[(rng.randint(-30,10),rng.randint(1,20)) for _ in range(n)]
    forbidden=[]
    for i in range(rng.randrange(15)):
        s=rng.randint(1,(1<<n)-1)
        v=rng.randint(1,(1<<n)-1)&s
        if v:forbidden.append((s,v))
    def oracle(z):
        for s,m in forbidden:
            if z&s==m:return frozenset(i for i in range(n) if s>>i&1)
        return {}
    curve,Q=sweep(cost,oracle,w)
    lines=[(sum(a for i,(a,b) in enumerate(cost) if z>>i&1),sum(b for i,(a,b) in enumerate(cost) if z>>i&1),z) for z in range(1<<n) if oracle(z)=={}]
    for k,(t,a,b,z,m) in enumerate(curve):
        assert (a,b,z) in lines
        sample=(t+curve[k+1][0])/2 if k+1<len(curve) else t+1
        for u,v,y in lines:
            if u+v*sample==a+b*sample:
                assert ((z^y)&~m)==0
        assert a+t*b==min(x+t*y for x,y,h in lines)
        if k+1<len(curve):
            t=curve[k+1][0]
            assert a+t*b==min(x+t*y for x,y,h in lines)
        else:assert b==0
print(dict(w))
family=[tuple(map(int,s)) for s in ['0000','1000','0110','1101','1111']]
weights=[1,3,1,10]
cost=[(w*(5-2*sum(x[j] for x in family)),w) for j,w in enumerate(weights)]
masks={sum(b<<j for j,b in enumerate(x)) for x in family}
L,Q=sweep(cost,lambda z:{} if z in masks else frozenset(range(4)),Work())
print('challenge',L)
assert [z for _,a,b,z,m in L]==[6,1,0] and L[1][0]==Fraction(1,3)
for t,c in [(Fraction(0),6),(Fraction(1,10),1)]:
    vals={z:sum(a+5*t*b for i,(a,b) in enumerate(cost) if z>>i&1) for z in masks}
    assert vals[c]<min(v for z,v in vals.items() if z!=c)
# Equal slope and intercept, and a tie only at a boundary
L,Q=sweep([(-1,1),(-1,1)],lambda z:frozenset([0,1]) if z==3 else {},Work())
assert L[0][4]==3 and L[-1][4]==0
print('tied',L)
