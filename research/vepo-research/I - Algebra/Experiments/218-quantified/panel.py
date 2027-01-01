from input import *
from causal import Causal
from fanout import Deadlines
from residuals import search
from random import Random
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=Causal(d,teams,seqs)
        forced=sum(len(Deadlines(d,teams,t).triggers) for t in seqs)
        common={r:0 for r in z.masks}
        for t in seqs:
            base=Deadlines(d,teams,t)
            for i,r in base.triggers:
                w=tuple(v for v in t[:t.index(i)+1] if teams[v]==teams[i])
                common[r]|=1<<z.ids[w]
        assert all(not common[r]&~z.selected[r] for r in common)
        print(k,forced,z.cost,z.cost-forced,sum(bool(z.selected[r]&~common[r]) for r in common),z.nodes,flush=True)
