from itertools import combinations,permutations
from math import log2,comb,factorial
from collections import Counter
from random import Random
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
def h(x): return -x*log2(x) if x else 0
def H(values):
    n=sum(values)
    return sum(h(v/n) for v in values)
def partitions(d,sites):
    if not sites:
        yield ()
        return
    for add in combinations(sites[1:],d-1):
        for p in partitions(d,tuple(i for i in sites[1:] if i not in add)):
            yield ((sites[0],*add),)+p

def tournaments():
    n=6
    edges=list(combinations(range(n),2))
    groups=list(partitions(2,tuple(range(n))))
    match=[[edges.index(e) for e in g] for g in groups]
    best=100
    limit=log2(15/6)
    for bits in range(1<<15):
        charge(16)
        winners=[1<<e[(bits>>i)&1] for i,e in enumerate(edges)]
        counts=Counter(winners[a]|winners[b]|winners[c] for a,b,c in match)
        val=H(counts.values())
        if not bits: rank=val
        best=min(best,val)
    print('tournaments',rank,best,limit)
    assert best>limit
tournaments()
rng=Random(437)
for d,m in [(3,2),(3,3),(4,2)]:
    n=d*m
    groups=list(partitions(d,tuple(range(n))))
    gaps=[]
    deficit=[]
    for rep in range(48):
        charge(comb(n,d)+len(groups)*m)
        colors={e:sum(c*d**i for c,i in enumerate(e if rep==0 else rng.sample(e,d)))
                for e in combinations(range(n),d)}
        hist=Counter(sum(colors[e] for e in g) for g in groups)
        joint=H(hist.values())
        marg=sum(H(Counter((v//(d**i))%d for v in (sum(colors[e] for e in g) for g in groups)).values()) for i in range(n))
        baseline=log2(len(groups))-log2(factorial(m))*(d-1)
        gaps.append(joint-baseline)
        deficit.append(marg-joint)
    delta=2/comb(2*d,d)*log2(2**(d-1)/(2**(d-1)-1))
    assert min(gaps)>=m//2*delta-1e-8
    print('local',d,m,round(min(gaps),5),round(max(deficit),5))
for k in (2,4,8,16,32,64):
    charge(k)
    p=(k-1)/(k*k-1)
    parity=(1+(1-2*p)**k)/2
    print('rare',k*k,round(-k*log2(parity),6))
print('charged incl replay',2*units)
