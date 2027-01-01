from contract572 import *
from random import Random
from itertools import product
rng=Random(572)
lits=[1,2,3,4,5,-1,-2,-3,-4,-5,TRUE,-TRUE]
for trial in range(500):
    r,g,s=rng.choices(lits,k=3)
    I=rng.choices(lits,k=rng.randint(1,4))
    rows=list(clause(r,g,s,I))
    for vals in product([0,1],repeat=5):
        x=dict(enumerate(vals,1))|{TRUE:True}
        def lit(i):return x[abs(i)]==(i>0)
        assert all(satisfies(c,x) for c in rows)==(not(lit(r) and lit(g)) or (lit(s) and any(map(lit,I))))
print(500*32)
