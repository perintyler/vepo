from input import *
from causal import Causal
from checkplan import violation,evidence
from residuals import search
from random import Random
from progress import _bits
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
total=0
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=Causal(d,teams,seqs)
        failures=maxsize=0
        for r,cuts in z.selected.items():
            assert not violation(z,r,cuts)
            for e in _bits(cuts):
                trial=cuts^(1<<e)
                j,path=violation(z,r,trial)
                x=0
                for v in path:
                    assert not x>>v&1
                    x|=1<<v
                    assert not d[v]&~x
                assert teams[j]==r and not x>>j&1 and not d[j]&~(x|1<<j)
                assert z.ports.parents[j]&~evidence(z,r,trial,path)
                total+=len(path)
                failures+=1
                maxsize=max(maxsize,len(path))
        print(k,failures,maxsize,z.nodes,flush=True)
print(total)
