from input import *
from causal import Causal
from delayed import Evidence
from residuals import search
from random import Random
from crossed import Crossed
def replay(z,seq):
    checks=price=0
    owners=z.base.owners
    labels={r:{a:0 for a in z.masks if a!=r} for r in z.masks}
    words={a:[] for a in z.masks}
    x=0
    for i in seq:
        for j,r in enumerate(owners):
            if x>>j&1:continue
            assert z.permits(j,x&z.masks[r],labels[r].values())==(z.ports.down[j]&~(x|1<<j)==0)
            checks+=1
        x|=1<<i
        a=owners[i]
        words[a].append(i)
        for r in z.masks:
            if a==r:continue
            nxt=z.message(r,words[a])
            price+=nxt!=labels[r][a]
            labels[r][a]=nxt
    return price,checks
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
checks=0
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=Causal(d,teams,seqs)
        prices=[]
        for seq in seqs:
            price,probes=replay(z,seq)
            lower=sum(v.bit_count() for v in Evidence(d,teams,seq).schedule.values())
            assert price==lower
            prices.append(price)
            checks+=probes
        assert sum(prices)==z.cost
        print(k,prices,z.nodes,z.cycles,z.calls,sum(map(len,z.rows.values())),flush=True)
print(checks)
for m in (1,2,4,8):
    g=Crossed(m,m)
    orders=[g.order(i) for i in range(2)]
    z=Causal(g.down,g.teams,orders)
    relaxed=Causal(g.down,g.teams,orders,relax=True)
    assert sum(replay(z,t)[0] for t in orders)==z.cost==16*m
    print(m,z.cost,relaxed.cost,z.nodes,z.cycles,z.calls,relaxed.calls,flush=True)
