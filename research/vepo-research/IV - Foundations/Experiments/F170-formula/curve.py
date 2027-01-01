from itertools import product
from random import Random
from math import inf
rng=Random(171)
units=0
def tick(k):
    global units
    units+=k
    assert units<450000
def solve(g,c,m):
    n=len(g)
    v=[[inf] for _ in g]
    for t in range(1,n+2):
        for i,cs in enumerate(g):
            savings=sorted((v[j][t-1]-v[j][t] for j in cs),reverse=True)
            price=sum(v[j][t] for j in cs)+c[i]+sum(
                min(d,c[i]*(m-1)*m**k) for k,d in enumerate(savings))
            tick(1+len(cs))
            v[i].append(price)
            if t>=3:assert v[i][t-2]+price>=2*v[i][t-1]
    assert v[-1][-1]==sum(c)
    return v[-1][1:]
def brute(g,c,m,t):
    def score(r):
        tick(len(g))
        high=[]
        cost=0
        for i,cs in enumerate(g):
            high.append(max([r[i]]+[high[j] for j in cs]))
            cost+=c[i]*m**sum(high[j]>=r[i] for j in cs)
        return cost
    return min(score(x) for x in product(range(t),repeat=len(g)))
for g in (((),(),(0,1),(),(2,3)),((),(),(0,),(1,),(2,3)),((),(),(),(0,1,2),(3,))):
    for _ in range(10):
        c=[rng.randrange(1,9) for i in g]
        m=rng.randrange(2,6)
        v=solve(g,c,m)
        assert v[:4]==[brute(g,c,m,t) for t in range(1,5)]
for _ in range(12):
    n=25
    cs=[[] for i in range(n)]
    for i in range(n-1):cs[rng.randrange(i+1,n)].append(i)
    solve(cs,[rng.randrange(1,30) for i in cs],rng.randrange(2,7))
g=[()]*8+[(2*i,2*i+1) for i in range(7)]
for m in (2,5,11):
    print(m,solve(g,[1]*len(g),m)[:5])
print('units',units)
