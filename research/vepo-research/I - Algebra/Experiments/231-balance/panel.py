from input import *
from progress import _bits
from pairwatch import policy
from random import Random
from localplan import design
from flexible import layers
from consider import insert
def run(q,teams):
    seq=[i for w in layers(q,[]) for i in _bits(w)]
    a=[]
    for u in sorted(set(teams)):
        js=[i for i in seq if teams[i]==u]
        sub=[sum(1<<k for k,j in enumerate(js) if q[i]>>j&1) for i in js]
        p=policy(sub)
        assert p.twice_saving(range(len(js)))>=len(p.cycles)
        a.append((p.pairs,p.links,len(p.cycles),len(p.fixed),p.twice_saving(range(len(js)))))
    print(len(a),*map(sum,zip(*a)),flush=True)
n=len(d)
print(TIP)
run(d,[0]*n)
rng=Random(208)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        p,edges=design(d,teams,range(n))
        run(insert(tuple(d),edges),teams)
