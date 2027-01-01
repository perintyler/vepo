from collections import Counter
from fractions import Fraction as Q
from itertools import product,combinations
from math import prod


def doubling(n,cut):
    return set(range(cut))|set(range(n+cut,2*n))


def contribution(incident,k):
    # Enumerate every cut, check named guard membership and sum the
    # private choices by projecting onto active graph edges.
    counts=Counter()
    d=len(incident)
    width=2*(d+2*k)
    guards=[2*i+(width if i<k else 0) for i in range(width//2)]
    for c in range(width+1):
        chosen=doubling(width,c)
        active=set()
        mult=1
        for i,p in enumerate(guards):
            hit={p,p+1}<=chosen
            if k<=i<k+d:
                if hit:
                    active.add(incident[i-k])
            else:
                mult*=sum(not(hit and {0,1}<=doubling(2,r)) for r in range(3))
        counts[frozenset(active)]+=mult
    assert sum(counts.values())<=3**(2*k)*(width+1)
    return list(counts.items())


def estimate(n,edges,stats):
    V=sorted(set().union(*map(set,edges)))
    values={}
    for k in range(len(V)+1):
        columns=[contribution([e for e in edges if v in e],k) for v in V]
        total=0
        for case in product(*columns):
            stats['states']+=1
            marks=set()
            for act,_ in case:
                if marks&act:
                    break
                marks.update(act)
            else:
                total+=prod(c for _,c in case)
        x=6-5*Q(2,3)**k
        values[x]=Q(total,3**(2*k*len(V)))
    assert len(values)==len(V)+1
    lead=sum(y/prod(x-z for z in values if z!=x) for x,y in values.items())
    return lead*2**(n-len(V))


stats=Counter()
for n in range(1,5):
    pairs=list(combinations(range(n),2))
    for mask in range(1<<len(pairs)):
        edges=[e for j,e in enumerate(pairs) if mask>>j&1]
        truth=sum(all(not(bits[a] and bits[b]) for a,b in edges)
                  for bits in product([0,1],repeat=n))
        assert estimate(n,edges,stats)==truth
        stats['graphs']+=1
print(dict(stats))
