from causal import Causal
from checkplan import Rings,evidence,violation
from itertools import product
from random import Random
from progress import _bits
rng=Random(217)
small=[tuple(i*s for i,s in enumerate(t,1) if s) for t in product((-1,0,1),repeat=2) if any(t)]
families=[[small[i] for i in _bits(mask)] for mask in range(1,1<<len(small))]
for _ in range(40):
    families.append([tuple(i*rng.choice([-1,1]) for i in rng.sample(range(1,5),3)) for _ in range(rng.randrange(3,8))])
calls=jobs=trials=misses=0
for cs in families:
    g=Rings(cs)
    z=Causal(g.down,g.teams,g.traces)
    calls+=z.nodes+z.calls
    assert calls<=1000000
    ranks=[]
    for i,d in enumerate(g.down):
        ranks.append(1+max((ranks[j] for j in _bits(d^(1<<i))),default=0))
    assert max(ranks)==4
    r=g.receiver
    cuts=g.cuts(z)
    assert cuts.bit_count()==3
    assert all(evidence(z,r,cuts,t[:-1])&g.down[-1]==g.down[-1]^(1<<(len(g.down)-1)) for t in g.traces)
    sat=False
    for bits in range(1<<(g.u-1)):
        assignment={i+1 for i in _bits(bits)}
        truth=all(any((abs(i) in assignment)==(i>0) for i in clause) for clause in cs)
        path=g.order(assignment|{g.v})
        assert truth==(path is not None)
        sat|=truth
        trials+=1
        if path:
            assert not evidence(z,r,cuts,path[:-1])&1
            jobs+=len(path)
    bad=violation(z,r,cuts)
    assert bool(bad)==sat
    if bad:
        j,path=bad
        misses+=1
        x=0
        for i in path:
            assert not (x>>i&1)
            x|=1<<i
            assert not g.down[i]&~x
        assert not x>>j&1 and not g.down[j]&~(x|1<<j)
        assert not evidence(z,r,cuts,path)&1
        jobs+=len(path)
    assert jobs<=1000000
print(len(families),misses,trials,calls,jobs)
