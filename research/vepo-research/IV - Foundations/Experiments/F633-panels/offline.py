from itertools import combinations
from math import comb
grid=[(D,n) for D in range(1,7) for n in range(4*D+1,4*D+8)]
units=10000+sum(comb(n-1,2)*n+4*n*n for D,n in grid)+comb(15,8)*(8+6*10)
assert units<=750000,units
def test(n,G,d):
    adj=[0]*n
    for a,b in G:
        assert a!=b
        adj[a]|=1<<b
        adj[b]|=1<<a
    for a,b in combinations(range(1,n),2):
        mask=(1<<b)-(1<<a)
        if not any((row&(~mask if a<=v<b else mask)).bit_count()>=d for v,row in enumerate(adj)):
            return False
    return True
def cyclic(N,L,R):
    return {tuple(sorted((i,(i+j)%N))) for i in range(N) for j in range(L,R+1)}
def make(n,D):
    N=n-1
    h=N//2
    if n==4*D+1:
        G=cyclic(N,D,2*D)
        G.update((j,N) for j in range(D+1,3*D,2))
        return G
    if n==4*D+2:return cyclic(n,D+1,2*D+1)
    G=cyclic(N,h-D,h)
    if N%2:
        for i in range(0,N-1,2):
            G.remove(tuple(sorted((i*h%N,(i+1)*h%N))))
    return G
for D,n in grid:
    G=make(n,D)
    expected=((n-1)*(2*D+1)+1)//2
    assert len(G)==expected+D*(n<=4*D+2)
    assert test(n,G,2*D+1),(n,D)
print("passed",len(grid))
hit=0
for G in combinations(combinations(range(6),2),8):
    if test(6,G,3):
        if not hit:print("first",G)
        hit+=1
print("8 edges at 6",hit,"units",units)
