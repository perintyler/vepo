from itertools import permutations, combinations, product
from math import comb
import random
rng=random.Random(261)
count=0
def tick():
    global count
    assert count<480000
    count+=1

def passed(s,n,edges):
    before=s^((1<<n)-1)
    return all((before>>a&1)+(before>>b&1)!=(2 if a<n else 0)
               for a,b in edges)

def chain(n):
    signatures=set()
    worst=0
    for a,b in product(permutations(range(n)),permutations(range(n,2*n))):
        w=sum(zip(a,b),())
        ranks=[0]
        for x in w:ranks.append(ranks[-1]|1<<x)
        odd=tuple(ranks[1::2])
        assert odd not in signatures
        signatures.add(odd)
        edges=list(zip(w,w[1:]))
        for s in range(1<<(2*n)):
            tick()
            assert passed(s,n,edges)==(s in ranks)
        charged=set()
        for group in [a,b]:
            for x,y in combinations(group,2):
                tick()
                i,j=w.index(x),w.index(y)
                for k in range(i+1,j+1):
                    q=ranks[k]^1<<x^1<<y
                    assert q not in ranks and q not in charged
                    charged.add(q)
        effort=0
        for k,x in enumerate(w):
            g=list(z for z in range(k%2*n,(1+k%2)*n) if not(ranks[k]>>z&1))
            for z in g[:-1]:
                effort+=1
                if passed(ranks[k]|1<<z,n,edges):break
            else:z=g[-1]
            assert z==x
        worst=max(worst,effort)
    assert worst==n*(n-1)
    print('chain',n,len(signatures),worst)

def cuts(n):
    E=[(a,b) for a,b in permutations(range(2*n),2) if (a<n)!=(b<n)]
    from graphlib import TopologicalSorter,CycleError
    valid=0
    queries=0
    for mask in range(1<<len(E)) if n<=2 else [rng.getrandbits(len(E)) for _ in range(4000)]:
        tick()
        edges=[e for i,e in enumerate(E) if mask>>i&1]
        ts=TopologicalSorter()
        for a,b in edges:ts.add(b,a)
        try:tuple(ts.static_order());connected=True
        except CycleError:connected=False
        s=0
        while s+1!=1<<(2*n):
            for x in range(2*n):
                if s>>x&1:continue
                tick()
                queries+=1
                if passed(s|1<<x,n,edges):
                    s|=1<<x
                    break
            else:break
        assert connected==(s+1==1<<(2*n))
        valid+=connected
    print('cuts',n,valid,queries)

for n in range(1,5):
    chain(n)
    if n<4:cuts(n)
for n in range(2,129):
    yes=no=0
    for k in range(1,2*n):
        tick()
        yes,no=min(yes,no)+comb(n,(k+1)//2)*comb(n,k//2),yes
    assert min(yes,no)==comb(2*n,n-1)
    if n in (2,4,8,16,32):print('batch cover',n,min(yes,no))
print('total',count)
