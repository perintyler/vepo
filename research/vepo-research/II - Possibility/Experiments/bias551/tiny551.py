from bias551 import *
from random import Random
rng=Random(551)
w=Work()
valid=0
for j in range(300):
    n=rng.randint(2,7)
    C=[tuple(-i for i in rng.sample(range(1,n+1),rng.randint(2,min(n,4)))) for _ in range(rng.randrange(12))]
    X=[x for bits in product([False,True],repeat=n) for x in [dict(enumerate(bits,1))] if all(satisfies(c,x) for c in C)]
    N=len(X)
    F=[('p',i,TRUE,i,rng.randint(1,30),sum(x[i] for x in X)) for i in range(1,n+1)]
    d=rng.choice(X)
    V=[(objective(F,N,x),dist(F,x,d)) for x in X]
    u,v=min(V)
    if v==0 or V.count((u,v))>1:continue
    t=min(Fraction(a-u,v-b) for a,b in V if b<v)
    T,W,base=weighted(F,N,d,t)
    Q,lb,k,y=refine(C,T,W,w)
    assert lb+base==t.denominator*u+t.numerator*v
    assert sum(a+t*b==u+t*v for a,b in V)>=2
    assert min(a+2*t*b for a,b in V)<u+2*t*v
    valid+=1
print(valid,dict(w))
