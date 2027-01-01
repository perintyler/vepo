from itertools import combinations_with_replacement as choose,product
from fractions import Fraction as F
from functools import cache
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
@cache
def leaf(C,b):
    charge(1)
    if not C:return 1
    charge(min(C[0],b)+1)
    return max((j+1)*leaf(C[1:],b-j) for j in range(min(C[0],b)+1))
for m in range(3,8):
    g=[F((m-x)*(m-1-x),m) for x in range(m)]
    i=max(j for j,y in enumerate(g) if j<=y)
    c=i+(g[i]-i)/(1+g[i]-g[i+1])
    assert c==min(max(F(j),g[j]) if j==k else
                  max(F(j),min(F(k),j+(g[j]-j)*(k-j)/(k-j+g[j]-g[k]))) if g[k]<=k else g[k]
                  for j in range(m) for k in range(j,m))
    # Check a supporting line for the frontier.
    assert all(y>=g[i]+(x-i)*(g[i+1]-g[i]) for x,y in enumerate(g))
    print('width threshold best unmixed',m,c,min(max(j,y) for j,y in enumerate(g)))
    for n in (2,3,4):
        cap=n*(m-1)
        M=[[0]*(cap+1) for _ in range(cap+1)]
        for X in choose(range(m),n):
            charge((1<<n)*(cap+1))
            for H in product(range(2),repeat=n):
                C=tuple(m-x-1 for x,h in zip(X,H) if not h)
                w=1
                for x,h in zip(X,H):
                    if h:w*=x
                if not w:continue
                # aggregate possible hit transcripts by their residual capacities
                if H==(0,)*n:costs=[0]*(cap+1)
                for b in range(cap+1):costs[b]+=w*leaf(C,b)
            M[sum(X)]=list(map(max,M[sum(X)],costs))
        for a in range(1,cap+1):M[a]=list(map(max,M[a],M[a-1]))
        for v,u in [(F(1,2),F(2,3)),(F(3,4),F(4,5)),(F(4,5),F(9,10))]:
            charge(m*m+(cap+1)**2)
            f=max(v**x*(x+(y+1)*u**y) for x in range(m) for y in range(m-x))
            assert all(M[a][b]*v**a*u**b<=f**n for a in range(cap+1) for b in range(cap+1))
        assert M[0][-1]==M[-1][0]==m**n
print('units with replay',units*2)
