from chain811 import *
from random import Random
rng=Random(811)
for _ in range(300):
    n=rng.randrange(2,9)
    c=[rng.choice([-1,1])*i for i in range(1,n+1)]
    rows,end=chain(c,n+1)
    for bits in product([0,1],repeat=n):
        signs={i if b else -i for i,b in enumerate(bits,1)}
        count=0
        for aux in product([0,1],repeat=end-n-1):
            active=signs|{i if b else -i for i,b in enumerate(aux,n+1)}
            count+=all(active.intersection(row) for row in rows)
        assert count==bool(signs.intersection(c))
n=150
rows,end=chain(range(1,n+1),n+1)
terms=[(list(map(abs,r)),[INF if m==sum(1<<i for i,t in enumerate(r) if t<0) else 0 for m in range(1<<len(r))]) for r in rows]
w=Budget()
assert solve({i:i for i in range(1,end)},set(),[],0,terms,w)=={0:2**n-1}
print("300 signed clauses and 150-way OR",dict(w))
