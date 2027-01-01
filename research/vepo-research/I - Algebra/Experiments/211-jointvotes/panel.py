from input import *
from delayed import Evidence
from jointvotes import Joint
from residuals import search
from random import Random
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=Joint(d,teams,seqs)
        costs=[z.replay(t) for t in seqs]
        lower=[sum(s.bit_count() for s in Evidence(d,teams,t).schedule.values()) for t in seqs]
        assert sum(costs)==z.total and all(x>=y for x,y in zip(costs,lower))
        print(k,lower,costs,z.pairs,z.calls,flush=True)
        for seq in seqs:
            x=0
            for i in seq:
                labels={ch:z.message(ch,x&z.base.masks[ch[0]]) for ch in z.rules}
                for j in range(n):
                    if x>>j&1:continue
                    own=x&z.base.masks[teams[j]]
                    assert z.base.permits(j,own,labels)==(d[j]&~(x|(1<<j))==0)
                x|=1<<i
