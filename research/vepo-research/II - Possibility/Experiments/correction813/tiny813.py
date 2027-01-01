from correction813 import *
from random import Random
rng=Random(813)
for _ in range(350):
    n=rng.randrange(1,9)
    k=rng.randrange(n+1)
    ids=list(range(1,n+1))
    def clause():
        return frozenset(i*rng.choice([-1,1]) for i in rng.sample(ids,rng.randrange(1,n+1)))
    rows={clause() for i in range(rng.randrange(20))}
    def models(cs,ids):
        for vals in product(*[(i,-i) for i in ids]):
            if all(c.intersection(vals) for c in cs):yield vals
    projected=resolve(rows,ids[k:],Budget())
    assert set(models(projected,ids[:k]))=={m[:k] for m in models(rows,ids)}
    lits=list(clause())
    gates=gate(lits,n+1)
    for bits in product([0,1],repeat=n):
        signs={v if b else -v for v,b in zip(ids,bits)}
        assert [s for s in (1,-1) if all(set(row)&(signs|{s*(n+1)}) for row in gates)]==[1 if set(lits)<=signs else -1]
print("350 existential projections and exact signed gate tables")
