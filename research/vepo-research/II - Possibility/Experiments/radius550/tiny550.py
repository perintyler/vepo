from radius550 import *
from random import Random
rng=Random(550)
w=Work()
for trial in range(250):
    n=rng.randint(1,7)
    ids=set(range(1,n+1))
    F=[('p',i,TRUE,i,rng.randint(1,7),0) for i in ids]
    for j in range(rng.randrange(4)):
        F.append(('q',j,rng.choice(sorted(ids)),rng.choice(sorted(ids)),rng.randint(1,7),0))
    R=[tuple(-i for i in rng.sample(sorted(ids),min(2,n))) for _ in range(rng.randrange(6))]
    X=[x for bits in product([False,True],repeat=n) for x in [dict(enumerate(bits,1))] if all(satisfies(c,x) for c in R)]
    D=[max(dist(F,x,y) for y in X) for x in X]
    parts=list(local(split(ids,R,F),F,{},[],w))
    assert len(X)==prod(z[0] for z in parts)
    assert max(D)==sum(z[1] for z in parts)
    assert min(D)==sum(z[2] for z in parts)
    assert D.count(min(D))==prod(z[3] for z in parts)
print(dict(w))
