from input import *
from antichain import Frontier
from stuck import solve
from consider import generators
from residuals import upsets
from progress import _bits
from random import Random
rng=Random(208)
n=len(d)
up=upsets(d)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=solve(d,teams,range(n))
        orders=[s.order for s in Frontier(d,teams,range(n),z.price).states]
        print(k,len(orders),flush=True)
        for q in orders[:2]:
            arcs=[(x,y) for x,y in generators(q) if not d[y]>>x&1]
            print(len({i for e in arcs for i in e}),arcs,[(sum((d[y]&~q[a]).bit_count() for a in _bits(up[x]))) for x,y in arcs],flush=True)
