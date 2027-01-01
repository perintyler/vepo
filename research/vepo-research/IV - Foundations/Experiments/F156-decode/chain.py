from random import Random
from itertools import product,combinations
from collections import Counter
rng=Random(156)
W=tuple(product(range(-1,3),repeat=2))
S=list(combinations(range(3),2))
table={v:tuple(rng.choice(S) for _ in v) for v in W}
fixed=tuple(rng.choice(S) for _ in range(2))
bins={v:rng.randrange(4) for v in W}
def read(t,x):
    return tuple(max((j for j in s if not y[j]),default=-1) for s,y in zip(t,x))
def fits(t,y,a):
    return all(i==-1 or i in s and all(z[j] for j in s if j>i) for s,z,i in zip(t,y,a))
counts=Counter()
charge=0
for bits in product((0,1),repeat=12):
    y=(bits[:3],bits[3:6])
    b=read(fixed,(bits[6:9],bits[9:]))
    a=read(table[b],y)
    options=[v for v in W if bins[v]==bins[b]]
    charge+=12+4*len(options)+len(W)
    assert charge<=290000
    valid=[v for v in options if fits(table[v],y,a)]
    assert b in valid
    counts['unique' if len(valid)==1 else 'ambiguous']+=1
    if len(valid)==1:assert valid[0]==b
    else:
        other=W.index(a)
        checksum=(W.index(b)+other)%17
        assert W[(checksum-other)%17]==b
print(counts,charge)
