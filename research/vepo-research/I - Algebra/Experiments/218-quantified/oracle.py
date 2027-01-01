from causal import Causal
from quantified import Quantified
from itertools import product
from random import Random
from progress import _bits
from checkplan import evidence
from collections import Counter
rng=Random(218)
small=[tuple(i*s for i,s in enumerate(t,1) if s) for t in product((-1,0,1),repeat=2) if any(t)]
cases=[([small[i] for i in _bits(mask)],1) for mask in range(1<<len(small))]
for _ in range(40):
    cases.append(([tuple(i*rng.choice([-1,1]) for i in rng.sample(range(1,5),rng.randrange(1,4))) for _ in range(rng.randrange(1,8))],2))
calls=steps=0
hist=Counter()
for cs,k in cases:
    g=Quantified(cs,k)
    z=Causal(g.down,g.teams,g.traces)
    calls+=z.nodes+z.calls
    assert calls<=2000000
    rank=[]
    for i,d in enumerate(g.down):
        rank.append(1+max((rank[j] for j in _bits(d^(1<<i))),default=0))
    assert max(rank)==4
    extendable=set()
    for s in range(16):
        if all(any(bool(s>>(abs(j)-1)&1)==(j>0) for j in clause) for clause in cs):
            extendable.add(s&((1<<k)-1))
    full=len(extendable)==1<<k
    assert z.cost==g.budget+full,(cs,k,z.cost,g.budget,full)
    hist[k,z.cost-g.budget]+=1
    actual=0
    for seq in g.traces:
        prefix=[]
        for i in seq:
            r=g.teams[i]
            steps+=1
            assert steps<=1000000
            assert not z.ports.parents[i]&~evidence(z,r,z.selected[r],prefix)
            for t in z.masks:
                if t==r:continue
                w=tuple(j for j in prefix if g.teams[j]==r)
                actual+=z.message(t,w)!=z.message(t,w+(i,))
            prefix.append(i)
    assert actual==z.cost
print(len(cases),sorted(hist.items()),calls,steps)
