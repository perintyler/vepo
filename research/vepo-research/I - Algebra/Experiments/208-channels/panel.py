from input import *
from channels import Channels
from residuals import search
from random import Random
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=Channels(d,teams,seqs[0])
        record=z.changes(seqs[0])
        assert len(record)==len(set(record)) and set(record)==z.triggers
        print(k,len(z.tests),sum(len(v) for v in z.tests.values()),len(z.changes(seqs[0],False)),len(record),len(z.changes(seqs[1])),flush=True)
        for seq in seqs:
            x=0
            for i in seq:
                labels=z.labels(x)
                for j in range(n):
                    if x>>j&1:continue
                    assert z.permits(j,x&z.masks[teams[j]],labels)==(d[j]&~(x|(1<<j))==0)
                x|=1<<i
