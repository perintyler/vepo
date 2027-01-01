"""Small coding oracles for anonymous dispatch. No random trials."""
from collections import Counter
from itertools import product, combinations
from math import comb, log, exp, fsum
from fractions import Fraction

if not __debug__: raise RuntimeError
used=Counter()
def tick(kind,n=1):
    if used.total()+n>120000:
        raise RuntimeError("aggregate")
    used[kind]+=n


def tiny():
    grid=[p for p in product(range(7),repeat=3) if sum(p)==6]
    law={}
    for p in grid:
        for n in range(6):
            tick("distribution")
            hits=Counter()
            for trace in product(range(3),repeat=n):
                tick("trace")
                mask=0
                mass=1
                for i in trace:
                    mask|=1<<i
                    mass*=p[i]
                hits[mask]+=mass
            assert sum(hits.values())==6**n
            law[p,n]=hits
    for size in [1,2,len(grid)]:
        best=ordinary=-1
        for first in range(6):
            extra={p:tuple(sum(count for s,count in law[p,5-first].items() if (s|x)==7)
                           for x in range(8)) for p in grid}
            for book in combinations(grid,size):
                tick("code")
                rewards=tuple(map(max,zip(*(extra[b] for b in book))))
                for dist in grid:
                    tick("candidate")
                    score=sum(v*rewards[s] for s,v in law[dist,first].items())
                    if score>best:
                        best=score
                        witness=(first,dist,book if size<=2 else "full")
                    if dist==(2,2,2):
                        ordinary=max(ordinary,score)
        print("messages",size,"best",Fraction(best,6**5),"uniform first",
              Fraction(ordinary,6**5),"witness",witness)


def encode(n,items):
    # Rank by size, then largest differing coordinate.
    return sum(comb(n,j) for j in range(len(items)))+sum(comb(a,j) for j,a in enumerate(items,1))


def decode(n,rank):
    items=[]
    k=0
    while rank>=comb(n,k):
        rank-=comb(n,k)
        k+=1
    for a in reversed(range(n)):
        if k and rank>=comb(a,k):
            rank-=comb(a,k)
            items.append(a)
            k-=1
    assert k==rank==0
    return tuple(reversed(items))


tiny()
for n in range(1,13):
    for k in range(n+1):
        for x in combinations(range(n),k):
            tick("subset")
            assert decode(n,encode(n,x))==x
print("rankings",used["subset"])
for L in (10,100,1000,10000):
    for v in (1,.5,.25):
        # Use a finite universe n=L^2 to check only the sparse set code algebra.
        # These are NOT samples with r=exp(L).
        n=L*L
        k=int(v*L)
        tick("term",k)
        actual=fsum(log(n-j+1)-log(j) for j in range(1,k+1))
        print("sparse",L,v,k,round(actual/k-log(n/k),6))
print(used,used.total())

