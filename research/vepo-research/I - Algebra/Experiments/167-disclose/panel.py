from git_replay import TIP,git,changes
from collections import Counter
from disclose import *
from random import Random
rng=Random(167)
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
arcs=Counter()
seen={}
for i,c in enumerate(commits):
    for p,_,_ in changes(i and commits[i-1],c):
        if p in seen:arcs[seen[p],i]+=1
        seen[p]=i
n=len(commits)
for q in range(1,4):
    parts=[Counter() for _ in range(8)]
    for e,w in arcs.items():
        parts[e[0]%8][e]=w
    pieces=[summarize(n,q,x) for x in parts]
    z=sum(pieces,summarize(n,q,{}))
    assert z==summarize(n,q,arcs)
    for _ in range(25):
        h=tuple(rng.randrange(q+1) for _ in range(n))
        assert z.cost(h)==sum(w*(2-int(h[i]>h[j])+int(h[i]==0 and h[j]==q)) for (i,j),w in arcs.items())
    print(TIP,q,n,sum(arcs.values()),len(arcs),1+len(z.data),1+sum(bool(x) for x in z.data),flush=True)
