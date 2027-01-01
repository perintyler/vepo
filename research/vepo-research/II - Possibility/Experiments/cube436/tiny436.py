from kernel436 import *
from itertools import permutations,product
L=Work()
r=Random(436)
tested=0
for _ in range(20):
    ts={}
    for n in (2,3):
        p=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(p,r.randint(1,2))) for _ in range(2)]
        A,B=[Counter({s:r.randint(1,15) for s in p if r.randrange(2)}) for _ in range(2)]
        ts[n]=Param(n,a,b,A,B,L)
    rows=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
    ss={n:Score(t,L) for n,t in ts.items()}
    x=[s for t in ts.values() for s,q in t.bits.items() if q&t.opt]
    r.shuffle(x)
    for d in {len(x),len(x)//2}:
        tail=x[len(x)-d:]
        free=r.sample(tail,min(4,d))
        z,y=insert(ss,a,b,x,d,free,L,10000)
        def check(t):
            return [s for s in t if s not in free]==[s for s in tail if s not in free]
        assert check(y[len(x)-d:])
        def value(path):
            return optimize(ss,path,[],a,b,L,10000)[0]
        good=[value(x[:len(x)-d]+list(p)) for p in permutations(tail) if check(p)]
        tested+=len(good)
        assert value(y)==min(good)
print(tested,dict(L))
