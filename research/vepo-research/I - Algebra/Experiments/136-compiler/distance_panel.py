from compiler import compile_history
from distance import instance
from collections import Counter
from random import Random
rng=Random(136)
models=[instance(6,4,t) for t in [None]+[i for i in range(64) if i.bit_count()==3]]
B=1+max(4*abs(m.constant)+4*sum(abs(w) for _,_,w in m.terms) for m in models)
shape=None
C=Counter()
for m in models:
    n=len(m.features)*2
    h=compile_history(n,m.constant,m.terms,B)
    incoming=Counter()
    outgoing=Counter()
    for i,j,w in h.arcs:
        incoming[j]+=w
        outgoing[i]+=w
    current=(tuple((i,j) for i,j,w in h.arcs),incoming,outgoing,h.offset)
    if shape is None:shape=current
    assert current==shape
    W=[(a,b) for a in range(64) for b in range(64)
       if (a^b).bit_count()==4 or a==b and m.value(m.encode(a,b))==0]
    assert len(W)==960+(m is not models[0])
    for a,b in rng.sample(W,4):
        assert h.price(h.encode(m.encode(a,b)))==h.offset
    weights=[[rng.randrange(-4,5) for k in range(3)] for _ in range(h.pins[-1]+1)]
    def score(profile):return sum(c[t] for c,t in zip(weights,h.encode(profile)))
    zero=[0]*n
    baseline=score(zero)
    delta=[score([int(i==j) for i in range(n)])-baseline for j in range(n)]
    for _ in range(5):
        x=rng.choices((0,1),k=n)
        assert score(x)==baseline+sum(v*b for v,b in zip(delta,x))
        assert h.price(h.encode(x))==h.offset+4*m.value(x)
    C.update(models=1,winners=len(W))
print(n,B,h.pins[-1]+1,len(h.arcs),sum(incoming.values()),h.offset,C)
