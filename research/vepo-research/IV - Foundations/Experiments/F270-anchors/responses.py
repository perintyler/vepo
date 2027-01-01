from fixed import paths
from itertools import combinations,product
from collections import defaultdict
from random import Random
from math import comb
rng=Random(270)
words=list(paths())
sets=sorted({frozenset(w[:k]) for w in words for k in range(1,12)},key=lambda s:(len(s),sorted(s)))
index={x:i for i,x in enumerate(sets)}
P=[sum(1<<index[frozenset(w[:k])] for k in range(1,12)) for w in words]
q=24
cap=34650+len(sets)*len(words)+q*28**2
assert cap+61023+34650<=430000
count=34650
branches=[]
for i,S in enumerate(sets):
    out=defaultdict(int)
    for j,w in enumerate(words):
        count+=1
        if P[j]>>i&1:out[None]|=1<<j
        else:
            for d in (1,3,5):
                for x,y in zip(w,w[d:]):
                    if x not in S and y in S:out[x,y]|=1<<j
    branches.append(out)
def union(mask):
    result=0
    while mask:
        bit=mask&-mask
        result|=P[bit.bit_length()-1]
        mask-=bit
    return result

stats=[]
for a,b in sorted(rng.sample(list(combinations(range(len(sets)),2)),q)):
    reached=[]
    for (u,r),(v,s) in product(branches[a].items(),branches[b].items()):
        count+=1
        assert count<=cap
        m=r&s
        if not m:continue
        left=union(m)
        assert ((left>>a)&1)==(u is None)
        assert ((left>>b)&1)==(v is None)
        # Re-evaluate full posterior after discarding positive identities.
        weaker=(r if u is not None else (1<<len(words))-1)&(s if v is not None else (1<<len(words))-1)
        assert left|union(weaker)==union(weaker)
        reached.append((left&~((1<<a)|(1<<b))).bit_count())
    stats.append((max(reached),a,b,len(reached)))
print('pairs',len(stats),'best',min(stats),'worst',max(stats),'transcripts',sum(t[-1] for t in stats))
print('count',count,'reserve',cap)
