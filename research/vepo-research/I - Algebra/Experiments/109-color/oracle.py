from opaque import Colors
from itertools import combinations
from collections import Counter, defaultdict
from random import Random
C=Counter()
rng=Random(109)
def parts(n):
    if not n:yield ();return
    for s in parts(n-1):
        for v in range(max(s,default=-1)+2):yield s+(v,)
def canonical(s):
    lookup={}
    return tuple(lookup.setdefault(v,len(lookup)) for v in s)
def run(n):
    W=list(parts(n))
    pairs=list(combinations(range(n),2))
    yes=[frozenset(i for i,w in enumerate(W) if w[a]==w[b]) for a,b in pairs]
    full=frozenset(range(len(W)))
    stack=[full]
    branch={}
    while stack:
        s=stack.pop()
        if s in branch:continue
        branch[s]=[(s&p,s-p) for p in yes if s&p and s-p]
        for t,u in branch[s]:stack.extend((t,u))
    states=sorted(branch,key=len)
    post={}
    for j in range(n):
        bucket=defaultdict(set)
        for i,w in enumerate(W):bucket[canonical(w[:j]+w[j+1:])].add(i)
        for ids in bucket.values():
            for i in ids:post[i,j]=ids
    resets={s:tuple(frozenset().union(*(post[i,j] for i in s)) for j in range(n)) for s in states}
    C.update(universes=1,beliefs=len(states))
    for groups in parts(n):
        if tuple(sorted(groups))!=groups:continue
        counts=tuple(Counter(groups).values())
        if sorted(counts,reverse=True)!=list(counts):continue
        obs=frozenset(i for i,w in enumerate(W) if all(groups[a]!=groups[b] or w[a]==w[b] for a,b in pairs))
        safe={s for s in states if not s&obs or not s-obs}
        while True:
            val={}
            for s in states:
                val[s]=0 if s in safe else 1+min(max(val[t],val[u]) for t,u in branch[s])
            nxt={s for s in safe if all(val[t]<=2 for t in resets[s])}
            C.update(rounds=1)
            if safe==nxt:break
            safe=nxt
        C.update(goals=1)
        for s in states:
            eq=[p for p,y in zip(pairs,yes) if s<=y]
            ne=[p for p,y in zip(pairs,yes) if not s&y]
            if any(groups[i]!=groups[j] for i,j in eq+ne):continue
            g=Colors(groups,eq,ne)
            assert g.needed()==val[s],(groups,s,eq,ne,g.needed(),val[s])
            C.update(cases=1,safe=not val[s],queries=val[s])
            worst=0
            for i in s:
                w=W[i]
                h=Colors(groups,eq,ne)
                ans=h.repair(lambda a,b:w[a]==w[b])
                assert ans==(i in obs)
                worst=max(worst,h.work['queries'])
                C['outcomes']+=1
            assert worst==val[s]
        for _ in range(20):
            raw=[rng.randrange(3) for _ in groups]
            h=Colors(groups)
            compare=lambda a,b:raw[a]==raw[b]
            h.repair(compare)
            for j in range(10):
                v=rng.randrange(n)
                raw[v]=rng.randrange(4)
                before=h.work['queries']
                assert h.step(v,compare)==(W.index(canonical(raw)) in obs)
                assert h.work['queries']-before<=2
                C.update(steps=1)
for n in range(1,6):
    run(n);print(n,C,flush=True)
