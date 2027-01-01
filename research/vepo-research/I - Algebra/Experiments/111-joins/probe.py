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
    closures={s:tuple(j for j,y in enumerate(yes) if s<=y) for s in states}
    def join(smask):
        v=list(range(n))
        for j in smask:
            a,b=pairs[j];a,b=v[a],v[b]
            v=[a if x==b else x for x in v]
        return len(set(v))
    keep=[tuple(j for j,(a,b) in enumerate(pairs) if mask>>a & mask>>b & 1) for mask in range(1<<n)]
    def targets(g):
        return tuple(j for j,(a,b) in enumerate(pairs) if g[a]==g[b])
    from functools import cache
    @cache
    def bound(s,g):
        p=targets(g)
        cost=0
        for mask in sorted(range(1<<n),key=int.bit_count,reverse=True):
            t=n-mask.bit_count()
            if n-1-2*t<=cost:break
            surv=keep[mask]
            if not s.intersection(*(yes[j] for j in p if j in surv)):continue
            eq=tuple(j for j in closures[s] if j in surv)
            cost=max(cost,join(eq)-join(p+eq)-2*t)
        return cost
    @cache
    def truth(g):
        return full.intersection(*(yes[j] for j in targets(g)))
    flags=set()
    def check(chain):
        p=[truth(g) for g in chain]
        read=[next((j for j,y in enumerate(p) if i not in y),len(p)) for i in range(len(W))]
        safe={s for s in states if len({read[i] for i in s})==1}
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
            want=max(bound(s,g) for g in chain)
            C.update(cases=1)
            if want!=val[s]:
                typ=(len(chain)>1,want==0)
                C[typ]+=1
                if typ not in flags:
                    flags.add(typ)
                    print(n,chain,[p for p,y in zip(pairs,yes) if s<=y],[p for p,y in zip(pairs,yes) if s.isdisjoint(y)],want,val[s],flush=True)
                assert want<val[s]
    partitions=list(parts(n))
    def canonical_chain(chain):
        return True
    if n<5:
        def extend(chain):
            check(chain)
            for g in partitions:
                if truth(g)<truth(chain[-1]):extend(chain+[g])
        for g in partitions:
            if truth(g)!=full:extend([g])
    else:
        for g in partitions:
            if tuple(Counter(g).values())==tuple(sorted(Counter(g).values(),reverse=True)) and g==tuple(sorted(g)):
                check([g])
        for _ in range(100):
            chain=[rng.choice(partitions)]
            while truth(chain[-1])!=frozenset({0}):
                chain.append(rng.choice([g for g in partitions if truth(g)<truth(chain[-1])]))
            check(chain)
for n in range(2,6):run(n);print(C,flush=True)
