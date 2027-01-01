from itertools import combinations
from math import comb
from local_panel import _panel
grid=[(d,n) for d in range(1,6) for n in range(4*d+1,4*d+6)]
units=30000+sum(2*comb(n,2)*n+8*n*n for d,n in grid)+comb(15,11)*(31*6+11)+1024*15*5
assert units<=750000,units
def design(n,d):
    q=n//2
    def step(a):return {tuple(sorted((i*a%n,(i+1)*a%n))) for i in range(0,n-1,2)}
    def dist(low,hi):return {tuple(sorted((i,(i+j)%n))) for i in range(n) for j in range(low,hi+1)}
    if n==4*d+1:
        return dist(d+1,2*d)|step(d)|{(0,n-d),(d,2*d)}
    edges=dist(q-d,q)
    if n%2:edges-=step(q)
    return edges
def masks(n,r):
    for h in range(1,2*r+1):
        for points in combinations(range(1,n),h):
            mask=0
            for j in points:mask^=(1<<j)-1
            yield mask
def test(n,d,edges,queries):
    adj=[0]*n
    for i,j in edges:
        adj[i]|=1<<j
        adj[j]|=1<<i
    return all(any((row&(~s if (s>>i)&1 else s)).bit_count()>2*d for i,row in enumerate(adj)) for s in queries)
for d,n in grid:
    G=design(n,d)
    assert len(G)==((2*d+1)*n+1)//2+(n==4*d+1)
    assert test(n,d,G,masks(n,1)),(d,n)
    assert not test(n,d,_panel(n,d),masks(n,1)),(d,n)
print("constant extension",len(grid))
for n in (5,6):
    E=list(combinations(range(n),2))
    Q=list(masks(n,2))
    if n==5:
        counts={k:sum(test(n,1,G,Q) for G in combinations(E,k)) for k in range(11)}
    else:
        counts={11:sum(test(n,1,G,Q) for G in combinations(E,11))}
    print(n,len(Q),counts)
print("units",units)
