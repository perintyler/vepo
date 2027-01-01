from input import *
from fanout import Deadlines
from delayed import Evidence
from residuals import search
from random import Random
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
checks=0
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        results=[]
        for seq in seqs:
            z=Deadlines(d,teams,seq)
            row=z.counts()
            optimum=sum(v.bit_count() for v in Evidence(d,teams,seq).schedule.values())
            changes=z.changes(seq)
            assert {i for i,r in changes}=={i for i,r in z.triggers}
            assert len(changes)==row.directed and row.forced<=optimum<=row.directed
            x=0
            for i in seq:
                labels=z.labels(x)
                for j in range(n):
                    if x>>j&1:continue
                    assert z.permits(j,x&z.masks[teams[j]],labels)==(d[j]&~(x|(1<<j))==0)
                    checks+=1
                x|=1<<i
            results.append((row.broadcast,row.forced,optimum,row.directed))
        print(k,results,flush=True)
print(checks)
