from input import *
from returning import Pricing
from delayed import Evidence
from residuals import search
from random import Random
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        out=[]
        for seq in seqs:
            p=Pricing(d,teams,seq)
            lo,hi=p.bounds()
            z=Evidence(d,teams,seq)
            opt=sum(v.bit_count() for v in z.schedule.values())
            assert lo<=opt<=hi
            out.append((lo,opt,hi,len(p.observed)))
        print(k,sum(map(len,p.base.tests.values())),len(p.possible),out,flush=True)
