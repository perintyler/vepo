from choose import probe,certify,Counter,W,prefixes,_dist
from itertools import permutations
from random import Random
from math import inf
from row_hint import Answer
from instance import construct

c=Counter()
def verify(g,I,p,w):
    c['cases']+=1
    assert c['cases']<=300000
    result=probe(g,I,p,w)
    if result is None:
        return
    answer,rivals=result
    if rivals:
        if len(p)>64:
            return
        reach={x:{x} if x in p else set() for x in g}
        for j in range(3):
            for v in reversed(g):
                for y in g[v]:
                    reach[v]|=reach[y]
            if all(reach[r]==p for r in rivals):
                c['mask'+str(1+j)]+=1
                break
        else:
            c['abstain_mask']+=1
            return
    assert answer==certify({v:row for v,row in g.items() if v not in p},I,w),(g,I,p,w)
    c['accepted']+=1

for ids in permutations(range(4)):
    for bits in range(64):
        it=iter((bits>>j)&1 for j in range(6))
        g={x:tuple(y for y in ids[:j] if next(it)) for j,x in enumerate(ids)}
        sinks=[x for x in ids if not g[x]]
        for mask in range(1,1<<len(sinks)):
            p={x for j,x in enumerate(sinks) if mask>>j&1}
            for I in permutations(ids,2):
                for w in [(1,1),(257,1),(7,3)]:
                    verify(g,I,p,w)
print('tiny',c,flush=True)
rng=Random(47)
for _ in range(4000):
    n=rng.randrange(8,65)
    ids=rng.sample(range(n),n)
    g={v:tuple(rng.sample(ids[:i],min(i,rng.randrange(1,5)))) for i,v in enumerate(ids)}
    I=tuple(rng.sample(ids,2))
    for k,h,p in prefixes(g,I):
        if p is not None and len(p)>=2:
            verify(h,I,p,rng.choice(W))
print('random',c,flush=True)
for n in [2,31,64,65,129]:
    for y in [1,2]:
        g,I,_,_,p,*_=construct([1]+[3]*(n-1),[y]+[3]*(n-1),2,False)
        for k,h,f in prefixes(g,I):
            if f is not None and len(f)>=2:
                verify(h,I,f,(1,1))
print('all',c)
