from chain import recover,writes,intervals
from collections import Counter
from itertools import combinations,combinations_with_replacement,product
from random import Random
from math import comb
rng=Random(138)
C=Counter()
for rep in range(520):
    n=rng.randint(1,6)
    h=rng.randint(1,4)
    d=rng.randrange(5)
    pairs={(i,j) for i,j in combinations(range(n),2) if rng.randrange(3)==0}
    full=set(pairs)
    for k in range(n):
        for i in range(k):
            for j in range(k+1,n):
                if (i,k) in full and (k,j) in full:full.add((i,j))
    factors={}
    expected=0
    for k in range(min(n,d)+1):
        for g in combinations(range(n),k):
            if all((i,j) in full for i,j in combinations(g,2)):
                expected+=comb(h-1,k)
                factors[g]={a:rng.randrange(-5,6) for a in combinations_with_replacement(range(h),k)}
    def price(x):return sum(tab[tuple(x[i] for i in g)] for g,tab in factors.items())
    seen=set()
    def quote(x):
        assert list(x)==sorted(x) and x not in seen
        seen.add(x)
        return price(x)
    z=recover(n,h,pairs,d,quote)
    assert len(seen)==expected==z.queries
    for x in product(range(h),repeat=n):
        if all(x[i]<=x[j] for i,j in pairs):
            assert z.price(x)==price(x)
            C.update(valid=1)
    C.update(models=1,probes=expected,labels=h**n)
for m in range(1,6):
    for seq in product(range(3),repeat=m+1):
        plan=writes([[(0,i,j)] for i,j in zip(seq,seq[1:])])
        terms=intervals(m,lambda i,j: int(seq[i]!=seq[j+1]))
        assert {(i,j):-v for (i,j),v in terms.items() if i!=j}=={(i,j):w for i,j,w in plan.splits}
        other={(i,j):rng.randrange(-4,5) for i in range(m) for j in range(i,m)}
        coeff=intervals(m,lambda i,j:other[i,j])
        for x in combinations_with_replacement(range(4),m):
            blocks=[(x.index(p),m-1-x[::-1].index(p)) for p in sorted(set(x))]
            direct=sum(seq[i]!=seq[j+1] for i,j in blocks)
            assert direct==plan.price(x)==sum(w for (i,j),w in terms.items() if x[i]==x[j])
            assert sum(other[e] for e in blocks)==sum(w for (i,j),w in coeff.items() if x[i]==x[j])
            C.update(schedules=1)
        C.update(words=1)
print(C)
