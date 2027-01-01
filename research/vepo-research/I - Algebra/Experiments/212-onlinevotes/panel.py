from input import *
from channels import Channels
from delayed import Evidence
from onlinevotes import compile_stream
from residuals import search
from random import Random
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
checks=0
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        base=Channels(d,teams,seqs[0])
        costs=[]
        results={}
        for seq in seqs:
            a=compile_stream(d,base)
            price=x=0
            for i in seq:
                for j in range(n):
                    if x>>j&1:continue
                    own=x&base.masks[teams[j]]
                    assert base.permits(j,own,a.labels)==(d[j]&~(x|(1<<j))==0)
                    checks+=1
                price+=len(a.step(i))
                x|=1<<i
                for ch,label in a.labels.items():
                    if ch[0]==teams[i]:
                        results.setdefault((ch,x&base.masks[ch[0]]),set()).add(label)
            assert price==sum(s.bit_count() for s in Evidence(d,teams,seq).monotone().values())
            costs.append((price,len(base.changes(seq,False))))
        print(k,costs,sum(len(y)>1 for y in results.values()),a.visits,sum(t.need.bit_count() for tests in base.tests.values() for t in tests),flush=True)
print(checks)
