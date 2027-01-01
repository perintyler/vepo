from itertools import combinations,product
from hidden import learn
from staircase import evaluate
from math import comb
for d,m in [(2,4),(3,4),(4,5)]:
    W=[tuple(int(i in low or i in high) for i in range(2*m))
       for low in combinations(range(m),1) for high in combinations(range(m,2*m),d-1)]
    assert len(W)==m*comb(m,d-1)
    logs=[]
    def choose(score):
        y=max(W,key=lambda x:evaluate(score,x))
        logs.append((score,y))
        return y
    r=learn([2]*(2*m),d,choose)
    assert r.blocks==(tuple(range(m)),tuple(range(m,2*m)))
    assert set(y for _,y in logs)==set(W)
    for victim in W:
        rest=[x for x in W if x!=victim]
        support=[i for i,b in enumerate(victim) if b]
        assert len(support)==d and all(not all(x[i] for i in support) for x in rest)
        assert len({x[:m] for x in rest})*len({x[m:] for x in rest})==len(W)
        assert any(y==victim for score,y in logs)
    victim=W[-1]
    z=learn([2]*(2*m),d,lambda p:max(W[:-1],key=lambda x:evaluate(p,x)))
    assert len(z.blocks)==1 and not z.accepts(victim)
    print(d,m,len(W),r.calls,r.rank,z.calls,z.rank)
