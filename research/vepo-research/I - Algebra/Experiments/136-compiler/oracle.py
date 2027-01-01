from itertools import product,combinations_with_replacement
from collections import Counter
from random import Random
from compiler import compile_history
rng=Random(136)
C=Counter()
for bit in (0,1):
    h=compile_history(1,bit,[(0,0,1-2*bit)],3)
    choices=[t for t in product(range(3),repeat=3) if t[0]<=t[1]<=t[2] and t[0]<=1<=t[2]]
    best=float('inf')
    for row in product(choices,repeat=6):
        x,z,y=zip(*row)
        labels=(0,*x,1,*z,*y,2)
        value=sum(w for i,j,w in h.arcs if labels[i]!=labels[j])
        if value<=h.offset:
            assert labels==h.encode([bit]) and value==h.offset
        best=min(best,value)
        C.update(legal=1)
    assert best==h.offset
for rep in range(450):
    n=rng.randrange(6)
    c=rng.randrange(-3,4)
    terms=[(i,j,rng.randrange(-3,4)) for i,j in combinations_with_replacement(range(n),2)]
    h=compile_history(n,c,terms,128)
    score=lambda v: c+sum(w*v[i]*v[j] for i,j,w in terms)
    vals={v:score(v) for v in product(range(2),repeat=n)}
    for v,f in vals.items():
        assert h.price(h.encode(v))==h.offset+4*f
    assert all(i<j and w>0 for i,j,w in h.arcs)
    C.update(models=1,profiles=len(vals))
    if n<=3:
        for row in product(range(2),repeat=2*(n+2)):
            labels=(0,*row,1,*(2*a for a in row),*(1+a for a in row),2)
            if h.price(labels)<=h.offset+4*min(vals.values()):
                assert labels==h.encode(row[:2*n:2])
            C.update(coherent=1)
print(C)
