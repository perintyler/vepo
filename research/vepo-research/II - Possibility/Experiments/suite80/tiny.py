from encode import *
rng=random.Random(8001)
def check(pr,targets):
    donors=plan([pr]+targets)
    if donors is None:return False
    rows=[select(pr,donors,i) for i in range(math.prod(map(len,pr)))]
    assert len(set(rows))==len(rows)
    for t in targets:
        for query in product(*t):
            v=locate(pr,donors,query)
            assert all(1<<i&m for i,m in zip(rows[v],query))
    return True
for _ in range(100):
    m=rng.randint(2,5)
    dom=(1<<m)-1
    part=rng.randint(1,dom-1)
    p=[[1<<i for i in range(m)],[part,dom^part],[3]]
    z=rng.randint(1,dom-1)
    assert check(p,[[[dom],[z,dom^z],[3]],[[dom],[dom],[1,2]]])
primary=[[7,8],[1,2]]
others=[[[i,7^i,8],[3]] for i in (1,2,4)]
from itertools import combinations
def covers(batch):
    return all(any(a>>x&1 and b>>y&1 for x,y in batch) for t in [primary]+others for a,b in product(*t))
best=next(i for i in range(4,9) if any(covers(b) for b in combinations(product(range(4),range(2)),i)))
assert not check(primary,others) and best==5
print('small',100,'strict',4,best)
