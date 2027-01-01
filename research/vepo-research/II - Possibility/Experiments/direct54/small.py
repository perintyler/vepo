from oracle import *
from itertools import product
import random
rng=random.Random(5401)
budget=Counter()
for i in range(500):
    a,b=([rng.randrange(3) for _ in range(rng.randrange(40))] for _ in (0,1))
    row=[0]*(1+len(a))
    for x in b:
        new=[0]
        for j,y in enumerate(a):
            new.append(max(row[j]+(x==y),new[-1],row[j+1]))
        row=new
    budget['cells']+=len(a)*len(b)
    assert budget['cells']<=2000000
    for cap in (0,20000000):
        assert distances(a,b,Counter(hunt=cap))==len(a)+len(b)-2*row[-1]
for i in range(100):
    n=2+i%5
    costs={j:[rng.randrange(60) for _ in range(rng.randrange(1,4))] for j in range(n)}
    dom={p:(1<<len(x))-1 for p,x in costs.items()}
    cond=tuple(tuple(sorted((k,rng.randint(1,dom[k])) for k in rng.sample(range(n),rng.randint(1,min(3,n))))) for _ in range(rng.randrange(1,10)))
    stats=Counter()
    ans=count(dom,cond,costs,stats)
    expected=Counter()
    for x in product(*(range(len(row)) for row in costs.values())):
        budget['masks']+=1
        assert budget['masks']<=50000
        if all(any((1<<x[j])&~s for j,s in box) for box in cond):
            expected[sum(costs[j][k] for j,k in enumerate(x))]+=1
    if not expected: assert not ans
    else:
        m=min(expected)
        assert ans==(sum(expected.values()),m,[expected[m+j] for j in range(33)])
print(budget)
