from itertools import combinations
from math import comb
def harary(n,k):
    E=set()
    def add(i,j):
        E.add(tuple(sorted((i%n,j%n))))
    for i in range(n):
        for x in range(1,k//2+1):add(i,i+x)
    if k%2:
        for i in range((n+1)//2):add(i,i+n//2)
    E.remove((0,n-1))
    assert len(E)==(n*k+1)//2-1
    return E
units=sum((n-2)*(1<<n)*(comb(n-1,2)+2)+(1<<n)*comb(n,2)+n**4 for n in range(3,10))
units+=sum((1<<(comb(n,2)-1))*(n-2)*(1<<n)*comb(n-1,2) for n in range(3,6))
assert units<=750000,units
for n in range(3,10):
    edges=[p for p in combinations(range(n),2) if p!=(0,n-1)]
    def code(graph):return sum(1<<i for i,p in enumerate(edges) if p in graph)
    active=[sum(1<<i for i,(x,y) in enumerate(edges) if not ((1<<x|1<<y)&s)) for s in range(1<<n)]
    cuts=[sum(1<<i for i,(x,y) in enumerate(edges) if (x<=a<y)!=(x<=b<y))
          for a,b in combinations(range(n-1),2)]
    vals=[]
    for k in range(2,n):
        h=code(harary(n,k))
        masks={q&c for s,q in enumerate(active) if s.bit_count()<k for c in cuts if q&c}
        assert all(h&x for x in masks)
        if n<=5:assert min(g.bit_count() for g in range(1<<len(edges)) if all(g&x for x in masks))==h.bit_count()
        vals.append(h.bit_count())
    print(n,vals)
print("units",units)
